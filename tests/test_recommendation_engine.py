
import pandas as pd
import pytest

from src.recommendation_engine import (
    extract_result_intent,
    filter_products,
)


def test_one_most_expensive():
    intent = extract_result_intent("1 most expensive")

    assert intent["limit"] == 1
    assert intent["sort_by"] == "price_high"


def test_one_most_expensive_in_sentence():
    intent = extract_result_intent(
        "Show me one most expensive phone."
    )

    assert intent["limit"] == 1
    assert intent["sort_by"] == "price_high"


def test_cheapest_three():
    intent = extract_result_intent("Show me the cheapest three phones.")

    assert intent["limit"] == 3
    assert intent["sort_by"] == "price_low"


def test_show_all():
    intent = extract_result_intent("Show me all matching products.")

    assert intent["show_all"] is True
    assert intent["limit"] is None


def test_battery_priority():
    intent = extract_result_intent(
        "Battery matters more than everything else."
    )

    assert intent["priority_preferences"] == ["battery"]


def test_hard_filtering_and_unknown_values():
    df = pd.DataFrame({
        "Product Name": ["A", "B", "C"],
        "Price (INR)": [15000, 18000, None],
        "Storage (GB)": [256, 512, 256],
        "5G": [True, True, True],
        "NFC": [True, None, False],
    })

    result, _ = filter_products(
        df,
        {
            "max_price": 20000,
            "min_storage": 256,
            "5G": True,
            "NFC": True,
        },
    )

    assert result["Product Name"].tolist() == ["A"]


def test_missing_storage_does_not_pass():
    df = pd.DataFrame({
        "Product Name": ["A", "B"],
        "Price (INR)": [15000, 16000],
        "Storage (GB)": [None, 256],
    })

    result, _ = filter_products(
        df,
        {"min_storage": 256},
    )

    assert result["Product Name"].tolist() == ["B"]


def test_cheapest_three_natural_word_order():
    intent = extract_result_intent(
        "I want the cheapest three phones."
    )

    assert intent["limit"] == 3
    assert intent["sort_by"] == "price_low"


print("Recommendation engine tests loaded.")
