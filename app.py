
import pandas as pd
import streamlit as st

from src.data_loader import load_catalogue
from src.recommendation_engine import recommend
from src.ui import CSS, F, ALIASES, card_html, comparison_frame, pick


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Specora | AI Smartphone Shopping Assistant",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(CSS, unsafe_allow_html=True)

MAX_COMPARE = 3
BROWSE_LIMIT = 500
PAGE_SIZE = 40

GREETING = (
    "Hello! I'm Shoppie.\n\n"
    "Choosing a phone can get surprisingly complicated. "
    "Tell me what you're looking for and I'll help narrow things down.\n\n"
    "You can start with a budget, a must-have feature, or simply "
    "how you plan to use your phone."
)

SUGGESTIONS = [
    ("₹", "Find a phone under ₹20,000"),
    ("▣", "I need 256GB storage and 5G"),
    ("↗", "Show me lightweight phones with NFC"),
    ("◎", "I care more about battery than anything else"),
]


# ============================================================
# CATALOGUE
# ============================================================

@st.cache_data(show_spinner=False)
def get_catalogue():
    df, selected_sheet, sheets = load_catalogue()
    return df, selected_sheet, sheets


try:
    catalogue, selected_sheet, workbook_sheets = get_catalogue()

    if catalogue.empty:
        st.error("The product catalogue is empty.")
        st.stop()

except Exception as exc:
    st.error(
        "We couldn't open the smartphone catalogue. "
        "Please check the local catalogue file and refresh the application."
    )
    with st.expander("Technical details"):
        st.code(str(exc))
    st.stop()


# ============================================================
# SESSION STATE
# ============================================================

ss = st.session_state

ss.setdefault(
    "messages",
    [{"role": "assistant", "text": GREETING}],
)
if "result" not in st.session_state:
    st.session_state.result = {
        "status": "success",
        "message": "Explore the catalogue or ask Shoppie to find your ideal phone.",
        "products": catalogue.copy(),
        "filters": {},
        "eligible_count": len(catalogue),
        "displayed_count": len(catalogue),
        "selection_description": "Explore all 500 phones",
        "sort_by": "recommended",
        "sort_label": "Catalogue",
        "requested_limit": BROWSE_LIMIT,
        "show_all": True,
        "ai_used": False,
        "fallback_used": False,
        "metrics": {},
        "context": None,
    }
ss.setdefault("compare", [])
if "compare_dialog_open" not in st.session_state:
    st.session_state.compare_dialog_open = False
ss.setdefault("cart", {})
ss.setdefault("cart_dialog_open", False)
ss.setdefault("buy_now_product_id", None)
ss.setdefault("checkout_preview_open", False)
ss.setdefault("pending_query", None)
ss.setdefault("last_query", "")
ss.setdefault("search_mode", "browse")
ss.setdefault("active_search_context", None)
ss.setdefault("catalogue_page", 0)
ss.setdefault("display_sort", "Recommended")


# ============================================================
# SESSION HELPERS
# ============================================================

def queue_query(query):
    query = (query or "").strip()

    if query:
        ss.pending_query = query


def add_to_comparison(product_id):
    product_id = str(product_id)
    selected = [str(x) for x in st.session_state.get("compare", [])]

    if product_id in selected:
        selected.remove(product_id)
        st.session_state.compare = selected
        return

    if len(selected) >= MAX_COMPARE:
        st.toast("You can compare a maximum of 3 phones.")
        return

    selected.append(product_id)
    st.session_state.compare = selected

    if len(selected) >= 2:
        st.session_state.compare_dialog_open = True


def remove_from_comparison(product_id):
    product_id = str(product_id)
    st.session_state.compare = [
        str(x)
        for x in st.session_state.get("compare", [])
        if str(x) != product_id
    ]


def get_selected_products():
    selected_ids = [str(x) for x in st.session_state.get("compare", [])]
    if not selected_ids:
        return catalogue.iloc[0:0].copy()

    ids = catalogue["Product ID"].astype(str)
    return catalogue[ids.isin(selected_ids)].copy()


