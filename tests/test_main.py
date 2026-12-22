import json
from typing import Any

import pytest

from src.main import (
    apply_filters,
    ask_yes_no,
    format_date,
    get_amount_info,
    get_status,
    load_transactions,
    main,
    mask_number,
    print_transactions,
)


@pytest.fixture
def transactions() -> list[dict[str, Any]]:
    return [
        {
            "id": 1,
            "state": "EXECUTED",
            "date": "2019-12-08T11:46:05.834465",
            "description": "Открытие вклада",
            "from": "Счет 64686473648512345432",
            "to": "Счет 6468647364851234321",
            "operationAmount": {
                "amount": "40542.00",
                "currency": {"name": "руб.", "code": "RUB"},
            },
        },
        {
            "id": 2,
            "state": "EXECUTED",
            "date": "2019-11-12T11:46:05.834465",
            "description": "Перевод с карты на карту",
            "from": "MasterCard 7771273687372737",
            "to": "Visa Platinum 1293387364859203",
            "operationAmount": {
                "amount": "130.00",
                "currency": {"name": "USD", "code": "USD"},
            },
        },
        {
            "id": 3,
            "state": "CANCELED",
            "date": "2018-07-18T11:46:05.834465",
            "description": "Перевод организации",
            "from": "Visa Platinum 7492653648537202",
            "to": "Счет 64686473648512340034",
            "operationAmount": {
                "amount": "8390.00",
                "currency": {"name": "руб.", "code": "RUB"},
            },
        },
    ]


@pytest.fixture
def json_file(tmp_path: Any, transactions: list[dict[str, Any]]) -> str:
    """Создаёт временный JSON-файл с транзакциями."""
    file_path = tmp_path / "operations.json"
    file_path.write_text(json.dumps(transactions, ensure_ascii=False), encoding="utf-8")
    return str(file_path)


def test_load_transactions_json(json_file: str, transactions: list[dict[str, Any]]) -> None:
    assert load_transactions(json_file) == transactions


def test_load_transactions_csv(tmp_path: Any) -> None:
    file_path = tmp_path / "operations.csv"
    file_path.write_text(
        "id,description,amount\n1,Перевод,100\n2,Вклад,200\n",
        encoding="utf-8",
    )
    result = load_transactions(str(file_path))
    assert result == [
        {"id": "1", "description": "Перевод", "amount": "100"},
        {"id": "2", "description": "Вклад", "amount": "200"},
    ]


def test_load_transactions_xlsx(tmp_path: Any) -> None:
    from openpyxl import Workbook

    workbook = Workbook()
    sheet = workbook.active
    sheet.append(["id", "description", "amount"])
    sheet.append([1, "Перевод", 100])
    file_path = str(tmp_path / "operations.xlsx")
    workbook.save(file_path)
    assert load_transactions(file_path) == [{"id": 1, "description": "Перевод", "amount": 100}]


def test_load_transactions_unknown_format(tmp_path: Any) -> None:
    with pytest.raises(ValueError, match="Неизвестный формат файла"):
        load_transactions(str(tmp_path / "operations.txt"))


@pytest.mark.parametrize(
    "value, expected",
    [
        ("Счет 6468647364851234321", "Счет **4321"),
        ("Счёт 6468647364851234321", "Счёт **4321"),
        ("MasterCard 7771273687372737", "MasterCard 7771 27** **** 2737"),
        ("Visa Platinum 1293387364859203", "Visa Platinum 1293 38** **** 9203"),
    ],
)
def test_mask_number(value: str, expected: str) -> None:
    assert mask_number(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        "Без номера",
        "Счет 123",      # меньше 4 цифр — защитная ветка
        "Счет abc",      # нет цифр вообще
    ],
)
def test_mask_number_invalid_returns_original(value: str) -> None:
    assert mask_number(value) == value


@pytest.mark.parametrize(
    "value, expected",
    [
        ("2019-12-08T11:46:05.834465", "08.12.2019"),
        ("2019-12-08T11:46:05.834465Z", "08.12.2019"),
        ("не дата", "не дата"),
    ],
)
def test_format_date(value: str, expected: str) -> None:
    assert format_date(value) == expected


def test_get_amount_info_nested() -> None:
    transaction = {"operationAmount": {"amount": "40542.00", "currency": {"code": "RUB"}}}
    assert get_amount_info(transaction) == ("40542.00", "RUB")


def test_get_amount_info_flat() -> None:
    transaction = {"amount": "130.00", "currency_code": "USD"}
    assert get_amount_info(transaction) == ("130.00", "USD")


