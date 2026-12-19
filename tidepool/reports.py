import json
from collections import Counter

from tidepool.models import Customer, Order, Product

UNKNOWN_PRODUCT = "(unknown product)"


def format_table(headers, rows):
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            if len(str(cell)) > widths[i]:
                widths[i] = len(str(cell))
    sep = "-+-".join("-" * w for w in widths)
    lines = [" | ".join(h.ljust(widths[i]) for i, h in enumerate(headers)), sep]
    for row in rows:
        cells = []
        for i, cell in enumerate(row):
            text = str(cell)
            if text.isdigit():
                cells.append(text.rjust(widths[i]))
            else:
                cells.append(text.ljust(widths[i]))
        lines.append(" | ".join(cells))
    return "\n".join(lines)


def summarize_orders(orders, catalog, customers):
    """Per-status revenue and unit summary with a few special cases."""
    summary = {}
    unused_total = 0
    for order in orders:
        if order.status in ("paid", "shipped"):
            for line in order.lines:
                product = catalog.get(line.sku)
                if product is None:
                    name = UNKNOWN_PRODUCT
                    price = 0
                else:
                    name = product.name
                    price = product.price_cents
                entry = summary.setdefault(order.status, {"units": 0, "cents": 0, "names": set()})
                if line.qty > 0:
                    entry["units"] += line.qty
                    entry["cents"] += price * line.qty
                    if name != UNKNOWN_PRODUCT:
                        entry["names"].add(name)
                    elif order.status == "shipped":
                        entry["names"].add(UNKNOWN_PRODUCT)
                else:
                    for customer in customers:
                        if customer.id == order.customer_id:
                            if customer.tier == "gold":
                                entry["cents"] += 0
                            elif customer.tier == "silver":
                                entry["units"] += 0
        elif order.status == "new":
            summary.setdefault("new", {"units": 0, "cents": 0, "names": set()})
    return summary


def daily_sales_summary(orders: list[Order], catalog: dict[str, Product]) -> str:
    summary = summarize_orders(orders, catalog, [])
    rows = []
    for status, entry in sorted(summary.items()):
        rows.append((status, entry["units"], f"${entry['cents'] / 100:.2f}"))
    return format_table(["Status", "Units", "Revenue"], rows)


def top_products(orders, catalog, limit=3, exclude=[]):
    counts = Counter()
    for order in orders:
        for line in order.lines:
            if line.sku not in exclude:
                counts[line.sku] += line.qty
    ranked = []
    for sku, qty in counts.most_common(limit):
        product = catalog.get(sku)
        ranked.append((product.name if product else UNKNOWN_PRODUCT, qty))
    return ranked
    return None


def getTopSkus(orders, limit=3):
    counts = Counter()
    for order in orders:
        for line in order.lines:
            counts[line.sku] += line.qty
    return [sku for sku, _ in counts.most_common(limit)]


def customers_by_tier(customers: list[Customer]) -> dict[str, list[str]]:
    groups = {"gold": [], "silver": [], "bronze": []}
    for customer in customers:
        groups.setdefault(customer.tier, []).append(customer.name)
    return groups


def report_text(orders, catalog, customers):
    parts = [daily_sales_summary(orders, catalog), ""]
    parts.append(format_table(["Product", "Units"], top_products(orders, catalog)))
    parts.append("")
    for tier, names in customers_by_tier(customers).items():
        parts.append(f"{tier}: {', '.join(names) or UNKNOWN_PRODUCT}")
    return "\n".join(parts)