@st.dialog("Compare phones", width="large")
def comparison_popup():
    selected_ids = [str(x) for x in st.session_state.get("compare", [])]
    selected_df = get_selected_products()
    st.caption(f"{len(selected_df)} of 3 phones selected")

    if len(selected_df) < 3:
        remaining = 3 - len(selected_df)
        if len(selected_df) == 0:
            st.info("Choose phones from the catalogue to compare.")
        else:
            st.info(
                f"Add {remaining} more "
                f"{'phone' if remaining == 1 else 'phones'} "
                "to your comparison."
            )

        available = catalogue[
            ~catalogue["Product ID"].astype(str).isin(selected_ids)
        ].copy()
        if not available.empty:
            available["Product ID"] = available["Product ID"].astype(str)
            labels = {
                str(row["Product ID"]): (
                    f"{row.get('Brand', '')} "
                    f"{row.get('Product Name', 'Phone')} — "
                    f"₹{row.get('Price (INR)', 'Not listed')}"
                )
                for _, row in available.iterrows()
            }
            chosen_id = st.selectbox(
                "Search and select another phone",
                options=list(labels.keys()),
                format_func=lambda product_id: labels[product_id],
                index=None,
                placeholder="Type a brand or phone name...",
                key="comparison_product_picker",
            )
            if st.button(
                "Add phone to comparison",
                disabled=chosen_id is None,
                use_container_width=True,
                type="primary",
            ):
                add_to_comparison(chosen_id)
                st.rerun()

    selected_df = get_selected_products()
    if len(selected_df) >= 2:
        st.divider()
        st.subheader("Side-by-side comparison")
        st.dataframe(
            comparison_frame(selected_df),
            use_container_width=True,
        )
        st.caption(
            "Not listed means the catalogue does not provide that "
            "information. It does not mean the phone lacks that feature."
        )

    if len(selected_df) >= 1:
        for _, row in selected_df.iterrows():
            product_id = str(row["Product ID"])
            name_col, cart_col, remove_col = st.columns(
                [4, 2, 1],
                vertical_alignment="center",
            )
            with name_col:
                st.write(
                    f"**{row.get('Brand', '')} "
                    f"{row.get('Product Name', 'Phone')}**"
                )
            with cart_col:
                if st.button(
                    "Add to cart",
                    key=f"compare_add_cart_{product_id}",
                    use_container_width=True,
                ):
                    add_to_cart(product_id)
            with remove_col:
                if st.button(
                    "✕",
                    key=f"remove_popup_{product_id}",
                    use_container_width=True,
                ):
                    remove_from_comparison(product_id)
                    st.rerun()

    st.divider()
    if st.button(
        "Clear comparison",
        type="secondary",
        use_container_width=True,
    ):
        st.session_state.compare = []
        st.session_state.compare_dialog_open = False
        st.rerun()
    if st.button("Close", use_container_width=True):
        st.session_state.compare_dialog_open = False
        st.rerun()


def get_product_by_id(product_id):
    if product_id is None:
        return None
    product_id = str(product_id)
    matches = catalogue[catalogue["Product ID"].astype(str) == product_id]
    if matches.empty:
        return None
    return matches.iloc[0].to_dict()


def get_product_price(row):
    if row is None:
        return 0
    value = row.get(F["price"], 0)
    return float(value) if pd.notna(value) else 0.0


def add_to_cart(product_id):
    product_id = str(product_id)
    cart = dict(st.session_state.get("cart", {}))
    cart[product_id] = cart.get(product_id, 0) + 1
    st.session_state.cart = cart
    st.session_state.cart_dialog_open = True


def remove_from_cart(product_id):
    product_id = str(product_id)
    cart = dict(st.session_state.get("cart", {}))
    if product_id in cart:
        cart.pop(product_id, None)
    st.session_state.cart = cart


def get_cart_details():
    cart = st.session_state.get("cart", {})
    items = []
    subtotal = 0.0

    for product_id, quantity in cart.items():
        row = get_product_by_id(product_id)
        if row is None:
            continue
        price = get_product_price(row)
        line_total = price * quantity
        subtotal += line_total
        items.append(
            {
                "product_id": str(product_id),
                "name": f"{row.get('Brand', '')} {row.get('Product Name', 'Phone')}".strip(),
                "quantity": int(quantity),
                "unit_price": price,
                "line_total": line_total,
            }
        )

    return items, subtotal


