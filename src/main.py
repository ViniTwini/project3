import csv
import json
import re
from collections.abc import Callable
from datetime import datetime
from typing import Any

from openpyxl import load_workbook

from src.masks import get_mask_account, get_mask_card_number
from src.services import process_bank_search

VALID_STATUSES = ("EXECUTED", "CANCELED", "PENDING")


def load_transactions(file_path: str) -> list[dict[str, Any]]:
    """Загружает транзакции из JSON-, CSV- или XLSX-файла."""
    extension = file_path.rsplit(".", maxsplit=1)[-1].lower()
    if extension == "json":
        with open(file_path, encoding="utf-8") as file:
            data = json.load(file)
        return data if isinstance(data, list) else []
    if extension == "csv":
        with open(file_path, encoding="utf-8") as file:
            return list(csv.DictReader(file))
    if extension == "xlsx":
        workbook = load_workbook(filename=file_path, read_only=True)
        sheet = workbook.active
        if sheet is None:
            return []
        rows = sheet.iter_rows(values_only=True)
        headers = next(rows)
        return [dict(zip(headers, row)) for row in rows]
    raise ValueError("Неизвестный формат файла")


def get_status() -> str:
    """Запрашивает у пользователя статус операций до ввода корректного."""
    print("Введите статус, по которому необходимо выполнить фильтрацию.")
    print("Доступные для фильтровки статусы: EXECUTED, CANCELED, PENDING")
    while True:
        status = input("Пользователь: ").strip().upper()
        if status in VALID_STATUSES:
            print(f'Операции отфильтрованы по статусу "{status}"')
            return status
        print(f'Статус операции "{status}" недоступен.')


def ask_yes_no(question: str) -> bool:
    """Задаёт вопрос с ответом Да/Нет и возвращает булев результат."""
    answer = input(f"{question} Да/Нет\nПользователь: ").strip().lower()
    return answer in ("да", "yes", "y")


def ask_sort_order() -> str:
    """Запрашивает порядок сортировки."""
    return input("Отсортировать по возрастанию или по убыванию?\nПользователь: ").strip().lower()


def mask_number(value: str) -> str:
    """Маскирует номер счёта или карты в строке плательщика/получателя."""
    parts = value.rsplit(" ", maxsplit=1)
    if len(parts) != 2:
        return value
    name, number = parts
    digits = re.sub(r"\D", "", number)
    if len(digits) == 16:
        return f"{name} {get_mask_card_number(digits)}"
    if len(digits) >= 4:
        return f"{name} {get_mask_account(digits)}"
    return value


def get_amount_info(transaction: dict[str, Any]) -> tuple[str, str]:
    """Достаёт сумму и код валюты из транзакции в любом из форматов."""
    operation_amount = transaction.get("operationAmount")
    if isinstance(operation_amount, dict):
        currency = operation_amount.get("currency", {})
        return str(operation_amount.get("amount", "0")), str(currency.get("code", ""))
    return (
        str(transaction.get("amount", "0")),
        str(transaction.get("currency_code", transaction.get("currency", ""))),
    )


def format_date(value: str) -> str:
    """Приводит дату из ISO-формата к виду ДД.ММ.ГГГГ."""
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).strftime("%d.%m.%Y")
    except ValueError:
        return str(value)


def print_transactions(transactions: list[dict[str, Any]]) -> None:
    """Печатает итоговую выборку транзакций."""
    print("Распечатываю итоговый список транзакций...")
    print(f"Всего банковских операций в выборке: {len(transactions)}")
    for transaction in transactions:
        amount, currency = get_amount_info(transaction)
        print(
            f"\n{format_date(transaction.get('date', ''))} "
            f"{transaction.get('description', '')}"
        )
        from_info = transaction.get("from")
        to_info = transaction.get("to")
        if from_info:
            print(mask_number(str(from_info)))
        if to_info:
            print(mask_number(str(to_info)))
        print(f"Сумма: {amount} {currency}")


def apply_filters(
    transactions: list[dict[str, Any]],
    filter_mode: str,
) -> list[dict[str, Any]]:
    """Применяет к выборке фильтры сортировки, валюты и поиска по слову."""
    result = transactions

    if ask_yes_no("Отсортировать операции по дате?"):
        order = ask_sort_order()
        result = sorted(
            result,
            key=lambda transaction: transaction.get("date", ""),
            reverse=order != "по возрастанию",
        )

    if ask_yes_no("Выводить только рублевые транзакции?"):
        result = [transaction for transaction in result if get_amount_info(transaction)[1] == "RUB"]

    if ask_yes_no("Отфильтровать список транзакций по определенному слову в описании?"):
        search = input("Введите слово для поиска: ").strip()
        result = process_bank_search(result, search)

    return result if filter_mode == "all" else result


def main() -> None:
    """Основная логика: меню, загрузка файла, фильтрация и вывод."""
    print("Привет! Добро пожаловать в программу работы с банковскими транзакциями.")
    print("Выберите необходимый пункт меню:")
    print("1. Получить информацию о транзакциях из JSON-файла")
    print("2. Получить информацию о транзакциях из CSV-файла")
    print("3. Получить информацию о транзакциях из XLSX-файла")

    choice = input("Пользователь: ").strip()
    loaders: dict[str, tuple[str, Callable[[str], list[dict[str, Any]]]]] = {
        "1": ("JSON", load_transactions),
        "2": ("CSV", load_transactions),
        "3": ("XLSX", load_transactions),
    }
    if choice not in loaders:
        print("Некорректный выбор, программа завершена.")
        return
    print(f"Для обработки выбран {loaders[choice][0]}-файл.")

    file_path = input("Введите путь к файлу: ").strip()
    transactions = load_transactions(file_path)

    status = get_status()
    transactions = [
        transaction
        for transaction in transactions
        if str(transaction.get("state", "")).upper() == status
    ]

    if not transactions:
        print("Не найдено ни одной транзакции, подходящей под ваши условия фильтрации")
        return

    transactions = apply_filters(transactions, filter_mode="all")

    if not transactions:
        print("Не найдено ни одной транзакции, подходящей под ваши условия фильтрации")
        return

    print_transactions(transactions)


if __name__ == "__main__":
    main()
