import os
from unittest import mock

from src.external_api import get_transaction_amount_in_rub


def _transaction(amount: str, currency: str) -> dict:
    """Формирует транзакцию в структуре API курса."""
    return {
        "operationAmount": {
            "amount": amount,
            "currency": {"name": currency, "code": currency},
        }
    }


@mock.patch.dict(os.environ, {"API_KEY": "test_key"})
@mock.patch("src.external_api.requests.get")
def test_convert_usd(mock_get: mock.Mock) -> None:
    """USD конвертируется по замоканному курсу, без реального запроса."""
    response = mock.Mock()
    response.json.return_value = {"rates": {"RUB": 90.0}}
    mock_get.return_value = response

    assert get_transaction_amount_in_rub(_transaction("100", "USD")) == 9000.0
    mock_get.assert_called_once()


@mock.patch.dict(os.environ, {"API_KEY": "test_key"})
@mock.patch("src.external_api.requests.get")
def test_convert_eur(mock_get: mock.Mock) -> None:
    """EUR конвертируется по замоканному курсу, без реального запроса."""
    response = mock.Mock()
    response.json.return_value = {"rates": {"RUB": 100.0}}
    mock_get.return_value = response

    assert get_transaction_amount_in_rub(_transaction("100", "EUR")) == 10000.0
    mock_get.assert_called_once()


def test_convert_rub() -> None:
    """Рубли конвертации не требуют — запрос не выполняется."""
    assert get_transaction_amount_in_rub(_transaction("5000", "RUB")) == 5000.0


def test_unknown_currency_no_api_call() -> None:
    """Незнакомая валюта — 0.0 и ни одного запроса к API."""
    with mock.patch("src.external_api.requests.get") as mock_get:
        assert get_transaction_amount_in_rub(_transaction("100", "GBP")) == 0.0
    mock_get.assert_not_called()


def test_no_api_key() -> None:
    """Отсутствие ключа API — 0.0 без запроса."""
    with mock.patch.dict(os.environ, {}, clear=True):
        with mock.patch("src.external_api.requests.get") as mock_get:
            assert get_transaction_amount_in_rub(_transaction("100", "USD")) == 0.0
    mock_get.assert_not_called()


def test_api_error_returns_zero() -> None:
    """Ошибка сети или некорректный ответ API — 0.0, а не исключение."""
    with mock.patch.dict(os.environ, {"API_KEY": "test_key"}):
        with mock.patch("src.external_api.requests.get", side_effect=ConnectionError):
            assert get_transaction_amount_in_rub(_transaction("100", "USD")) == 0.0

        response = mock.Mock()
        response.raise_for_status.side_effect = Exception
        with mock.patch("src.external_api.requests.get", return_value=response):
            assert get_transaction_amount_in_rub(_transaction("100", "USD")) == 0.0
