import os
from typing import Any, Dict
from dotenv import load_dotenv

import requests

load_dotenv('.env')

API_KEY = os.getenv('API_KEY')


API_URL = "https://api.apilayer.com/exchangerates_data/latest"


def get_transaction_amount_in_rub(transaction: Dict[str, Any]) -> float:
    """
    Возвращает сумму транзакции в рублях.
    """
    try:
        amount = float(transaction["operationAmount"]["amount"])
        currency = transaction["operationAmount"]["currency"]["code"]
    except (KeyError, TypeError, ValueError):
        return 0.0

    if currency == "RUB":
        return amount
    if currency not in ("USD", "EUR"):
        return 0.0

    api_key = os.getenv("API_KEY")
    if not api_key:
        return 0.0

    payload = {"base": currency, "symbols": "RUB"}
    try:
        response = requests.get(API_URL, params=payload, headers={"apikey": api_key}, timeout=10)
        response.raise_for_status()
        rate = float(response.json()["rates"]["RUB"])
    except (requests.RequestException, KeyError, ValueError):
        return 0.0

    return round(amount * rate, 2)
