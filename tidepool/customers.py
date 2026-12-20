import datetime
import re

from tidepool.models import Customer

# Demo placeholder only, not a real credential.
ADMIN_PASSWORD = "changeme-demo"

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s.]+\.[^@\s]+$")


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
        if total_spent_cents > 50000:
            if order_count >= 5:
                if not has_complaints:
                    return "silver"
                elif account_age_days > 365:
                    return "silver"
            elif account_age_days > 730:
                return "silver"
        elif order_count >= 20:
            if not has_complaints:
                return "silver"
    elif customer.tier == "silver":
        if total_spent_cents > 200000:
            if order_count >= 15:
                if not has_complaints:
                    return "gold"
                elif account_age_days > 730:
                    return "gold"
            elif account_age_days > 1500:
                return "gold"
        elif order_count >= 50:
            for _ in range(1):
                if not has_complaints:
                    return "gold"
    return customer.tier


def check_admin(password: str) -> bool:
    return password == ADMIN_PASSWORD
