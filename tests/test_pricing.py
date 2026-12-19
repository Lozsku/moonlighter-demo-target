import pytest

from tidepool import pricing
from tidepool.models import Order, OrderLine, Product

CATALOG = {
    "A": Product("A", "Alpha", 1000, 10),
    "B": Product("B", "Beta", 5000, 10),
}


def test_line_total():
    assert pricing.line_total(CATALOG["A"], 3) == 3000


@pytest.mark.parametrize("qty", [0, -1])
def test_line_total_rejects_non_positive(qty):
    with pytest.raises(ValueError):
        pricing.line_total(CATALOG["A"], qty)


@pytest.mark.parametrize(
    "tier,expected", [("gold", 15), ("silver", 10), ("bronze", 5), ("none", 0)]
)
def test_tier_discount_percent(tier, expected):
    assert pricing.tier_discount_percent(tier) == expected


def test_tax_for_region():
    assert pricing.tax_for_region(10000, "US") == 700
    assert pricing.tax_for_region(10000, "EU") == 2000
    assert pricing.tax_for_region(10000, "MARS") == 0


@pytest.mark.parametrize(
    "args,expected",
    [
        ((20000, "gold", "SAVE10", 1, False), 20),
        ((20000, "gold", "VIPX", 1, False), 20),
        ((20000, "gold", None, 1, False), 15),
        ((5000, "gold", None, 1, False), 10),
        ((20000, "silver", "SAVE20", 1, False), 20),
        ((20000, "silver", "VIPX", 1, False), 13),
        ((5000, "silver", None, 1, False), 5),
        ((1000, "bronze", "SAVE10", 1, False), 5),
        ((1000, "bronze", None, 1, False), 0),
        ((1000, "bronze", None, 5, True), 4),
        ((1000, "bronze", None, 10, False), 3),
        ((1000, "bronze", None, 20, False), 7),
        ((20000, "gold", "SAVE20", 20, True), 35),
    ],
)
def test_apply_discount_rules(args, expected):
    assert pricing.apply_discount_rules(*args) == expected


def test_build_quote():
    total = pricing.build_quote(10000, "bronze", None, "US", 500, True, 1, False)
    # 10000 - 0 + 500 gift wrap = 10500; tax 735; shipping 500
    assert total == 10500 + 735 + 500


def test_build_quote_rejects_empty():
    with pytest.raises(ValueError):
        pricing.build_quote(0, "gold", None, "US", 0, False, 0, False)


def test_order_total():
    order = Order(1, 1, [OrderLine("A", 2), OrderLine("B", 1)])
    # subtotal 7000, gold under 100.00 gets 10% -> 6300, tax 7% -> 441
    assert pricing.order_total(order, CATALOG, "gold") == 6300 + 441


def test_order_total_rejects_bad_qty():
    order = Order(1, 1, [OrderLine("A", 0)])
    with pytest.raises(ValueError):
        pricing.order_total(order, CATALOG, "gold")


def test_generate_coupon_code():
    code = pricing.generate_coupon_code(6)
    assert len(code) == 6
    assert code.isalnum()


def test_sample_order_total():
    from tidepool.sample_data import build_catalog, build_orders

    order = build_orders()[1]
    assert pricing.order_total(order, build_catalog(), "silver") > 0


def test_total_formats_as_dollars():
    from tidepool.invoices import money

    assert money(pricing.line_total(CATALOG["A"], 3)) == "$30.00"


def test_quote_table_rendering():
    from tidepool.reports import format_table
    from tidepool.sample_data import build_customers, build_orders

    assert len(build_customers()) == 3
    assert len(build_orders()) == 4
    table = format_table(["Tier", "Percent"], [("gold", pricing.tier_discount_percent("gold"))])
    assert "gold" in table
    assert "15" in table
