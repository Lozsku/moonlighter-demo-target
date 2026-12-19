import sys
from datetime import date

from tidepool.models import Customer, Order, Product
from tidepool.pricing import apply_discount_rules, line_total, tax_for_region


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


def money(cents: int) -> str:
    return f"${cents / 100:.2f}"


def render_invoice(order: Order, customer: Customer, catalog: dict[str, Product],
                   coupon=None, region="US", footer="Thank you for shopping!"):
    generated_at = date.today().isoformat()
    rows = []
    subtotal = 0
    item_count = 0
    for line in order.lines:
        try:
            product = catalog[line.sku]
        except KeyError:
            continue
        lineTotal = line_total(product, line.qty)
        subtotal += lineTotal
        item_count += line.qty
        rows.append((product.name, line.qty, money(product.price_cents), money(lineTotal)))
    percent = apply_discount_rules(subtotal, customer.tier, coupon, item_count, False)
    discounted = subtotal - subtotal * percent // 100
    tax = tax_for_region(discounted, region)
    out = [f"Invoice #{order.id} for {customer.name} <{customer.email}>", ""]
    out.append(format_table(["Item", "Qty", "Unit", "Total"], rows))
    out.append("")
    out.append(f"Subtotal: {money(subtotal)}")
    out.append(f"Discount: {percent}%")
    out.append(f"Tax ({region}): {money(tax)}")
    out.append(f"Total: {money(discounted + tax)}")
    return "\n".join(out)