@st.dialog("Cart", width="large")
def cart_popup():
    items, subtotal = get_cart_details()
    if not items:
        st.info("Your cart is empty. Add a few phones to keep shopping.")
        if st.button("Close cart", use_container_width=True):
            st.session_state.cart_dialog_open = False
            st.rerun()
        return

    st.subheader("Your cart")
    for item in items:
        product_id = item["product_id"]
        name_col, qty_col, total_col = st.columns([4, 2, 2])
        with name_col:
            st.write(f"**{item['name']}**")
        with qty_col:
            if st.button("−", key=f"cart_minus_{product_id}"):
                cart = dict(st.session_state.get("cart", {}))
                new_qty = max(0, cart.get(product_id, 0) - 1)
                if new_qty == 0:
                    cart.pop(product_id, None)
                else:
                    cart[product_id] = new_qty
                st.session_state.cart = cart
                st.rerun()
            st.caption(f"Qty: {item['quantity']}")
            if st.button("+", key=f"cart_plus_{product_id}"):
                cart = dict(st.session_state.get("cart", {}))
                cart[product_id] = cart.get(product_id, 0) + 1
                st.session_state.cart = cart
                st.rerun()
        with total_col:
            st.write(f"₹{item['line_total']:,.0f}")

    st.divider()
    st.markdown(f"### Subtotal: ₹{subtotal:,.0f}")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Continue shopping", use_container_width=True):
            st.session_state.cart_dialog_open = False
            st.rerun()
    with col2:
        if st.button(
            "Proceed to checkout",
            type="primary",
            width="stretch",
        ):
            st.session_state.cart_dialog_open = False
            st.session_state.checkout_preview_open = True
            st.rerun()


@st.dialog("Checkout preview", width="large")
def checkout_popup():
    items, subtotal = get_cart_details()
    st.info(
        "You're viewing a checkout prototype. "
        "No real order or payment will be processed."
    )
    st.subheader("Order summary")
    for item in items:
        st.write(
            f"**{item['name']}** × {item['quantity']} "
            f"— ₹{item['line_total']:,.0f}"
        )
    st.divider()
    st.markdown(f"### Total: ₹{subtotal:,.0f}")
    st.caption(
        "Payment gateway, delivery address, merchant inventory "
        "and order placement are not connected in this prototype."
    )
    if st.button(
        "Place order / Pay",
        type="primary",
        use_container_width=True,
    ):
        st.warning(
            "Checkout is a demonstration only. "
            "No order was placed and no payment was collected."
        )
    if st.button("Back to cart", width="stretch"):
        st.session_state.checkout_preview_open = False
        st.session_state.cart_dialog_open = True
        st.rerun()


@st.dialog("Buy now", width="large")
def buy_now_popup():
    product_id = st.session_state.get("buy_now_product_id")
    row = get_product_by_id(product_id)
    if row is None:
        st.error("This product could not be found.")
        return
    price = get_product_price(row)
    st.subheader(f"{row.get('Brand', '')} {row.get('Product Name', 'Phone')}")
    st.markdown(f"### ₹{price:,.0f}")
    st.caption("This is a one-click purchase prototype and does not process a real order.")
    if st.button(
        "Continue to checkout preview",
        type="primary",
        width="stretch",
    ):
        st.session_state.buy_now_product_id = None
        st.session_state.checkout_preview_open = True
        st.rerun()


def reset_search():
    ss.result = None
    ss.last_query = ""
    ss.catalogue_page = 0
    ss.search_mode = "browse"
    ss.messages = [{"role": "assistant", "text": GREETING}]
    ss.active_search_context = None


def build_shoppie_response(query, result, previous_context=None):
    """Create a conversational response based on actual engine results."""
    status = result.get("status")
    eligible = result.get("eligible_count", 0)
    displayed = result.get("displayed_count", 0)
    sort_by = result.get("sort_by", "recommended")
    query_lower = query.lower()

    if status == "clarification":
        return result.get(
            "message",
            "Could you tell me a little more about what you're looking for?",
        )

    if status == "no_results":
        return (
            f"I couldn't find a phone satisfying all your mandatory "
            f"requirements. Your existing requirements are still preserved. "
            f"Would you like to relax one of them?"
        )

    if status == "error":
        return result.get(
            "message",
            "I encountered a problem while searching the catalogue.",
        )

    if status != "success":
        return result.get("message", "Your search has been processed.")

    if sort_by == "price_high":
        return (
            f"I found {eligible} eligible phones. "
            f"I ranked the strongest matches first, then kept the top "
            f"{displayed} for display."
        )

    if "compare" in query_lower or "comparison" in query_lower:
        return (
            f"I found {eligible} eligible phones. "
            f"I narrowed the list to the best {displayed} for comparison."
        )

    if "budget" in query_lower or "under" in query_lower or "below" in query_lower:
        return (
            f"I found {eligible} phones that fit your budget and requirements. "
            f"I displayed the top {displayed} matches for you."
        )

    return (
        f"I found {eligible} eligible phones that match your requirements. "
        f"I displayed the top {displayed} recommendations."
    )


