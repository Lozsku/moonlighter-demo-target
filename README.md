# tidepool

A tiny order and invoicing library for a small online shop.

**This is a deliberately imperfect demo target for Moonlighter**, an overnight agent that fixes SonarQube issues. The code works and its tests pass, but it contains planted code-quality issues on purpose.

Categories of planted issues: unused imports, unused locals, unused parameters, high cognitive complexity, too many parameters, duplicated string literals, commented-out code, mergeable nested ifs, bare `except`, mutable default arguments, naming conventions, a copy-pasted block, TODO comments, `== None` comparisons, redundant `return None`, missing tests (invoices, reports, customers, cli), and two security hotspots that need human review.

**Do not fix these by hand.** See `PLANTED_ISSUES.md` for the full list.

## Dev

    python3.12 -m venv .venv && .venv/bin/pip install -e '.[dev]'
    .venv/bin/pytest --cov=tidepool
    .venv/bin/python -m tidepool.cli invoice
