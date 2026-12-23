import json
import logging
from typing import Any

logger = logging.getLogger("utils")
if not logger.handlers:
    handler = logging.StreamHandler()
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)

def get_transactions(filepath: str) -> list[dict[str, Any]]:
    """
    Читает JSON-файл и возвращает список словарей с транзакциями.
    Если файл не найден, пуст или содержит не список — вернёт [].
    """
    try:
        with open(filepath, encoding="utf-8") as json_file:
            data = json.load(json_file)
    except (FileNotFoundError, json.JSONDecodeError) as ex:
        logger.error(f'Ошибка при чтении файла {filepath}: {ex}')
        return []
    if not isinstance(data, list):
        logger.error(f'Данные в файле {filepath} не являются списком транзакций')
        return []
    logger.info(f'Файл {filepath} успешно открыт и обработан')
    return data
