\
"""ShopCircle recommendation engine.

Pipeline:
1. Interpret natural-language intent.
2. Apply mandatory catalogue filters.
3. Rank eligible products.
4. Apply explicit sorting instructions.
5. Select the requested number of results.
6. Generate catalogue-grounded explanations.

The LLM never decides whether a product passes a hard constraint.
"""

from __future__ import annotations

import re
import logging

import pandas as pd

from src.ai_query_interpreter import interpret_query
from src.ranking import (
    rank_products,
    sort_products,
    get_sort_label,
)

from src.explanations import explain_product

logger = logging.getLogger(__name__)

DEFAULT_RESULT_LIMIT = 5
MAX_RESULT_LIMIT = 50


# ---------------------------------------------------------------------
# Data validation helpers
# ---------------------------------------------------------------------

def _numeric_column(df: pd.DataFrame, column: str) -> pd.Series:
    if column not in df.columns:
        return pd.Series(float("nan"), index=df.index)

    return pd.to_numeric(df[column], errors="coerce")


def _boolean_series(series: pd.Series) -> pd.Series:
    """Normalize common boolean representations conservatively."""

    mapping = {
        True: True,
        False: False,
        1: True,
        0: False,
        "true": True,
        "false": False,
        "yes": True,
        "no": False,
        "1": True,
        "0": False,
    }

    def convert(value):
        if pd.isna(value):
            return pd.NA

        if isinstance(value, str):
            value = value.strip().lower()

        return mapping.get(value, pd.NA)

    return series.map(convert).astype("boolean")


# ---------------------------------------------------------------------
# Water resistance
# ---------------------------------------------------------------------

def water_rating_at_least(actual, required):
    """Compare explicit two-digit IP ratings conservatively."""

    if pd.isna(actual) or pd.isna(required):
        return False

    actual = str(actual).upper().replace(" ", "")
    required = str(required).upper().replace(" ", "")

    if not re.fullmatch(r"IP\d{2}", actual):
        return False

    if not re.fullmatch(r"IP\d{2}", required):
        return False

    actual_dust = int(actual[2])
    actual_water = int(actual[3])

    required_dust = int(required[2])
    required_water = int(required[3])

    return (
        actual_dust >= required_dust
        and actual_water >= required_water
    )


# ---------------------------------------------------------------------
# Hard filtering
# ---------------------------------------------------------------------

def filter_products(
    df: pd.DataFrame,
    constraints: dict,
):
    """Filter the full catalogue using mandatory requirements.

    Unknown values never satisfy a mandatory constraint.
    """

    candidates = df.copy()
    reasons = []

    def apply_filter(mask, description):
        nonlocal candidates

        before = len(candidates)

        mask = mask.reindex(
            candidates.index,
            fill_value=False,
        ).fillna(False).astype(bool)

        candidates = candidates.loc[mask].copy()

        reasons.append({
            "constraint": description,
            "before": before,
            "after": len(candidates),
            "removed": before - len(candidates),
        })

    if "max_price" in constraints:
        if "Price (INR)" not in candidates.columns:
            raise ValueError("Catalogue is missing Price (INR).")

        prices = _numeric_column(candidates, "Price (INR)")

        apply_filter(
            prices.notna()
            & (prices <= constraints["max_price"]),
            f"Maximum price: ₹{constraints['max_price']:,}",
        )

    if "min_storage" in constraints:
        if "Storage (GB)" not in candidates.columns:
            raise ValueError("Catalogue is missing Storage (GB).")

        storage = _numeric_column(candidates, "Storage (GB)")

        apply_filter(
            storage.notna()
            & (storage >= constraints["min_storage"]),
            f"Minimum storage: {constraints['min_storage']} GB",
        )

    if "min_ram" in constraints:
        if "RAM (GB)" not in candidates.columns:
            raise ValueError("Catalogue is missing RAM (GB).")

        ram = _numeric_column(candidates, "RAM (GB)")

        apply_filter(
            ram.notna()
            & (ram >= constraints["min_ram"]),
            f"Minimum RAM: {constraints['min_ram']} GB",
        )

    if "max_weight" in constraints:
        if "Weight (g)" not in candidates.columns:
            raise ValueError("Catalogue is missing Weight (g).")

        weight = _numeric_column(candidates, "Weight (g)")

        apply_filter(
            weight.notna()
            & (weight <= constraints["max_weight"]),
            f"Maximum weight: {constraints['max_weight']} g",
        )

    for feature in ["5G", "NFC"]:
        if feature in constraints:
            if feature not in candidates.columns:
                raise ValueError(f"Catalogue is missing {feature}.")

            actual = _boolean_series(candidates[feature])

            expected = constraints[feature]

            apply_filter(
                actual.notna() & actual.eq(expected),
                f"{feature}: {'required' if expected else 'not required'}",
            )

    if constraints.get("in_stock"):
        if "Stock Status" not in candidates.columns:
            raise ValueError("Catalogue is missing Stock Status.")

        stock = (
            candidates["Stock Status"]
            .astype("string")
            .str.strip()
            .str.lower()
        )

        apply_filter(
            stock.isin(["in stock", "available", "yes"]),
            "Availability: in stock",
        )

    if "water_resistance" in constraints:
        if "Water Resistance" not in candidates.columns:
            raise ValueError("Catalogue is missing Water Resistance.")

        required = constraints["water_resistance"]

        apply_filter(
            candidates["Water Resistance"].apply(
                lambda value: water_rating_at_least(
                    value,
                    required,
                )
            ),
            f"Water resistance: {required} or better",
        )

    return candidates.copy(), reasons


