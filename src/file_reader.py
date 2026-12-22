import csv
from typing import Any

import pandas as pd


def get_transactions_from_csv(path_to_file: str) -> list[dict[str, Any]]:
    """Считывает финансовые операции из CSV-файла и возвращает их списком словарей."""
    transactions: list[dict[str, Any]] = []
    try:
        with open(path_to_file, encoding="utf-8") as file:
            reader = csv.DictReader(file, delimiter=";")
            for row in reader:
                transactions.append(dict(row))
    except FileNotFoundError:
        print(f"Файл {path_to_file} не найден")
        return []
    return transactions


def get_transactions_from_excel(path_to_file: str) -> list[dict[str, Any]]:
    """Считывает финансовые операции из Excel-файла и возвращает их списком словарей."""
    try:
        transactions_excel = pd.read_excel(path_to_file)
        transactions = transactions_excel.to_dict(orient="records")
    except FileNotFoundError:
        print(f"Файл {path_to_file} не найден")
        return []
    return list(transactions)
