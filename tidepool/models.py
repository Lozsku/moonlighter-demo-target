from dataclasses import dataclass, field


# Prices are stored in cents in a single currency.
@dataclass
class Product:
    sku: str
    name: str
    price_cents: int
    stock: int


@dataclass
class Customer:
    id: int
    name: str
    email: str
    tier: str = "bronze"


@dataclass
class OrderLine:
    sku: str
    qty: int


@dataclass
class Order:
    id: int
    customer_id: int
    lines: list[OrderLine] = field(default_factory=list)
    status: str = "new"
