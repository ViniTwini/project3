import json
from unittest import mock

from src.utils import get_transactions


def test_read_valid_file() -> None:
    """Валидный JSON со списком возвращает список словарей."""
    data = '[{"amount": 100, "id": 1}]'
    with mock.patch("builtins.open", mock.mock_open(read_data=data)):
        assert get_transactions("fake.json") == [{"amount": 100, "id": 1}]


def test_not_a_list() -> None:
    """Если в файле не список — возвращается пустой список."""
    with mock.patch("builtins.open", mock.mock_open(read_data='{"id": 1}')):
        assert get_transactions("fake.json") == []


def test_file_not_found() -> None:
    """Отсутствующий файл не роняет функцию — вернётся []."""
    assert get_transactions("missing.json") == []


def test_broken_json() -> None:
    """Невалидный JSON не роняет функцию — вернётся []."""
    with mock.patch("builtins.open", mock.mock_open(read_data="{не json")):
        assert get_transactions("fake.json") == []
