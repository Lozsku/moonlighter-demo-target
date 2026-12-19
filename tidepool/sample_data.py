from tidepool.models import Customer, Order, OrderLine, Product


def build_catalog() -> dict[str, Product]:
    products = [
        Product("TP-MUG", "Tide Mug", 1200, 40),
        Product("TP-TEE", "Tide T-Shirt", 2500, 3),
        Product("TP-CAP", "Tide Cap", 1800, 12),
        Product("TP-POSTER", "Tide Poster", 900, 2),
    ]
    return {p.sku: p for p in products}


def build_customers() -> list[Customer]:
    return [
        Customer(1, "Ada", "ada@example.com", "gold"),
        Customer(2, "Bo", "bo@example.com", "silver"),
        Customer(3, "Cy", "cy@example.com", "bronze"),
    ]


def build_orders() -> list[Order]:
    return [
        Order(100, 1, [OrderLine("TP-MUG", 4), OrderLine("TP-TEE", 2)], "paid"),
        Order(101, 2, [OrderLine("TP-CAP", 1)], "paid"),
        Order(102, 3, [OrderLine("TP-MUG", 1), OrderLine("TP-POSTER", 2)], "shipped"),
        Order(103, 1, [OrderLine("TP-CAP", 6)], "new"),
    ]
