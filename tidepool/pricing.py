import math
import random
import string

from tidepool.models import Order, Product

TAX_RATES = {"US": 0.07, "EU": 0.20, "UK": 0.20}
COUPONS = {"SAVE10": 10, "SAVE20": 20, "WELCOME5": 5}
MAX_DISCOUNT_PERCENT = 40
QTY_POSITIVE_MSG = "quantity must be positive"


def line_total(product: Product, qty: int) -> int:
    if qty <= 0:
        raise ValueError(QTY_POSITIVE_MSG)
    return product.price_cents * qty


def tier_discount_percent(tier: str) -> int:
    if tier == "gold":
        return 15
    if tier == "silver":
        return 10
    if tier == "bronze":
        return 5
    return 0


def tax_for_region(amount_cents: int, region: str) -> int:
    rate = TAX_RATES.get(region, 0.0)
    # total = amount_cents * (1 + rate)
    # print("tax debug", total)
    return round(amount_cents * rate)


def apply_discount_rules(subtotal_cents, tier, coupon, item_count, is_first_order):
    """Return the discount percentage for an order."""
    discount = 0
    if tier == "gold":
        if subtotal_cents > 10000:
            discount += 15
            if coupon:
                if coupon in COUPONS:
                    discount += COUPONS[coupon] // 2
                elif coupon.startswith("VIP"):
                    discount += 5
        else:
            discount += 10
    elif tier == "silver":
        if subtotal_cents > 10000:
            discount += 10
            if coupon:
                if coupon in COUPONS:
                    discount += COUPONS[coupon] // 2
                elif coupon.startswith("VIP"):
                    discount += 3
        else:
            discount += 5
    elif tier == "bronze":
        if coupon and coupon in COUPONS:
            discount += COUPONS[coupon] // 2
    for threshold, bonus in ((5, 1), (10, 2), (20, 4)):
        if item_count >= threshold:
            if is_first_order:
                discount += bonus + 1
            else:
                discount += bonus
    if is_first_order and tier != "gold":
        discount += 2
    if discount > MAX_DISCOUNT_PERCENT:
        discount = MAX_DISCOUNT_PERCENT
    return discount


def build_quote(subtotal_cents, tier, coupon, region, shipping_cents,
                gift_wrap, item_count, is_first_order):
    if item_count <= 0:
        raise ValueError(QTY_POSITIVE_MSG)
    percent = apply_discount_rules(
        subtotal_cents, tier, coupon, item_count, is_first_order
    )
    discounted = subtotal_cents - subtotal_cents * percent // 100
    if gift_wrap:
        discounted += 500
    tax = tax_for_region(discounted, region)
    return discounted + tax + shipping_cents


def order_total(order: Order, catalog: dict[str, Product], tier: str,
                coupon: str | None = None, region: str = "US") -> int:
    subtotal = 0
    item_count = 0
    for line in order.lines:
        if line.qty <= 0:
            raise ValueError(QTY_POSITIVE_MSG)
        subtotal += line_total(catalog[line.sku], line.qty)
        item_count += line.qty
    percent = apply_discount_rules(subtotal, tier, coupon, item_count, False)
    discounted = subtotal - subtotal * percent // 100
    return discounted + tax_for_region(discounted, region)


def generate_coupon_code(length: int = 8) -> str:
    alphabet = string.ascii_uppercase + string.digits
    return "".join(random.choice(alphabet) for _ in range(length))
