from decimal import Decimal

from finance_app.services import convert_rubles, normalize_currency, normalize_sort


def test_normalize_sort_allows_only_sql_directions():
    assert normalize_sort("asc") == "ASC"
    assert normalize_sort("desc") == "DESC"
    assert normalize_sort("DROP TABLE operations") == "DESC"


def test_normalize_currency_falls_back_to_rub():
    assert normalize_currency("usd") == "USD"
    assert normalize_currency("EUR") == "EUR"
    assert normalize_currency("JPY") == "RUB"


def test_convert_rubles_rounds_to_two_digits():
    assert convert_rubles(Decimal("925.00"), Decimal("92.50")) == Decimal("10.00")

