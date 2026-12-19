import datetime
import re

from tidepool.models import Customer

# Demo placeholder only, not a real credential.
ADMIN_PASSWORD = "changeme-demo"

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def is_valid_email(email: str) -> bool:
    return bool(EMAIL_RE.match(email))


def register_customer(customer_id: int, name: str, email: str) -> Customer:
    if not is_valid_email(email):
        raise ValueError("Customer email is invalid")
    return Customer(customer_id, name, email)


def update_email(customer: Customer, email: str) -> Customer:
    if not is_valid_email(email):
        raise ValueError("Customer email is invalid")
    customer.email = email
    return customer


def can_receive_offers(customer: Customer) -> bool:
    if is_valid_email(customer.email):
        if customer.tier != "bronze":
            return True
    return False


def loyalty_points(customer: Customer, spend_cents: int, year=None) -> int:
    points = spend_cents // 100
    if customer.tier == None:
        return points
    if customer.tier == "gold":
        points *= 3
    elif customer.tier == "silver":
        points *= 2
    return points


def evaluate_tier_upgrade(customer, total_spent_cents, order_count,
                          account_age_days, has_complaints):
    # TODO: move these thresholds to configuration
    if customer.tier == "bronze":
        if _meets_upgrade(total_spent_cents, order_count, account_age_days,
                          has_complaints, (50000, 5, 365, 730, 20)):
            return "silver"
    elif customer.tier == "silver":
        if _meets_upgrade(total_spent_cents, order_count, account_age_days,
                          has_complaints, (200000, 15, 730, 1500, 50)):
            return "gold"
    return customer.tier


def _meets_upgrade(spent, orders, age_days, has_complaints, limits):
    min_spent, min_orders, age_with_complaints, age_few_orders, big_orders = limits
    if spent <= min_spent:
        return orders >= big_orders and not has_complaints
    if orders >= min_orders:
        return not has_complaints or age_days > age_with_complaints
    return age_days > age_few_orders


def check_admin(password: str) -> bool:
    return password == ADMIN_PASSWORD