def run_query(query):
    """Handle conversation separately from catalogue recommendations."""

    query = (query or "").strip()

    if not query:
        return

    ss.messages.append({
        "role": "user",
        "text": query,
    })

    normalised = query.lower().strip(" \t\n.!?,")
    greetings = {
        "hi",
        "hello",
        "hey",
        "hii",
        "hiii",
        "hello shoppie",
        "hi shoppie",
        "hey shoppie",
        "good morning",
        "good afternoon",
        "good evening",
    }
    thanks = {
        "thanks",
        "thank you",
        "thankyou",
        "thx",
        "appreciate it",
    }

    if normalised in greetings:
        ss.messages.append({
            "role": "assistant",
            "text": "Hi! I'm Shoppie — tell me what you're shopping for and I'll help narrow it down.",
        })
        return

    if normalised in thanks:
        ss.messages.append({
            "role": "assistant",
            "text": "Happy to help! Tell me your budget, must-haves, or how you'll use the phone and I’ll narrow it down.",
        })
        return

    ss.catalogue_page = 0
    ss.display_sort = "Recommended"
    ss.last_query = query
    ss.search_mode = "results"

    try:
        context = ss.get("active_search_context")
        result = recommend(
            catalogue,
            query,
            context=context,
        )
        ss.active_search_context = result.get(
            "context",
            context,
        )

        ss.result = result

        assistant_message = build_shoppie_response(
            query,
            result,
            previous_context=context,
        )

        ss.messages.append({
            "role": "assistant",
            "text": assistant_message,
        })

    except Exception as exc:
        ss.result = {
            "status": "error",
            "message": "We couldn't complete that search.",
            "products": pd.DataFrame(),
            "filters": [],
            "context": ss.get("active_search_context"),
        }

        ss.messages.append({
            "role": "assistant",
            "text": (
                "I ran into a problem while looking through the catalogue. "
                "Your search hasn't been lost. Please try again."
            ),
        })

        # Keep the technical error available for debugging.
        ss.last_error = str(exc)


# ============================================================
# PRESENTATION HELPERS
# ============================================================

def safe_value(row, field):
    value = row.get(field)

    if value is None or pd.isna(value):
        return "Not listed"

    return str(value)


def product_identifier(row):
    value = row.get(F["id"])

    if value is None or pd.isna(value):
        return None

    return str(value)


def render_product_card(row, index):
    """
    Render one catalogue-backed product.
    All displayed specifications come from the actual record.
    """

    product_id = product_identifier(row)

    if product_id is None:
        st.warning("This product has no valid catalogue identifier.")
        return

    with st.container(
        key=f"shoppie_product_{index}_{product_id}"
    ):

        st.markdown(
            card_html(row),
            unsafe_allow_html=True,
        )

        with st.expander("Product details"):
            details = [
                ("Battery capacity", F["battery"], " mAh"),
                ("Main camera resolution", F["camera"], " MP"),
                ("Weight", F["weight"], " g"),
                ("Display refresh rate", F["refresh"], " Hz"),
                ("Processor", ALIASES["cpu"], ""),
            ]

            for label, field, suffix in details:
                value = pick(row, field)

                if value is None:
                    formatted = "Not listed"
                elif suffix:
                    formatted = f"{value}{suffix}"
                else:
                    formatted = str(value)

                st.markdown(
                    f"**{label}:** {formatted}"
                )

            st.caption(
                "Specifications reflect the supplied catalogue. "
                "Unlisted information has not been assumed."
            )

        selected = product_id in ss.compare
        compare_col, cart_col = st.columns(2)
        with compare_col:
            label = "✓ Selected" if selected else "＋ Compare"
            if st.button(
                label,
                key=f"compare_{product_id}",
                use_container_width=True,
                type="primary" if selected else "secondary",
            ):
                add_to_comparison(product_id)
                st.rerun()
        with cart_col:
            if st.button(
                "Add to cart",
                key=f"add_cart_{product_id}",
                use_container_width=True,
            ):
                add_to_cart(product_id)

        if st.button(
            "Buy now →",
            key=f"buy_now_{product_id}",
            use_container_width=True,
            type="primary",
        ):
            ss.buy_now_product_id = product_id
            buy_now_popup()


