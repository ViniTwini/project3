from unittest.mock import MagicMock, patch

import requests

from src.external_api import get_transaction_amount_in_rub


def make_transaction(currency: str, amount: str = "100") -> dict:
    return {
        "operationAmount": {
            "amount": amount,
            "currency": {"name": "Test", "code": currency},
        }
    }


def make_response(payload: dict) -> MagicMock:
    mock = MagicMock()
    mock.status_code = 200
    mock.json.return_value = payload
    return mock


@patch("src.external_api.requests.get")
def test_convert_usd(mock_get):
    mock_get.return_value = make_response({"rates": {"RUB": 90.0}})
    assert get_transaction_amount_in_rub(make_transaction("USD")) == 9000.0
    mock_get.assert_called_once()


@patch("src.external_api.requests.get")
def test_convert_eur(mock_get):
    mock_get.return_value = make_response({"rates": {"RUB": 100.0}})
    assert get_transaction_amount_in_rub(make_transaction("EUR")) == 10000.0


def test_rub_no_api_call():
    assert get_transaction_amount_in_rub(make_transaction("RUB", "31957.58")) == 31957.58


@patch("src.external_api.requests.get", side_effect=requests.RequestException("fail"))
def test_api_error_returns_zero(mock_get):
    assert get_transaction_amount_in_rub(make_transaction("USD")) == 0.0


@patch("src.external_api.requests.get")
def test_bad_payload_returns_zero(mock_get):
    mock_get.return_value = make_response({"unexpected": "key"})
    assert get_transaction_amount_in_rub(make_transaction("USD")) == 0.0


def test_unknown_currency():
    assert get_transaction_amount_in_rub(make_transaction("GBP")) == 0.0


def test_missing_fields():
    assert get_transaction_amount_in_rub({}) == 0.0
