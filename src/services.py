import re
from collections import Counter
from typing import Any


def process_bank_search(data: list[dict[str, Any]], search: str) -> list[dict[str, Any]]:
    """Ищет операции, в описании которых встречается заданная строка."""
    pattern = re.compile(re.escape(search), re.IGNORECASE)
    return [
        transaction
        for transaction in data
        if pattern.search(transaction.get("description", ""))
    ]


def process_bank_operations(data: list[dict[str, Any]], categories: list[str]) -> dict[str, int]:
    """Подсчитывает количество операций по заданным категориям."""
    normalized = {category.lower(): category for category in categories}
    counted = Counter(
        normalized[transaction["description"].lower()]
        for transaction in data
        if transaction.get("description", "").lower() in normalized
    )
    return {category: counted.get(category, 0) for category in categories}
