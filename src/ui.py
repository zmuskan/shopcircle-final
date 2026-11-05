
"""Shoppie presentation layer: design system, catalogue formatting and product cards."""

from html import escape
from urllib.parse import urlparse

import pandas as pd


# ============================================================
# CATALOGUE FIELD MAPPING
# ============================================================

F = {
    "id": "Product ID",
    "name": "Product Name",
    "brand": "Brand",
    "price": "Price (INR)",
    "storage": "Storage (GB)",
    "ram": "RAM (GB)",
    "battery": "Battery (mAh)",
    "camera": "Main Camera (MP)",
    "weight": "Weight (g)",
    "refresh": "Display Refresh (Hz)",
    "g5": "5G",
    "nfc": "NFC",
    "ip": "Water Resistance",
    "wireless": "Wireless Charging",
    "sim": "Dual SIM",
}

ALIASES = {
    "cpu": ["Processor Tier", "Processor"],
    "warranty": [
        "Warranty (months)",
        "Warranty (Months)",
        "Warranty",
    ],
    "delivery": [
        "Delivery (days)",
        "Delivery (Days)",
        "Delivery Estimate",
    ],
    "stock": [
        "Stock Status",
        "In Stock",
        "Availability",
        "Stock",
    ],
    "image": [
        "Image URL",
        "Image",
    ],
}


# ============================================================
# DESIGN SYSTEM
# ============================================================

