import csv
import json
import logging
from typing import Any

from openpyxl import load_workbook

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
        logger.error("Ошибка при чтении файла %s: %s", filepath, ex)
        return []
    if not isinstance(data, list):
        logger.error("Данные в файле %s не являются списком транзакций", filepath)
        return []
    logger.info("Файл %s успешно открыт и обработан", filepath)
    return data


def get_transactions_csv(filepath: str) -> list[dict[str, Any]]:
    """
    Читает CSV-файл и возвращает список словарей с транзакциями.
    """
    for encoding in ("utf-8", "cp1251"):
        try:
            with open(filepath, encoding=encoding, newline="") as csv_file:
                reader = csv.DictReader(csv_file, delimiter=";")
                rows = [dict(row) for row in reader]
        except UnicodeDecodeError:
            continue
        except (FileNotFoundError, OSError) as ex:
            logger.error("Ошибка при чтения файла %s: %s", filepath, ex)
            return []
        logger.info("Файл %s успешно открыт и обработан (кодировка %s)", filepath, encoding)
        return rows
    logger.error("Не удалось прочитать файл %s: неизвестная кодировка", filepath)
    return []


def get_transactions_excel(filepath: str) -> list[dict[str, Any]]:
    """
    Читает XLSX-файл и возвращает список словарей с транзакциями.
    """
    try:
        workbook = load_workbook(filename=filepath, read_only=True, data_only=True)
    except (FileNotFoundError, OSError) as ex:
        logger.error("Ошибка при чтении файла %s: %s", filepath, ex)
        return []
    try:
        sheet = workbook.active
        if sheet is None:
            return []
        rows = sheet.iter_rows(values_only=True)
        headers = next(rows, ())
        result = [dict(zip(headers, row)) for row in rows]
    finally:
        workbook.close()  # read_only-книга держит файл — закрываем явно
    logger.info("Файл %s успешно открыт и обработан", filepath)
    return result
