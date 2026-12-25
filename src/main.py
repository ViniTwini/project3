from typing import Any
from datetime import datetime

from src.processing import filter_by_state, sort_by_date
from src.services import process_bank_search
from src.utils import get_transactions, get_transactions_csv, get_transactions_excel
from src.widget import get_date, mask_account_card

VALID_STATUSES = ("EXECUTED", "CANCELED", "PENDING")

FILE_LOADERS = {
    "1": ("JSON", get_transactions),
    "2": ("CSV", get_transactions_csv),
    "3": ("XLSX", get_transactions_excel),
}


def get_amount_info(transaction: dict[str, Any]) -> tuple[str, str]:
    """Достаёт сумму и код валюты из транзакции любого формата.

    Для JSON сумма вложена в operationAmount, для CSV/XLSX — в полях amount
    и currency_code (или currency_name в файлах курса).
    """
    operation_amount = transaction.get("operationAmount")
    if isinstance(operation_amount, dict):
        currency = operation_amount.get("currency", {})
        return str(operation_amount.get("amount", "0")), str(currency.get("code", ""))
    currency = str(
        transaction.get("currency_code", transaction.get("currency_name", ""))
    )
    return str(transaction.get("amount", "0")), currency


def get_status() -> str:
    """Запрашивает у пользователя статус операций до ввода корректного."""
    print("Введите статус, по которому необходимо выполнить фильтрацию.")
    print("Доступные для фильтровки статусы: EXECUTED, CANCELED, PENDING")
    while True:
        raw = input("Пользователь: ").strip()
        status = raw.upper()
        if status in VALID_STATUSES:
            print(f'Операции отфильтрованы по статусу "{status}"')
            return status
        print(f'Статус операции "{raw}" недоступен.')


def ask_yes_no(question: str) -> bool:
    """Задаёт вопрос с ответом Да/Нет и возвращает булев результат."""
    answer = input(f"{question} Да/Нет\nПользователь: ").strip().lower()
    return answer in ("да", "yes", "y")


def safe_mask(value: str) -> str:
    """Маскирует реквизиты, возвращая исходную строку при неопознанном формате."""
    try:
        return mask_account_card(value)
    except ValueError:
        return value


def safe_date(raw_date: Any) -> str:
    """Форматирует дату в ДД.ММ.ГГГГ без падения на нестандартных данных."""
    if isinstance(raw_date, datetime):
        return raw_date.strftime("%d.%m.%Y")
    try:
        return get_date(str(raw_date))
    except ValueError:
        return str(raw_date)


def print_transactions(transactions: list[dict[str, Any]]) -> None:
    """Печатает итоговую выборку через get_date и mask_account_card."""
    print("Распечатываю итоговый список транзакций...")
    print(f"Всего банковских операций в выборке: {len(transactions)}")
    for transaction in transactions:
        amount, currency = get_amount_info(transaction)
        date_str = safe_date(transaction.get("date", ""))
        print(f"\n{date_str} {transaction.get('description', '')}")
        from_info = transaction.get("from")
        to_info = transaction.get("to")
        if from_info:
            print(safe_mask(str(from_info)))
        if to_info:
            print(safe_mask(str(to_info)))
        print(f"Сумма: {amount} {currency}")


def apply_filters(transactions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Применяет к выборке фильтры сортировки, валюты и поиска по слову."""
    result = transactions

    if ask_yes_no("Отсортировать операции по дате?"):
        order = input(
            "Отсортировать по возрастанию или по убыванию?\nПользователь: "
        ).strip().lower()
        result = sort_by_date(result, reverse=order != "по убыванию")

    if ask_yes_no("Выводить только рублевые транзакции?"):
        result = [
            transaction for transaction in result if get_amount_info(transaction)[1] == "RUB"
        ]

    if ask_yes_no("Отфильтровать список транзакций по определенному слову в описании?"):
        search = input("Введите слово для поиска: ").strip()
        result = process_bank_search(result, search)

    return result


def main() -> None:
    """Основная логика: меню, загрузка файла, фильтрация и вывод."""
    print("Привет! Добро пожаловать в программу работы с банковскими транзакциями.")
    print("Выберите необходимый пункт меню:")
    print("1. Получить информацию о транзакциях из JSON-файла")
    print("2. Получить информацию о транзакциях из CSV-файла")
    print("3. Получить информацию о транзакциях из XLSX-файла")

    choice = input("Пользователь: ").strip()
    if choice not in FILE_LOADERS:
        print("Некорректный выбор, программа завершена.")
        return
    print(f"Для обработки выбран {FILE_LOADERS[choice][0]}-файл.")

    file_path = input("Введите путь к файлу: ").strip()
    transactions = FILE_LOADERS[choice][1](file_path)

    status = get_status()
    transactions = filter_by_state(transactions, status)

    if not transactions:
        print("Не найдено ни одной транзакции, подходящей под ваши условия фильтрации")
        return

    transactions = apply_filters(transactions)

    if not transactions:
        print("Не найдено ни одной транзакции, подходящей под ваши условия фильтрации")
        return

    print_transactions(transactions)


if __name__ == "__main__":
    main()