CSS = """
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --shoppie-bg: #F7F7F9;
    --shoppie-surface: #FFFFFF;
    --shoppie-text: #252431;
    --shoppie-muted: #777583;
    --shoppie-primary: #6849A8;
    --shoppie-primary-dark: #55388F;
    --shoppie-soft: #F0ECF8;
    --shoppie-border: #E9E7EE;
    --shoppie-green: #27845C;
}

html, body, .stApp, button, input, textarea {
    font-family: 'DM Sans', sans-serif !important;
}

.stApp {
    background: var(--shoppie-bg);
    color: var(--shoppie-text);
}

header[data-testid="stHeader"],
footer,
#MainMenu {
    visibility: hidden;
    height: 0;
}

.block-container {
    max-width: 1540px;
    padding: 0 30px 35px;
}

/* ------------------------------------------------
   HEADER
------------------------------------------------ */

div[class*="st-key-shoppie_header"] {
    background: #FFFFFF;
    border-bottom: 1px solid var(--shoppie-border);
    margin: 0 -30px 24px;
    padding: 0 30px;
}

.brand {
    display: flex;
    align-items: center;
    gap: 11px;
    min-height: 70px;
    width: 100%;
}

.brand-copy {
    display: flex;
    flex-direction: column;
    justify-content: center;
    min-width: 0;
}

.brand-mark {
    width: 34px;
    height: 34px;
    border-radius: 11px;
    background: var(--shoppie-primary);
    color: white;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 17px;
    font-weight: 800;
    flex-shrink: 0;
}

.brand-name {
    font-size: 21px;
    font-weight: 800;
    letter-spacing: -0.7px;
    line-height: 1.2;
    color: var(--shoppie-text);
    white-space: nowrap;
}

.brand-tagline {
    font-size: 8px;
    font-weight: 700;
    letter-spacing: 0.55px;
    color: #806BA5;
    white-space: nowrap;
    margin-top: 4px;
}

.pill {
    display: inline-block;
    background: var(--shoppie-soft);
    color: var(--shoppie-primary-dark);
    border-radius: 20px;
    padding: 7px 12px;
    font-size: 11px;
    font-weight: 700;
    white-space: nowrap;
}

/* Header search */

div[class*="st-key-shoppie_header"] input {
    background: #F7F7F9;
    border: 1px solid #ECEAF1;
    border-radius: 11px;
    min-height: 42px;
}

/* ------------------------------------------------
   PRODUCT DISCOVERY
------------------------------------------------ */

.res-title {
    color: var(--shoppie-text);
    font-size: 25px;
    line-height: 1.25;
    font-weight: 800;
    letter-spacing: -0.8px;
    margin: 0 0 5px;
}

.res-sub {
    color: var(--shoppie-muted);
    font-size: 13px;
    line-height: 1.6;
    margin: 0 0 17px;
    max-width: 700px;
}

.section-heading {
    font-size: 19px;
    font-weight: 800;
    color: var(--shoppie-text);
    margin: 15px 0;
}

/* ------------------------------------------------
   PRODUCT CARDS
------------------------------------------------ */

div[class*="st-key-shoppie_product_"] {
    background: var(--shoppie-surface);
    border: 1px solid var(--shoppie-border);
    border-radius: 15px;
    padding: 12px;
    margin-bottom: 14px;
    transition:
        border-color 160ms ease,
        box-shadow 160ms ease,
        transform 160ms ease;
}

div[class*="st-key-shoppie_product_"]:hover {
    border-color: #CFC4E6;
    box-shadow: 0 5px 18px rgba(60, 40, 110, 0.07);
    transform: translateY(-2px);
}

.img {
    width: 100%;
    aspect-ratio: 4 / 3;
    background: #F3F2F6;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
}

.img img {
    width: 100%;
    height: 100%;
    object-fit: contain;
}

.img svg {
    width: 34%;
    height: 70%;
    opacity: 0.55;
}

.badges {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 5px;
    margin: 10px 0 5px;
    min-height: 20px;
}

.badge {
    font-size: 10px;
    font-weight: 700;
    border-radius: 6px;
    padding: 4px 8px;
    background: #E8F4EE;
    color: #27845C;
}

.badge.v {
    background: #F0ECF8;
    color: #55388F;
}

.p-brand {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    color: #858191;
    margin: 7px 0 3px;
}

.p-name {
    font-size: 14px;
    font-weight: 700;
    line-height: 1.4;
    color: #292638;
    min-height: 39px;
    margin: 3px 0;
    overflow-wrap: anywhere;
}

.p-price {
    font-size: 21px;
    font-weight: 800;
    color: #352B4C;
    margin: 7px 0 10px;
}

.chip {
    display: inline-block;
    background: #F7F7F9;
    border: 1px solid #ECEAF1;
    border-radius: 6px;
    padding: 4px 7px;
    margin: 0 3px 4px 0;
    font-size: 10px;
    line-height: 1.3;
    color: #514E5E;
}

.note {
    font-size: 10px;
    color: #92909D;
    line-height: 1.5;
    margin-top: 5px;
    min-height: 15px;
}

/* Product detail expanders */

div[data-testid="stExpander"] {
    border: 1px solid #ECEAF1;
    border-radius: 10px;
    background: #FFFFFF;
}

/* ------------------------------------------------
   SHOPPIE ASSISTANT
------------------------------------------------ */

div[class*="st-key-shoppie_assistant"] {
    background: #FFFFFF;
    border: 1px solid var(--shoppie-border);
    border-radius: 16px;
    padding: 15px;
    box-shadow: 0 3px 12px rgba(35, 25, 60, 0.025);
}

.a-head {
    display: flex;
    align-items: center;
    gap: 10px;
    padding-bottom: 14px;
    border-bottom: 1px solid var(--shoppie-border);
    margin-bottom: 10px;
}

.a-title {
    font-size: 15px;
    line-height: 1.3;
    font-weight: 800;
    color: var(--shoppie-text);
}

.a-sub {
    font-size: 10px;
    color: var(--shoppie-muted);
    margin-top: 3px;
}

.dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #27845C;
    display: inline-block;
    margin-right: 5px;
}

[data-testid="stChatMessage"] {
    padding: 7px 0;
    background: transparent;
}

[data-testid="stChatMessageContent"] {
    font-size: 13px;
    line-height: 1.65;
}

[data-testid="stChatInput"] {
    border-radius: 12px;
    border: 1px solid #E1DCEC;
}

[data-testid="stChatInput"]:focus-within {
    border-color: var(--shoppie-primary);
    box-shadow: 0 0 0 2px rgba(104, 73, 168, 0.08);
}

/* ------------------------------------------------
   BUTTONS
------------------------------------------------ */

.stButton > button,
.stFormSubmitButton > button {
    border-radius: 9px;
    border: 1px solid #E1DCEC;
    font-size: 12px;
    font-weight: 600;
    min-height: 36px;
    transition: all 150ms ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    border-color: var(--shoppie-primary);
    color: var(--shoppie-primary-dark);
}

/* ------------------------------------------------
   COMPARISON
------------------------------------------------ */

div[data-testid="stDataFrame"] {
    border: 1px solid var(--shoppie-border);
    border-radius: 10px;
    overflow: hidden;
}

div[data-testid="stPopover"] > button {
    border-radius: 9px;
}

/* ------------------------------------------------
   EMPTY STATES
------------------------------------------------ */

.empty {
    background: #FFFFFF;
    border: 1px dashed #D9D4E6;
    border-radius: 15px;
    padding: 30px 20px;
    text-align: center;
    color: #55515F;
}

/* ------------------------------------------------
   RESPONSIVE LAYOUT
------------------------------------------------ */

@media (max-width: 1100px) {
    .block-container {
        padding-left: 18px;
        padding-right: 18px;
    }

    div[class*="st-key-shoppie_header"] {
        margin-left: -18px;
        margin-right: -18px;
        padding-left: 18px;
        padding-right: 18px;
    }
}

@media (max-width: 760px) {
    .block-container {
        padding-left: 12px;
        padding-right: 12px;
    }

    .res-title {
        font-size: 21px;
    }

    div[class*="st-key-shoppie_assistant"] {
        margin-top: 20px;
    }

    .p-name {
        font-size: 13px;
    }
}

</style>
"""


