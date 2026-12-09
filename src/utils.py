import json


def get_transactions(filepath: str) -> list:
    """
    Читает JSON-файл и возвращает список словарей с транзакциями.
    Если файл не найден, пуст или содержит не список — вернёт [].
    """
    try:
        with open(filepath, encoding="utf-8") as json_file:
            data = json.load(json_file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []
    if isinstance(data, list):
        return data
    return []