def render_filter_summary(filters):
    if not filters:
        return

    with st.expander("See how your requirements were applied"):
        st.dataframe(
            pd.DataFrame(filters),
            use_container_width=True,
            hide_index=True,
        )

        st.caption(
            "Mandatory requirements are applied before preference ranking. "
            "Products that fail mandatory requirements are excluded."
        )


# ============================================================
# HEADER
# ============================================================

with st.container(key="shoppie_header"):
    brand_col, search_col, action_col = st.columns(
        [1.65, 3.2, 1.15],
        vertical_alignment="center",
    )

    with brand_col:
        st.markdown(
            """
            <div class="brand">
                <div class="brand-mark">S</div>
                <div class="brand-copy">
                    <div class="brand-name">Specora</div>
                    <div class="brand-tagline">
                        AI-POWERED SMARTPHONE SHOPPING ASSISTANT
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with search_col:
        with st.form(
            "shoppie_search_form",
            clear_on_submit=True,
        ):
            input_col, submit_col = st.columns(
                [5, 1],
                vertical_alignment="center",
            )

            with input_col:
                top_query = st.text_input(
                    "Search the catalogue",
                    placeholder="Describe the smartphone you have in mind...",
                    label_visibility="collapsed",
                )

            with submit_col:
                submitted = st.form_submit_button(
                    "Search",
                    use_container_width=True,
                )

            if submitted and top_query.strip():
                queue_query(top_query)

    with action_col:
        st.markdown(
            f"""
            <div style="text-align:right;padding-top:8px;">
                <span class="pill">{len(catalogue)} smartphones</span>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ============================================================
# PROCESS PENDING QUERY
# ============================================================

if ss.pending_query:

    query = ss.pending_query
    ss.pending_query = None

    with st.spinner(
        "Looking through the catalogue..."
    ):
        run_query(query)

    st.rerun()


# ============================================================
# MAIN TWO-PANEL EXPERIENCE
# ============================================================

main, assistant = st.columns(
    [3.1, 1],
    gap="large",
)


# ============================================================
# RIGHT PANEL — SHOPPIE ASSISTANT
# ============================================================

with assistant:

    with st.container(key="shoppie_assistant"):

        st.markdown(
            """
            <div class="a-head">
                <div class="brand-mark">S</div>
                <div>
                    <div class="a-title">Shoppie</div>
                    <div class="a-sub">
                        <span class="dot"></span>
                        Here to help you choose
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        chat_history = st.container(
            height=480,
            border=False,
        )

        with chat_history:

            for message in ss.messages:

                with st.chat_message(message["role"]):
                    st.write(message["text"])

            if len(ss.messages) == 1:

                st.caption("A few ways to get started")

                for index, (symbol, suggestion) in enumerate(
                    SUGGESTIONS
                ):

                    st.button(
                        suggestion,
                        key=f"shoppie_suggestion_{index}",
                        on_click=queue_query,
                        args=(suggestion,),
                        use_container_width=True,
                    )

        typed_query = st.chat_input(
            "Tell me what you're looking for...",
        )

        if typed_query:
            queue_query(typed_query)
            st.rerun()

        st.divider()

        st.caption(
            "Shoppie uses the supplied catalogue to find and compare "
            "products. Product availability and prices should be "
            "confirmed by the commerce platform before purchase."
        )


# ============================================================
# LEFT PANEL — PRODUCT DISCOVERY
# ============================================================

with main:

    result = ss.result

    status = (
        result.get("status", "browse")
        if result
        else "browse"
    )

    if (
        result
        and isinstance(result.get("products"), pd.DataFrame)
    ):
        products = result["products"].copy()
    else:
        products = pd.DataFrame()

    # Initial browsing is explicitly labelled as catalogue browsing,
    # not personalised or ranked recommendations.
    if status == "browse":
        products = catalogue.head(BROWSE_LIMIT).copy()

    # --------------------------------------------------------
    # RESULT HEADER
    # --------------------------------------------------------

    if status == "browse":

        title = "Explore smartphones"
        subtitle = (
            "Browse the catalogue, or tell Shoppie what matters "
            "to you and we'll narrow down the options."
        )

    elif status == "success":

        title = result.get(
            "selection_description",
            "Options worth considering",
        )
        subtitle = result.get(
            "message",
            "Products matching your requirements.",
        )

    elif status == "no_results":

        title = "Let's adjust the search"
        subtitle = result.get("message", "")

    elif status == "clarification":

        title = "A little more detail"
        subtitle = result.get("message", "")

    else:

        title = "Search temporarily unavailable"
        subtitle = (
            "We couldn't complete that search. "
            "You can try again using the assistant."
        )

    header_col, reset_col = st.columns(
        [4, 1],
        vertical_alignment="center",
    )

    with header_col:

        st.markdown(
            f"""
            <p class="res-title">{title}</p>
            <p class="res-sub">{subtitle}</p>
            """,
            unsafe_allow_html=True,
        )

    with reset_col:

        if status != "browse":
            st.button(
                "New search",
                key="new_search_button",
                on_click=reset_search,
                use_container_width=True,
            )

    # --------------------------------------------------------
    # FILTER TRANSPARENCY
    # --------------------------------------------------------

    if status == "success":

        render_filter_summary(
            result.get("filters", [])
        )

        if result.get("ai_used"):
            st.caption("Shoppie AI · Llama 3.2 · Local inference")
        elif result.get("fallback_used"):
            st.caption(
                "Shoppie · Deterministic fallback "
                "(local AI service unavailable)"
            )

    # --------------------------------------------------------
    # NO RESULTS / CLARIFICATION / ERROR
    # --------------------------------------------------------

    if status == "no_results":

        st.info(
            "Nothing in the catalogue satisfies every mandatory "
            "requirement in this search. Shoppie has not silently "
            "removed any of your requirements."
        )

        st.caption(
            "Try changing one requirement, such as your budget "
            "or minimum storage, and search again."
        )

    elif status == "clarification":

        st.info(
            "Tell Shoppie a little more in the conversation panel. "
            "A budget, a must-have feature or your intended usage "
            "would be a useful starting point."
        )

    elif status == "error":

        st.error(
            "The search could not be completed. Please try again."
        )

    # --------------------------------------------------------
    # PRODUCT GRID
    # --------------------------------------------------------

    result = st.session_state.get("result")
    if not isinstance(result, dict):
        result = {
            "status": "success",
            "products": catalogue.copy(),
            "eligible_products": catalogue.copy(),
            "filters": [],
            "eligible_count": len(catalogue),
            "displayed_count": len(catalogue),
            "selection_description": "Explore all 500 phones",
            "sort_by": "recommended",
            "sort_label": "Catalogue",
            "show_all": True,
            "ai_used": False,
            "fallback_used": False,
            "metrics": {},
        }
        st.session_state["result"] = result

    if status == "browse":
        products = catalogue.head(BROWSE_LIMIT).copy()

    elif status == "success":
        # Sort the full eligible set without rerunning Shoppie's AI.
        products = result.get(
            "eligible_products",
            result.get("products", pd.DataFrame())
        ).copy()

        sort_options = [
            "Recommended",
            "Price: Low to High",
            "Price: High to Low",
            "Battery: High to Low",
            "Weight: Low to High",
        ]

        sort_col, count_col = st.columns([2, 2])

        with sort_col:
            selected_sort = st.selectbox(
                "Sort products",
                options=sort_options,
                key="display_sort",
            )

        sort_columns = {
            "Price: Low to High": ("Price (INR)", True),
            "Price: High to Low": ("Price (INR)", False),
            "Battery: High to Low": ("Battery (mAh)", False),
            "Weight: Low to High": ("Weight (g)", True),
        }

        if selected_sort in sort_columns:
            column, ascending = sort_columns[selected_sort]
            if column in products.columns:
                products[column] = pd.to_numeric(
                    products[column], errors="coerce"
                )
                products = products.sort_values(
                    column,
                    ascending=ascending,
                    na_position="last",
                    kind="stable",
                )

        if not result.get("show_all", False):
            limit = result.get("requested_limit") or 5
            products = products.head(int(limit))

        with count_col:
            st.caption(
                f"{result.get('eligible_count', len(products))} eligible · "
                f"{len(products)} displayed"
            )

        result["displayed_count"] = len(products)

    else:
        products = result.get("products", pd.DataFrame()).copy()

    # --------------------------------------------------------
    # PAGINATED PRODUCT GRID
    # --------------------------------------------------------
    total_products = len(products)
    total_pages = max(1, (total_products + PAGE_SIZE - 1) // PAGE_SIZE)
    ss.setdefault("catalogue_page", 0)
    ss.catalogue_page = min(ss.catalogue_page, total_pages - 1)
    page = ss.catalogue_page
    start = page * PAGE_SIZE
    end = min(start + PAGE_SIZE, total_products)
    st.caption(
        f"Showing {start + 1}–{end} of {total_products} products"
    )
    grid_products = products.iloc[start:end]
    grid_columns = st.columns(4, gap="medium")
    for index, (_, product) in enumerate(grid_products.iterrows()):
        with grid_columns[index % 4]:
            render_product_card(product, start + index)

    previous_col, page_col, next_col = st.columns([1, 2, 1])
    with previous_col:
        if st.button(
            "← Previous",
            disabled=(page == 0),
            use_container_width=True,
            key="previous_catalogue_page",
        ):
            ss.catalogue_page -= 1
            st.rerun()
    with page_col:
        st.markdown(
            f"<div style='text-align:center;padding:10px'>"
            f"Page {page + 1} of {total_pages}</div>",
            unsafe_allow_html=True,
        )
    with next_col:
        if st.button(
            "Next →",
            disabled=(page >= total_pages - 1),
            use_container_width=True,
            key="next_catalogue_page",
        ):
            ss.catalogue_page += 1
            st.rerun()


# ============================================================
# FIXED COMPARISON DOCK
# ============================================================

if (
    st.session_state.get("compare")
    or st.session_state.get("cart")
):
    st.markdown(
        """
        <style>
        div.st-key-compare_dock {
            position: fixed !important;
            right: 24px !important;
            bottom: 24px !important;
            width: 245px !important;
            z-index: 999999 !important;
            background: #ffffff !important;
            border: 1px solid #7452b5 !important;
            border-radius: 14px !important;
            padding: 10px !important;
            box-shadow: 0 5px 24px rgba(0,0,0,0.24) !important;
            opacity: 1 !important;
        }
        div.st-key-compare_dock button {
            background: #6842a6 !important;
            color: #ffffff !important;
            border: none !important;
            opacity: 1 !important;
            font-weight: 700 !important;
            min-height: 44px !important;
        }
        div.st-key-compare_dock button:hover {
            background: #503080 !important;
            color: #ffffff !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    with st.container(key="compare_dock"):
        compare_count = len(st.session_state.compare)
        cart_count = sum(st.session_state.get("cart", {}).values())
        if compare_count:
            if st.button(
                f"Compare phones ({compare_count})",
                key="floating_compare_button",
                use_container_width=True,
            ):
                st.session_state.compare_dialog_open = True
                st.rerun()
        if st.button(
            f"🛒 Cart ({cart_count})",
            key="floating_cart_button",
            type="primary",
            use_container_width=True,
        ):
            st.session_state.cart_dialog_open = True
            st.rerun()

# Only one Streamlit dialog may open during a script run.
if st.session_state.get("checkout_preview_open"):
    checkout_popup()
elif st.session_state.get("buy_now_product_id"):
    buy_now_popup()
elif st.session_state.get("cart_dialog_open"):
    cart_popup()
elif st.session_state.get("compare_dialog_open"):
    comparison_popup()


# ============================================================
# FOOTER
# ============================================================

st.markdown(    """    <div style="text-align:center;padding:12px 0 22px;                color:#888493;font-size:12px;">        <strong>Specora</strong> · AI-powered smartphone shopping assistant.        <br>        Powered by Shoppie, your personal shopping assistant.    </div>    """,    unsafe_allow_html=True,)