# ---------------------------------------------------------------------
# Result selection intent
# ---------------------------------------------------------------------

def _number_from_words(text: str):
    numbers = {
        "one": 1,
        "single": 1,
        "two": 2,
        "three": 3,
        "four": 4,
        "five": 5,
        "six": 6,
        "seven": 7,
        "eight": 8,
        "nine": 9,
        "ten": 10,
    }

    text = text.lower().strip()

    if text.isdigit():
        return int(text)

    return numbers.get(text)


def extract_result_intent(query: str):
    """Extract deterministic result count and sorting instructions."""

    q = query.lower().strip()

    intent = {
        "limit": DEFAULT_RESULT_LIMIT,
        "sort_by": "recommended",
        "show_all": False,
        "explicit_limit": False,
        "selection_description": "Top recommendations",
        "priority_preferences": [],
    }

    # Show all eligible products.
    if re.search(
        r"\b(show|display|list|see)\s+(?:me\s+)?all\b"
        r"|\ball\s+(?:matching|eligible)\s+products\b",
        q,
    ):
        intent.update({
            "show_all": True,
            "explicit_limit": True,
            "selection_description": "All matching products",
        })

    # Detect explicit result counts, including "one most expensive".
    count_patterns = [
        # "Show me three phones", "top 5 phones"
        r"\b(?:top|first|show|give|display|list)\s+"
        r"(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\b",

        # "cheapest three", "most expensive 1"
        r"\b(?:cheapest|most expensive|lowest priced|highest priced)\s+"
        r"(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\b",

        # "three cheapest", "one most expensive"
        r"\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s+"
        r"(?:most expensive|cheapest|lowest priced|highest priced)\b",

        # "only three", "just one"
        r"\b(?:only|just)\s+"
        r"(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\b",

        # "single best", "one cheapest"
        r"\b(single|one)\s+(?:best|cheapest|most expensive|lightest)\b",
    ]

    for pattern in count_patterns:
        match = re.search(pattern, q)

        if match:
            count = _number_from_words(match.group(1))

            if count:
                intent["limit"] = min(count, MAX_RESULT_LIMIT)
                intent["explicit_limit"] = True
                intent["selection_description"] = (
                    f"Top {count} requested results"
                )
                break

    if intent["show_all"]:
        intent["limit"] = None

    # Price sorting.
    if any(term in q for term in [
        "most expensive",
        "highest priced",
        "highest price",
        "price high to low",
        "costliest",
    ]):
        intent["sort_by"] = "price_high"
        intent["selection_description"] = "Highest-priced products"

    elif any(term in q for term in [
        "cheapest",
        "lowest priced",
        "lowest price",
        "price low to high",
    ]):
        intent["sort_by"] = "price_low"
        intent["selection_description"] = "Lowest-priced products"

    # Battery capacity sorting.
    elif any(term in q for term in [
        "highest battery capacity",
        "largest battery",
        "highest mah",
        "most mah",
    ]):
        intent["sort_by"] = "battery_high"
        intent["selection_description"] = "Highest battery-capacity products"

    # Weight sorting.
    elif any(term in q for term in [
        "lightest",
        "lowest weight",
        "lightest phone",
    ]):
        intent["sort_by"] = "weight_low"
        intent["selection_description"] = "Lightest products"

    # Display sorting.
    elif any(term in q for term in [
        "highest refresh rate",
        "highest display refresh",
        "smoothest display",
    ]):
        intent["sort_by"] = "display_high"
        intent["selection_description"] = "Highest refresh-rate products"

    # Preference priority: explicit deterministic signal.
    priority_patterns = {
        "battery": ["battery matters most", "battery matters more", "prioritize battery", "battery first"],
        "camera": ["camera matters most", "camera matters more", "prioritize camera", "camera first"],
        "performance": ["performance matters most", "prioritize performance", "performance first"],
        "display": ["display matters most", "prioritize display", "display first"],
        "lightweight": ["lightweight matters most", "prioritize weight", "weight matters most"],
    }

    for preference, phrases in priority_patterns.items():
        if any(phrase in q for phrase in phrases):
            intent["priority_preferences"] = [preference]
            break

    return intent