def test_get_status_valid(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("builtins.input", lambda _: "EXECUTED")
    assert get_status() == "EXECUTED"


def test_get_status_lower_case(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("builtins.input", lambda _: "executed")
    assert get_status() == "EXECUTED"


def test_get_status_repeats_until_valid(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    answers = iter(["test", "Executed"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))
    assert get_status() == "EXECUTED"
    out = capsys.readouterr().out
    assert 'Статус операции "test" недоступен.' in out


@pytest.mark.parametrize(
    "answer, expected",
    [("да", True), ("Да", True), ("ДА", True), ("yes", True), ("нет", False), ("", False)],
)
def test_ask_yes_no(monkeypatch: pytest.MonkeyPatch, answer: str, expected: bool) -> None:
    monkeypatch.setattr("builtins.input", lambda _: answer)
    assert ask_yes_no("Тест?") is expected


def test_print_transactions(
    transactions: list[dict[str, Any]], capsys: pytest.CaptureFixture[str]
) -> None:
    print_transactions(transactions)
    out = capsys.readouterr().out
    assert "Всего банковских операций в выборке: 3" in out

    assert "08.12.2019 Открытие вклада" in out
    assert "Счет **5432" in out
    assert "Счет **4321" in out
    assert "Сумма: 40542.00 RUB" in out

    assert "12.11.2019 Перевод с карты на карту" in out
    assert "MasterCard 7771 27** **** 2737" in out
    assert "Visa Platinum 1293 38** **** 9203" in out
    assert "Сумма: 130.00 USD" in out

    assert "18.07.2018 Перевод организации" in out
    assert "Visa Platinum 7492 65** **** 7202" in out
    assert "Счет **0034" in out
    assert "Сумма: 8390.00 RUB" in out


def test_print_transactions_without_from(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Ветка, когда у транзакции нет поля from."""
    transaction = {
        "id": 5,
        "date": "2019-01-01T00:00:00",
        "description": "Открытие вклада",
        "to": "Счет 6468647364851234321",
        "amount": "100.00",
        "currency_code": "RUB",
    }
    print_transactions([transaction])
    out = capsys.readouterr().out
    assert "Счет **4321" in out
    assert out.count("Сумма") == 1


def test_apply_filters_rubles_only(
    monkeypatch: pytest.MonkeyPatch, transactions: list[dict[str, Any]]
) -> None:
    answers = iter(["нет", "да", "нет"])  # сортировка, рублевые, поиск
    monkeypatch.setattr("builtins.input", lambda _: next(answers))
    result = apply_filters(transactions, filter_mode="all")
    assert [item["id"] for item in result] == [1, 3]


def test_apply_filters_search_word(
    monkeypatch: pytest.MonkeyPatch, transactions: list[dict[str, Any]]
) -> None:
    answers = iter(["нет", "нет", "да", "вклад"])  # сортировка, рублевые, поиск, слово
    monkeypatch.setattr("builtins.input", lambda _: next(answers))
    result = apply_filters(transactions, filter_mode="all")
    assert [item["id"] for item in result] == [1]


def test_apply_filters_sort_descending(
    monkeypatch: pytest.MonkeyPatch, transactions: list[dict[str, Any]]
) -> None:
    answers = iter(["да", "по убыванию", "нет", "нет"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))
    result = apply_filters(transactions, filter_mode="all")
    assert [item["id"] for item in result] == [3, 2, 1]


def test_main_full_scenario(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    json_file: str,
) -> None:
    # выбор формата, путь к файлу, статус, сортировка, рублевые, поиск
    answers = iter(["1", json_file, "EXECUTED", "нет", "да", "нет"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))
    main()
    out = capsys.readouterr().out
    assert "Добро пожаловать в программу работы с банковскими транзакциями" in out
    assert "Для обработки выбран JSON-файл." in out
    assert 'Операции отфильтрованы по статусу "EXECUTED"' in out
    assert "Всего банковских операций в выборке: 1" in out
    assert "Открытие вклада" in out
    assert "Счет **5432" in out


def test_main_no_transactions_found(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    json_file: str,
) -> None:
    answers = iter(["1", json_file, "PENDING", "нет", "нет", "нет"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))
    main()
    out = capsys.readouterr().out
    assert "Не найдено ни одной транзакции, подходящей под ваши условия фильтрации" in out


def test_main_invalid_choice(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("builtins.input", lambda _: "9")
    main()
    out = capsys.readouterr().out
    assert "Некорректный выбор, программа завершена." in out
