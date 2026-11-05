
import pandas as pd


def explain_product(product, preferences, hard_constraints=None):
    reasons = []

    name = product.get("Product Name", "Unknown product")
    brand = product.get("Brand", "Unknown brand")
    price = product.get("Price (INR)")
    hard_constraints = hard_constraints or {}

    if pd.notna(price):
        reasons.append(
            f"{name} by {brand} is priced at ₹{price:,.0f}."
        )

    if "battery" in preferences:
        value = product.get("Battery (mAh)")
        if pd.notna(value):
            reasons.append(
                f"It has a listed battery capacity of {int(value)} mAh."
            )
        else:
            reasons.append("Battery capacity is not listed.")

    if "camera" in preferences:
        value = product.get("Main Camera (MP)")
        if pd.notna(value):
            reasons.append(
                f"Its listed main-camera resolution is {int(value)} MP. "
                "Megapixels alone do not establish image quality."
            )
        else:
            reasons.append("Main-camera resolution is not listed.")

    if "lightweight" in preferences:
        value = product.get("Weight (g)")
        if pd.notna(value):
            reasons.append(f"Its listed weight is {int(value)} g.")
        else:
            reasons.append("Weight information is unavailable.")

    if "display" in preferences:
        value = product.get("Display Refresh (Hz)")
        if pd.notna(value):
            reasons.append(
                f"It has a listed display refresh rate of {int(value)} Hz."
            )

    if hard_constraints:
        reasons.append(
            "This product matches the current hard requirements."
        )

    return " ".join(reasons)