# ---------------------------------------------------------------------
# Main recommendation pipeline
# ---------------------------------------------------------------------

def recommend(
    df: pd.DataFrame,
    query: str,
    limit: int = DEFAULT_RESULT_LIMIT,
    context: dict | None = None,
):
    """Interpret, filter, rank, sort and select products.

    `limit` remains backward-compatible with existing app calls.
    An explicit limit in the customer's query takes precedence.
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Catalogue must be a pandas DataFrame.")

    if not isinstance(query, str) or not query.strip():
        return {
            "status": "clarification",
            "message": "What kind of smartphone are you looking for?",
            "products": [],
            "filters": [],
            "eligible_count": 0,
        }

    intent = extract_result_intent(query)

    parsed = interpret_query(
        query,
        previous_context=context,
    )

    active_context = parsed.get(
        "context",
        {"hard": {}, "preferences": []},
    )

    base_response = {
        "context": active_context,
        "ai_used": parsed.get("ai_used", False),
        "fallback_used": parsed.get("fallback_used", False),
        "metrics": parsed.get("metrics", {}),
        "sort_by": intent["sort_by"],
        "sort_label": get_sort_label(intent["sort_by"]),
        "requested_limit": intent["limit"] if intent["explicit_limit"] else limit,
        "show_all": intent["show_all"],
    }

    if parsed.get("needs_clarification"):
        return {
            **base_response,
            "status": "clarification",
            "message": parsed.get(
                "clarification_question",
                "Could you clarify what you are looking for?",
            ),
            "products": [],
            "filters": [],
            "eligible_count": 0,
        }

    # 1. Apply hard constraints to the entire catalogue.
    try:
        candidates, filter_log = filter_products(
            df,
            active_context.get("hard", {}),
        )

    except (ValueError, KeyError) as exc:
        logger.exception("Catalogue filtering failed.")

        return {
            **base_response,
            "status": "error",
            "message": (
                "I couldn't evaluate that requirement against the "
                f"catalogue: {exc}"
            ),
            "products": [],
            "filters": [],
            "eligible_count": 0,
        }

    eligible_count = len(candidates)

    if candidates.empty:
        return {
            **base_response,
            "status": "no_results",
            "message": (
                "No catalogue products satisfy all your mandatory "
                "requirements. Try relaxing one requirement."
            ),
            "products": [],
            "filters": filter_log,
            "eligible_count": 0,
        }

    # 2. Rank the complete eligible set.
    ranked = rank_products(
        candidates,
        preferences=active_context.get("preferences", []),
        priority_preferences=intent["priority_preferences"],
    )

    # 3. Apply explicit sorting to the entire eligible set.
    if intent["sort_by"] != "recommended":
        ranked = sort_products(
            ranked,
            intent["sort_by"],
        )

    # 4. Select the requested number only after ranking and sorting.
    if intent["show_all"]:
        selected = ranked.copy()

    elif intent["explicit_limit"]:
        selected = ranked.head(intent["limit"]).copy()

    else:
        selected = ranked.head(limit).copy()

    # 5. Generate grounded explanations.
    explanations = []

    for _, row in selected.iterrows():
        try:
            explanation = explain_product(
                row,
                active_context.get("preferences", []),
                active_context.get("hard", {}),
            )
        except Exception:
            logger.exception("Product explanation failed.")
            explanation = (
                "Recommendation based on the catalogue's available "
                "product information. Some details may be unavailable."
            )

        explanations.append(explanation)

    selected["Explanation"] = explanations

    # 6. Return explicit counts and selection metadata.
    displayed_count = len(selected)

    if intent["sort_by"] == "price_high":
        message = (
            f"Showing {displayed_count} highest-priced products "
            f"from {eligible_count} eligible products."
        )

    elif intent["sort_by"] == "price_low":
        message = (
            f"Showing {displayed_count} lowest-priced products "
            f"from {eligible_count} eligible products."
        )

    elif intent["sort_by"] == "battery_high":
        message = (
            f"Showing {displayed_count} products with the highest "
            f"listed battery capacities among {eligible_count} eligible products."
        )

    elif intent["show_all"]:
        message = f"Showing all {eligible_count} eligible products."

    else:
        message = (
            f"Found {eligible_count} eligible products. "
            f"Showing {displayed_count} recommendations."
        )

    return {
        **base_response,
        "status": "success",
        "message": message,
        "products": selected,
        "eligible_products": ranked.copy(),
        "filters": filter_log,
        "eligible_count": eligible_count,
        "displayed_count": displayed_count,
        "ranking_preferences": active_context.get("preferences", []),
        "priority_preferences": intent["priority_preferences"],
        "selection_description": intent["selection_description"],
    }
