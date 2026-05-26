from decimal import Decimal, ROUND_HALF_UP

import requests

from finance_app.config import RATE_SERVICE_URL


VALID_CURRENCIES = {"RUB", "USD", "EUR"}


def normalize_sort(value):
    return "ASC" if value == "asc" else "DESC"


def normalize_currency(value):
    currency = (value or "RUB").upper()
    return currency if currency in VALID_CURRENCIES else "RUB"


def fetch_rate(currency):
    if currency == "RUB":
        return Decimal("1")

    response = requests.get(
        f"{RATE_SERVICE_URL}/rate",
        params={"currency": currency},
        timeout=5,
    )
    response.raise_for_status()
    return Decimal(str(response.json()["rate"]))


def convert_rubles(value, rate):
    converted = Decimal(value) / Decimal(rate)
    return converted.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

