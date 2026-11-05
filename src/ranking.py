
"""ShopCircle product ranking and sorting.

Hard filtering is performed separately in recommendation_engine.py.
This module only ranks or sorts products that have already passed filtering.
"""

from __future__ import annotations

import pandas as pd


PREFERENCE_WEIGHTS = {
    "battery": 3.0,
    "performance": 2.0,
    "display": 1.0,
    "lightweight": 2.0,
}

PROCESSOR_SCORES = {
    "entry": 1,
    "basic": 1,
    "mid": 2,
    "mid-range": 2,
    "high": 3,
    "high-end": 3,
    "flagship": 4,
}

SORT_OPTIONS = {
    "recommended": {
        "label": "Recommended",
        "column": "Recommendation Score",
        "ascending": False,
    },
    "price_low": {
        "label": "Price: low to high",
        "column": "Price (INR)",
        "ascending": True,
    },
    "price_high": {
        "label": "Price: high to low",
        "column": "Price (INR)",
        "ascending": False,
    },
    "battery_high": {
        "label": "Battery capacity: high to low",
        "column": "Battery (mAh)",
        "ascending": False,
    },
    "weight_low": {
        "label": "Weight: low to high",
        "column": "Weight (g)",
        "ascending": True,
    },
    "display_high": {
        "label": "Refresh rate: high to low",
        "column": "Display Refresh (Hz)",
        "ascending": False,
    },
}


def _numeric_column(df: pd.DataFrame, column: str) -> pd.Series:
    """Return a numeric series; absent or invalid values remain NaN."""

    if column not in df.columns:
        return pd.Series(float("nan"), index=df.index)

    return pd.to_numeric(df[column], errors="coerce")


def rank_products(
    df: pd.DataFrame,
    preferences: list[str] | None = None,
    priority_preferences: list[str] | None = None,
) -> pd.DataFrame:
    """Score eligible products using catalogue-backed preference signals.

    Camera is intentionally not scored using megapixels because MP alone
    does not establish image quality.

    Battery capacity is a limited ranking proxy, not runtime.
    """

    ranked = df.copy()

    if ranked.empty:
        ranked["Recommendation Score"] = pd.Series(
            index=ranked.index,
            dtype=float,
        )
        return ranked

    preferences = preferences or []
    priority_preferences = priority_preferences or []

    # Only accept known preference names.
    preferences = list(dict.fromkeys(
        p for p in preferences
        if p in PREFERENCE_WEIGHTS or p == "camera"
    ))

    # Put explicit priorities first, without duplicating preferences.
    ordered_preferences = list(dict.fromkeys(
        [p for p in priority_preferences if p in preferences]
        + preferences
    ))

    score = pd.Series(0.0, index=ranked.index)
    evidence_count = pd.Series(0, index=ranked.index)

    # Explicit preference order influences relative weighting.
    # The first preference receives the strongest weight.
    priority_multiplier = {
        0: 3.0,
        1: 2.0,
        2: 1.0,
    }

    for position, preference in enumerate(ordered_preferences):
        multiplier = priority_multiplier.get(position, 0.75)

        if preference == "battery":
            values = _numeric_column(ranked, "Battery (mAh)")
            valid = values.notna()

            if valid.any():
                score.loc[valid] += (
                    values.loc[valid].rank(pct=True)
                    * PREFERENCE_WEIGHTS["battery"]
                    * multiplier
                )
                evidence_count.loc[valid] += 1

        elif preference == "performance":
            if "Processor Tier" not in ranked.columns:
                continue

            tiers = ranked["Processor Tier"].astype("string").str.strip().str.lower()
            values = tiers.map(PROCESSOR_SCORES)
            valid = values.notna()

            if valid.any():
                score.loc[valid] += (
                    values.loc[valid] / 4
                    * PREFERENCE_WEIGHTS["performance"]
                    * multiplier
                )
                evidence_count.loc[valid] += 1

        elif preference == "display":
            values = _numeric_column(ranked, "Display Refresh (Hz)")
            valid = values.notna()

            if valid.any():
                score.loc[valid] += (
                    values.loc[valid].rank(pct=True)
                    * PREFERENCE_WEIGHTS["display"]
                    * multiplier
                )
                evidence_count.loc[valid] += 1

        elif preference == "lightweight":
            values = _numeric_column(ranked, "Weight (g)")
            valid = values.notna()

            if valid.any():
                score.loc[valid] += (
                    (1 - values.loc[valid].rank(pct=True))
                    * PREFERENCE_WEIGHTS["lightweight"]
                    * multiplier
                )
                evidence_count.loc[valid] += 1

        # Camera is deliberately not scored by MP.
        # It remains an explicit preference that must be disclosed
        # as unverifiable from megapixel data alone.

    ranked["Recommendation Score"] = score.round(4)
    ranked["Ranking Evidence Count"] = evidence_count

    price = _numeric_column(ranked, "Price (INR)")
    ranked["_sort_price"] = price

    # If no measurable ranking signal exists, price provides a stable
    # deterministic default rather than arbitrary row ordering.
    if not ordered_preferences:
        ranked = ranked.sort_values(
            ["_sort_price"],
            ascending=[True],
            na_position="last",
            kind="stable",
        )
    else:
        ranked = ranked.sort_values(
            ["Recommendation Score", "_sort_price"],
            ascending=[False, True],
            na_position="last",
            kind="stable",
        )

    return ranked.drop(columns=["_sort_price"]).reset_index(drop=True)


def sort_products(
    df: pd.DataFrame,
    sort_by: str = "recommended",
) -> pd.DataFrame:
    """Sort the complete eligible set using an explicit sort instruction."""

    if sort_by not in SORT_OPTIONS:
        sort_by = "recommended"

    option = SORT_OPTIONS[sort_by]
    column = option["column"]

    if column not in df.columns:
        return df.copy().reset_index(drop=True)

    result = df.copy()

    result["_requested_sort"] = pd.to_numeric(
        result[column],
        errors="coerce",
    )

    return (
        result.sort_values(
            "_requested_sort",
            ascending=option["ascending"],
            na_position="last",
            kind="stable",
        )
        .drop(columns=["_requested_sort"])
        .reset_index(drop=True)
    )


def get_sort_label(sort_by: str) -> str:
    return SORT_OPTIONS.get(
        sort_by,
        SORT_OPTIONS["recommended"],
    )["label"]
