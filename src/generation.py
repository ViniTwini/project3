from typing import Any, Dict, Iterator, List


def filter_by_currency(transactions: List[Dict[str, Any]], currency: str) -> Iterator[Dict[str, Any]]:
    '''Функция для поочередной выдаче транзакций'''
    return filter(lambda t: t.get("operationAmount", {}).get("currency", {}).get("name") == currency, transactions)


def transaction_descriptions(transactions: list[dict[str, Any]]) -> Iterator[str]:
    """Генератор, который по очереди выдаёт описания операций."""
    for transaction in transactions:
        yield transaction.get("description", "")


def card_number_generator(start: int, end: int) -> Iterator[str]:
    '''Генератор для номеров кард'''
    for i in range(start, end + 1):
        s = f"{i:016d}"          # 16 цифр с ведущими нулями
        yield f"{s[:4]} {s[4:8]} {s[8:12]} {s[12:]}"
