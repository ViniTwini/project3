import csv
from typing import Any

import pandas as pd


def get_transactions_from_csv(path_to_file: str) -> list[dict[str, Any]]:
    """
    Считывает финансовые операции из CSV-файла и возвращает их списком словарей.
    """
    try:
        for encoding in ("utf-8", "cp1251"):
            try:
                with open(path_to_file, encoding=encoding) as file:
                    reader = csv.DictReader(file, delimiter=";")
                    return [dict(row) for row in reader]
            except UnicodeDecodeError:
                continue
        print(f"Не удалось прочитать файл {path_to_file}: неизвестная кодировка")
        return []
    except (FileNotFoundError, OSError):
        print(f"Файл {path_to_file} не найден")
        return []


def get_transactions_from_excel(path_to_file: str) -> list[dict[str, Any]]:
    """
    Считывает финансовые операции из Excel-файла и возвращает их списком словарей.
    """
    try:
        transactions_excel = pd.read_excel(path_to_file)
        transactions = transactions_excel.to_dict(orient="records")
    except (FileNotFoundError, ValueError, OSError):
        print(f"Файл {path_to_file} не найден или повреждён")
        return []
    return list(transactions)
