
import re


def parse_query(query: str) -> dict:
    """
    Extract explicit customer requirements.
    Hard constraints and soft preferences are kept separate.
    """

    q = query.lower().strip()

    result = {
        "hard": {},
        "preferences": [],
        "original_query": query,
        "needs_clarification": False,
    }

    # Budget: under / below / maximum / up to ₹20,000
    price_patterns = [
        r"(?:under|below|less than|maximum|max|within|up to)\s*₹?\s*([\d,]+)",
        r"₹\s*([\d,]+)\s*(?:budget|max|maximum)",
    ]

    for pattern in price_patterns:
        match = re.search(pattern, q)
        if match:
            result["hard"]["max_price"] = int(
                match.group(1).replace(",", "")
            )
            break

    # Minimum storage
    match = re.search(
        r"(?:at least|minimum|min|above|more than)\s*(\d+)\s*gb",
        q,
    )
    if match:
        result["hard"]["min_storage"] = int(match.group(1))

    # Explicit storage requirement, e.g. 256GB storage
    if "min_storage" not in result["hard"]:
        match = re.search(r"(\d+)\s*gb\s*(?:storage)?", q)
        if match and any(
            word in q for word in ["storage", "memory", "256gb", "128gb", "512gb"]
        ):
            result["hard"]["min_storage"] = int(match.group(1))

    # RAM requirement
    match = re.search(r"(\d+)\s*gb\s*ram", q)
    if match:
        result["hard"]["min_ram"] = int(match.group(1))

    # Maximum weight
    match = re.search(
        r"(?:under|below|less than|maximum|max)\s*(\d+)\s*(?:g|grams)\b",
        q,
    )
    if match:
        result["hard"]["max_weight"] = int(match.group(1))

    # Connectivity requirements
    if re.search(r"\b5g\b", q):
        result["hard"]["5G"] = True

    if re.search(r"\bnfc\b", q):
        result["hard"]["NFC"] = True

    # Availability
    if any(term in q for term in [
        "in stock", "available", "readily available"
    ]):
        result["hard"]["in_stock"] = True

    # Water-resistance requirement
    match = re.search(r"\bip\s*(\d{2})\b", q)
    if match:
        result["hard"]["water_resistance"] = "IP" + match.group(1)

    # Soft preferences
    preference_keywords = {
        "battery": ["battery", "long battery", "battery life"],
        "camera": ["camera", "photography", "photos", "selfies"],
        "performance": ["performance", "gaming", "fast", "processor"],
        "display": ["display", "screen", "refresh rate"],
        "lightweight": ["lightweight", "light phone", "lighter"],
    }

    for preference, keywords in preference_keywords.items():
        if any(keyword in q for keyword in keywords):
            result["preferences"].append(preference)

    # Broad queries need more information.
    if not result["hard"] and not result["preferences"]:
        result["needs_clarification"] = True

    return result
