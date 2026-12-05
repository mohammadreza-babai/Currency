
from decimal import Decimal
import project


def test_validate_currency():
    assert project.validate_currency("USD")
    assert project.validate_currency("eur")
    assert not project.validate_currency("US")
    assert not project.validate_currency("USDD")
    assert not project.validate_currency("123")


def test_validate_amount():
    assert project.validate_amount("100") == Decimal("100")
    assert project.validate_amount("10.5") == Decimal("10.5")
    assert project.validate_amount("-10") is None
    assert project.validate_amount("0") is None
    assert project.validate_amount("abc") is None


def test_convert(monkeypatch):
    def fake_get_rate(from_currency, to_currency, target_date=None):
        return Decimal("1.5")

    monkeypatch.setattr(project, "get_rate", fake_get_rate)

    assert project.convert(
        Decimal("100"),
        "USD",
        "EUR"
    ) == Decimal("150.00")


def test_convert_invalid_amount():
    assert project.convert(-10, "USD", "EUR") is None


def test_calculate_rate_change():
    result = project.calculate_rate_change(
        Decimal("1.0"),
        Decimal("1.2")
    )

    assert result["difference"] == Decimal("0.2")
    assert result["percentage"] == Decimal("20.0")


def test_search_history():
    history = [
        {"id": "1", "from": "USD", "to": "EUR"},
        {"id": "2", "from": "GBP", "to": "USD"},
        {"id": "3", "from": "EUR", "to": "GBP"}
    ]

    result = project.search_history(history, "USD")

    assert len(result) == 2


def test_calculate_statistics():
    history = [
        {"from": "USD", "amount": "100"},
        {"from": "EUR", "amount": "200"},
        {"from": "USD", "amount": "300"}
    ]

    result = project.calculate_statistics(history)

    assert result["total_conversions"] == 3
    assert result["average_amount"] == Decimal("200")
    assert result["largest_amount"] == Decimal("300")
    assert result["smallest_amount"] == Decimal("100")


def test_convert_multiple(monkeypatch):
    def fake_convert(amount, from_currency, to_currency, target_date=None):
        rates = {
            "EUR": Decimal("90.00"),
            "GBP": Decimal("75.00")
        }

        return rates.get(to_currency)

    monkeypatch.setattr(project, "convert", fake_convert)

    result = project.convert_multiple(
        Decimal("100"),
        "USD",
        ["EUR", "GBP"]
    )

    assert result["EUR"] == Decimal("90.00")
    assert result["GBP"] == Decimal("75.00")
