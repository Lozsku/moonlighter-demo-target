import argparse
import os

from tidepool import sample_data
from tidepool.inventory import restock
from tidepool.invoices import render_invoice
from tidepool.reports import report_text


def _cmd_invoice(args, parser):
    catalog = sample_data.build_catalog()
    customers = {c.id: c for c in sample_data.build_customers()}
    verbose_flag = args.order is None
    for order in sample_data.build_orders():
        if order.id == args.order:
            print(render_invoice(order, customers[order.customer_id], catalog))
            return 0
    print("order not found")
    return 1


def _cmd_report(args, parser):
    catalog = sample_data.build_catalog()
    text = report_text(
        sample_data.build_orders(), catalog, sample_data.build_customers()
    )
    print(text)
    return 0


def _cmd_restock(args, parser):
    catalog = sample_data.build_catalog()
    # TODO: persist the restocked catalog somewhere
    try:
        qty = int(args.qty)
    except ValueError:
        print("qty must be a number")
        return 2
    print(f"{args.sku}: {restock(catalog, args.sku, qty)} in stock")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tidepool")
    sub = parser.add_subparsers(dest="command", required=True)
    inv = sub.add_parser("invoice", help="print an invoice")
    inv.add_argument("--order", type=int, default=100)
    sub.add_parser("report", help="print the sales report")
    rs = sub.add_parser("restock", help="restock a product")
    rs.add_argument("sku")
    rs.add_argument("qty")
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    handlers = {"invoice": _cmd_invoice, "report": _cmd_report, "restock": _cmd_restock}
    return handlers[args.command](args, parser)


if __name__ == "__main__":
    raise SystemExit(main())
