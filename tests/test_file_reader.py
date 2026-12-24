from pathlib import Path
from typing import Any
from unittest import mock

import pandas as pd

from src.file_reader import get_transactions_from_csv, get_transactions_from_excel

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def test_get_transactions_from_csv_with_patch(tmp_path: Any) -> None:
    """Тест: patch подменяет файловый объект при чтении CSV."""
    csv_data = "id;state;date;amount\n1;EXECUTED;2023-01-01;1000\n"
    fake_file = mock.mock_open(read_data=csv_data)
    with mock.patch("builtins.open", fake_file):
        result = get_transactions_from_csv("fake_path.csv")
    assert result == [{"id": "1", "state": "EXECUTED", "date": "2023-01-01", "amount": "1000"}]


def test_get_transactions_from_csv_file_not_found() -> None:
    """Тест: при отсутствии файла возвращается пустой список."""
    with mock.patch("builtins.open", side_effect=FileNotFoundError):
        result = get_transactions_from_csv("fake_path.csv")
    assert result == []


def test_get_transactions_from_excel_with_mock() -> None:
    """Тест: patch подменяет pd.read_excel заглушкой."""
    fake_df = pd.DataFrame([{"id": 1, "state": "EXECUTED", "amount": 1000}])
    with mock.patch("src.file_reader.pd.read_excel") as mocked_read:
        mocked_read.return_value = fake_df
        result = get_transactions_from_excel("fake_path.xlsx")
    mocked_read.assert_called_once_with("fake_path.xlsx")
    assert result == [{"id": 1, "state": "EXECUTED", "amount": 1000}]


def test_get_transactions_from_excel_file_not_found() -> None:
    """Тест: при отсутствии Excel-файла возвращается пустой список."""
    with mock.patch("src.file_reader.pd.read_excel", side_effect=FileNotFoundError):
        result = get_transactions_from_excel("fake_path.xlsx")
    assert result == []


def test_real_csv() -> None:
    """Интеграционный тест чтения реального CSV-файла."""
    result = get_transactions_from_csv(str(DATA_DIR / "transactions.csv"))
    assert isinstance(result, list)
    assert len(result) > 0
    assert isinstance(result[0], dict)