# ============================================================
# PHONE PLACEHOLDER
# ============================================================

PHONE_SVG = """
<svg viewBox="0 0 60 110"
     fill="none"
     stroke="#8E88A3"
     stroke-width="3"
     xmlns="http://www.w3.org/2000/svg">
    <rect x="6" y="4" width="48" height="102" rx="9"/>
    <line x1="24" y1="12" x2="36" y2="12"/>
    <circle cx="30" cy="96" r="2"/>
</svg>
"""


# ============================================================
# VALUE HELPERS
# ============================================================

def missing(value):
    """Safely identify None, NaN, NA and blank text."""

    if value is None:
        return True

    try:
        if pd.isna(value):
            return True
    except (TypeError, ValueError):
        pass

    if isinstance(value, str):
        return value.strip().lower() in ("", "nan", "none", "<na>")

    return False


def pick(row, names):
    """
    Return the first available, non-missing catalogue field.
    Accepts either a column name or a list of possible names.
    """

    candidates = [names] if isinstance(names, str) else names

    for name in candidates:
        if name in row.index:
            value = row[name]

            if not missing(value):
                return value

    return None


def fmt_inr(value):
    """Format INR using Indian digit grouping."""

    if missing(value):
        return "Price not listed"

    try:
        number = int(round(float(value)))
    except (TypeError, ValueError):
        return "Price not listed"

    amount = str(number)

    if len(amount) <= 3:
        return "₹" + amount

    last_three = amount[-3:]
    remaining = amount[:-3]

    groups = []

    while len(remaining) > 2:
        groups.insert(0, remaining[-2:])
        remaining = remaining[:-2]

    if remaining:
        groups.insert(0, remaining)

    return "₹" + ",".join(groups + [last_three])


def fmt_num(value, suffix=""):
    """Format numeric catalogue attributes."""

    if missing(value):
        return "Not listed"

    try:
        number = float(value)

        formatted = (
            str(int(number))
            if number.is_integer()
            else str(round(number, 1))
        )

        return formatted + suffix

    except (TypeError, ValueError):
        return "Not listed"


def is_true(value):
    """Recognise explicitly positive boolean-like values."""

    if missing(value):
        return False

    return str(value).strip().lower() in (
        "true",
        "yes",
        "1",
        "y",
        "supported",
        "available",
    )


def fmt_bool(value):
    """Preserve the distinction between unknown and false."""

    if missing(value):
        return "Not listed"

    return "Yes" if is_true(value) else "No"


def valid_image_url(value):
    """Only accept absolute HTTP or HTTPS image URLs."""

    if missing(value):
        return None

    try:
        parsed = urlparse(str(value).strip())

        if parsed.scheme in ("http", "https") and parsed.netloc:
            return str(value).strip()

    except (TypeError, ValueError):
        pass

    return None


# ============================================================
# PRODUCT CARD HTML
# ============================================================

