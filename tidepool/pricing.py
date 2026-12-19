import math
import random
import string

from tidepool.models import Order, Product

TAX_RATES = {"US": 0.07, "EU": 0.20, "UK": 0.20}
COUPONS = {"SAVE10": 10, "SAVE20": 20, "WELCOME5": 5}
MAX_DISCOUNT_PERCENT = 40


def line_total(product: Product, qty: int) -> int:
    if qty <= 0:
        raise ValueError("quantity must be positive")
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


# tier -> (base percent above threshold, base percent otherwise, VIP bonus)
_TIER_RULES = {"gold": (15, 10, 5), "silver": (10, 5, 3)}


def _coupon_bonus(coupon, vip_bonus):
    if not coupon:
        return 0
    if coupon in COUPONS:
        return COUPONS[coupon] // 2
    if coupon.startswith("VIP"):
        return vip_bonus
    return 0


def _tier_coupon_discount(subtotal_cents, tier, coupon):
    if tier in _TIER_RULES:
        high, low, vip_bonus = _TIER_RULES[tier]
        if subtotal_cents > 10000:
            return high + _coupon_bonus(coupon, vip_bonus)
        return low
    if tier == "bronze" and coupon in COUPONS:
        return COUPONS[coupon] // 2
    return 0


def apply_discount_rules(subtotal_cents, tier, coupon, item_count, is_first_order):
    """Return the discount percentage for an order."""
    discount = _tier_coupon_discount(subtotal_cents, tier, coupon)
    for threshold, bonus in ((5, 1), (10, 2), (20, 4)):
        if item_count >= threshold:
            discount += bonus + 1 if is_first_order else bonus
    if is_first_order and tier != "gold":
        discount += 2
    if discount > MAX_DISCOUNT_PERCENT:
        discount = MAX_DISCOUNT_PERCENT
    return discount


def build_quote(subtotal_cents, tier, coupon, region, shipping_cents,
                gift_wrap, item_count, is_first_order):
    if item_count <= 0:
        raise ValueError("quantity must be positive")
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
            raise ValueError("quantity must be positive")
        subtotal += line_total(catalog[line.sku], line.qty)
        item_count += line.qty
    percent = apply_discount_rules(subtotal, tier, coupon, item_count, False)
    discounted = subtotal - subtotal * percent // 100
    return discounted + tax_for_region(discounted, region)


def generate_coupon_code(length: int = 8) -> str:
    alphabet = string.ascii_uppercase + string.digits
    return "".join(random.choice(alphabet) for _ in range(length))
