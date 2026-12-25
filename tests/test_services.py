import pytest

from src.services import process_bank_operations, process_bank_search


@pytest.fixture
def transactions() -> list[dict]:
    return [
        {"id": 1, "description": "Перевод организации", "amount": 100},
        {"id": 2, "description": "Открытие вклада", "amount": 200},
        {"id": 3, "description": "Перевод с карты на карту", "amount": 300},
        {"id": 4, "description": "перевод со счета на счет", "amount": 400},
    ]


@pytest.mark.parametrize(
    "search, expected_ids",
    [
        ("перевод", [1, 3, 4]),
        ("Перевод", [1, 3, 4]),
        ("вклад", [2]),
        ("кредит", []),
        ("", [1, 2, 3, 4]),
    ],
)
def test_process_bank_search(transactions: list[dict], search: str, expected_ids: list[int]) -> None:
    result = process_bank_search(transactions, search)
    assert [item["id"] for item in result] == expected_ids


def test_process_bank_search_special_chars(transactions: list[dict]) -> None:
    assert process_bank_search(transactions, "(п.)") == []


def test_process_bank_operations(transactions: list[dict]) -> None:
    categories = ["Перевод организации", "Открытие вклада", "Кредит"]
    result = process_bank_operations(transactions, categories)
    assert result == {"Перевод организации": 1, "Открытие вклада": 1, "Кредит": 0}


def test_process_bank_operations_case_insensitive(transactions: list[dict]) -> None:
    result = process_bank_operations(transactions, ["перевод с карты на карту"])
    assert result == {"перевод с карты на карту": 1}