def card_html(row):
    """
    Generate safe product-card markup using verified catalogue data.
    """

    name = pick(row, F["name"]) or "Unnamed product"
    brand = pick(row, F["brand"]) or "Brand not listed"
    price = pick(row, F["price"])

    image_value = pick(row, ALIASES["image"])
    image_url = valid_image_url(image_value)

    if image_url:
        image_markup = (
            f'<img src="{escape(image_url, quote=True)}" '
            f'alt="{escape(str(name), quote=True)}" '
            f'loading="lazy">'
        )
    else:
        image_markup = PHONE_SVG

    # Only verified positive features receive badges.
    badges = []

    stock = pick(row, ALIASES["stock"])

    if stock is not None:
        stock_value = str(stock).strip().lower()

        if stock_value in ("in stock", "available") or is_true(stock):
            badges.append(
                '<span class="badge">In stock</span>'
            )

    if is_true(row.get(F["g5"])):
        badges.append(
            '<span class="badge v">5G</span>'
        )

    if is_true(row.get(F["nfc"])):
        badges.append(
            '<span class="badge v">NFC</span>'
        )

    badge_markup = "".join(badges)

    # Verified specifications.
    chips = []

    specifications = [
        ("ram", " GB RAM"),
        ("storage", " GB storage"),
        ("battery", " mAh"),
        ("weight", " g"),
    ]

    for key, suffix in specifications:
        value = row.get(F[key])

        if not missing(value):
            chips.append(
                fmt_num(value, suffix)
            )

    water_resistance = pick(row, F["ip"])

    if water_resistance is not None:
        chips.append(str(water_resistance))

    chip_markup = "".join(
        f'<span class="chip">{escape(str(chip))}</span>'
        for chip in chips
    )

    # Missing information is disclosed without treating it as absent.
    missing_labels = []

    for key, label in [
        ("ram", "RAM"),
        ("storage", "storage"),
        ("battery", "battery capacity"),
        ("camera", "camera resolution"),
        ("weight", "weight"),
        ("ip", "water resistance"),
        ("nfc", "NFC"),
    ]:
        if missing(row.get(F[key])):
            missing_labels.append(label)

    missing_note = ""

    if missing_labels:
        missing_note = (
            '<div class="note">Not listed: '
            + escape(", ".join(missing_labels))
            + "</div>"
        )

    price_markup = (
        f'<div class="p-price">{fmt_inr(price)}</div>'
    )

    return (
        f'<div class="img">{image_markup}</div>'
        f'<div class="badges">{badge_markup}</div>'
        f'<div class="p-brand">{escape(str(brand))}</div>'
        f'<div class="p-name">{escape(str(name))}</div>'
        f'{price_markup}'
        f'{chip_markup}'
        f'{missing_note}'
    )


# ============================================================
# PRODUCT COMPARISON
# ============================================================

COMPARE_ROWS = [
    ("Brand", F["brand"], "text"),
    ("Price", F["price"], "price"),
    ("Storage", F["storage"], " GB"),
    ("RAM", F["ram"], " GB"),
    ("Battery capacity", F["battery"], " mAh"),
    ("Main camera resolution", F["camera"], " MP"),
    ("Weight", F["weight"], " g"),
    ("Display refresh rate", F["refresh"], " Hz"),
    ("Processor tier", ALIASES["cpu"], "text"),
    ("5G", F["g5"], "bool"),
    ("NFC", F["nfc"], "bool"),
    ("Water resistance", F["ip"], "text"),
    ("Wireless charging", F["wireless"], "bool"),
    ("Dual SIM", F["sim"], "bool"),
    ("Warranty", ALIASES["warranty"], " months"),
    ("Delivery estimate", ALIASES["delivery"], " days"),
]


def comparison_frame(rows):
    """
    Build a product comparison table.

    Stable product IDs are included in column names.
    Unknown values are shown as 'Not listed'.
    """

    data = {}

    for _, row in rows.iterrows():

        name = pick(row, F["name"]) or "Unnamed product"
        product_id = pick(row, F["id"]) or "Unknown ID"

        column_name = f"{name} ({product_id})"

        values = {}

        for label, columns, kind in COMPARE_ROWS:

            value = pick(row, columns)

            if missing(value):
                formatted = "Not listed"

            elif kind == "price":
                formatted = fmt_inr(value)

            elif kind == "bool":
                formatted = fmt_bool(value)

            elif kind == "text":
                formatted = str(value)

            else:
                formatted = fmt_num(value, kind)

            values[label] = formatted

        data[column_name] = values

    return pd.DataFrame(data)
