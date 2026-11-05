
import pytest

from src.ai_query_interpreter import interpret_query


@pytest.fixture(scope="module")
def initial_result():
    return interpret_query(
        "Find me a phone under ₹20,000 with 5G, "
        "at least 256GB storage and good battery capacity."
    )


def test_initial_constraints(initial_result):
    assert initial_result["hard"].get("max_price") == 20000
    assert initial_result["hard"].get("min_storage") == 256
    assert initial_result["hard"].get("5G") is True
    assert initial_result["preferences"] == ["battery"]


def test_followup_preserves_context(initial_result):
    result = interpret_query(
        "Actually, battery matters more than everything else.",
        initial_result["context"],
    )

    assert result["hard"].get("max_price") == 20000
    assert result["hard"].get("min_storage") == 256
    assert result["hard"].get("5G") is True
    assert result["preferences"] == ["battery"]


def test_add_nfc(initial_result):
    second = interpret_query(
        "Actually, battery matters more than everything else.",
        initial_result["context"],
    )

    result = interpret_query(
        "It must also have NFC.",
        second["context"],
    )

    assert result["hard"].get("NFC") is True
    assert result["hard"].get("max_price") == 20000
    assert result["hard"].get("5G") is True
    assert result["preferences"] == ["battery"]


def test_remove_only_budget(initial_result):
    result = interpret_query(
        "Forget the budget limit.",
        {
            "hard": {
                "max_price": 20000,
                "min_storage": 256,
                "5G": True,
                "NFC": True,
            },
            "preferences": ["battery"],
        },
    )

    assert "max_price" not in result["hard"]
    assert result["hard"].get("min_storage") == 256
    assert result["hard"].get("5G") is True
    assert result["hard"].get("NFC") is True
    assert result["preferences"] == ["battery"]


def test_independent_request():
    result = interpret_query(
        "Find a lightweight phone with a good display."
    )

    assert result["hard"] == {}
    assert set(result["preferences"]) == {"lightweight", "display"}


def test_ram_and_storage_are_distinguished():
    result = interpret_query(
        "Find a phone with 8GB RAM and 256GB storage."
    )

    assert result["hard"].get("min_ram") == 8
    assert result["hard"].get("min_storage") == 256
