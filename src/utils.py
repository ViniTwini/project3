import json


def get_transactions(operation: str) -> list:
    """
    Читает JSON-файл и возвращает список словарей с транзакциями.
    Если файл не найден, пуст или содержит не список — вернёт [].
    """
    try:
        with open('operation.json') as json_file:
            data = json.load(json_file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []
    if isinstance(data, list):
        return data
    return []
