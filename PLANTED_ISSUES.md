# Planted issues

Rule keys marked (?) are uncertain.

| # | File | Function | Issue | Expected rule |
|---|------|----------|-------|---------------|
| 1 | pricing.py | module | unused import `math` | S1128 |
| 2 | invoices.py | module | unused import `sys` | S1128 |
| 3 | reports.py | module | unused import `json` | S1128 |
| 4 | customers.py | module | unused import `datetime` | S1128 |
| 5 | cli.py | module | unused import `os` | S1128 |
| 6 | inventory.py | module | unused import `logging` | S1128 |
| 7 | inventory.py | reserve | unused local `original` | S1481 |
| 8 | reports.py | summarize_orders | unused local `unused_total` | S1481 |
| 9 | cli.py | _cmd_invoice | unused local `verbose_flag` | S1481 |
| 10 | invoices.py | render_invoice | unused local `generated_at` | S1481 |
| 11 | invoices.py | render_invoice | unused parameter `footer` | S1172 |
| 12 | customers.py | loyalty_points | unused parameter `year` | S1172 |
| 13 | cli.py | _cmd_invoice/_cmd_report/_cmd_restock | unused parameter `parser` (also `args` in _cmd_report) | S1172 |
| 14 | pricing.py | apply_discount_rules | cognitive complexity > 15 | S3776 |
| 15 | reports.py | summarize_orders | cognitive complexity > 15 | S3776 |
| 16 | customers.py | evaluate_tier_upgrade | cognitive complexity > 15 | S3776 |
| 17 | pricing.py | build_quote | 8 parameters | S107 |
| 18 | pricing.py | module | `"gold"` repeated 3+ times | S1192 |
| 19 | pricing.py | module | `"quantity must be positive"` repeated 3 times | S1192 |
| 20 | inventory.py | module | `"Unknown SKU in catalog"` repeated 3 times | S1192 |
| 21 | reports.py | module | `"(unknown product)"` repeated 3+ times | S1192 |
| 22 | customers.py | module | `"gold"`/`"silver"`/`"bronze"` repeated 3+ times (extra) | S1192 |
| 23 | pricing.py | tax_for_region | commented-out code | S125 |
| 24 | inventory.py | release | commented-out code | S125 |
| 25 | inventory.py | low_stock | nested ifs mergeable | S1066 |
| 26 | customers.py | can_receive_offers | nested ifs mergeable | S1066 |
| 27 | invoices.py | render_invoice | bare `except:` | S5754 |
| 28 | cli.py | _cmd_restock | bare `except:` | S5754 |
| 29 | reports.py | top_products | mutable default `exclude=[]` | S5717 |
| 30 | invoices.py | render_invoice | camelCase local `lineTotal` | S117 |
| 31 | reports.py | getTopSkus | camelCase function name | S1542 |
| 32 | reports.py / invoices.py | format_table | ~20-line copy-pasted block | S4144 (?) / CPD duplication |
| 33 | customers.py | evaluate_tier_upgrade | TODO comment | S1135 |
| 34 | cli.py | _cmd_restock | TODO comment | S1135 |
| 35 | customers.py | loyalty_points | `== None` | S5727 (?) / S1940 (?) |
| 36 | reports.py | top_products | redundant unreachable `return None` | S1763 (?) |
| 37 | customers.py | ADMIN_PASSWORD | SECURITY HOTSPOT: hardcoded password. DO NOT FIX | S2068 |
| 38 | pricing.py | generate_coupon_code | SECURITY HOTSPOT: `random` for coupon code. DO NOT FIX | S2245 |
| 39 | invoices, reports, customers, cli | all | no tests (coverage gap) | coverage |

Note: tests incidentally import `tidepool.invoices.money`, `tidepool.reports.format_table` and `sample_data` to keep coverage in the 40-55% range.
