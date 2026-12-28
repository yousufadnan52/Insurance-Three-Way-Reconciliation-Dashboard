# Policy Match | Insurance reconciliation

[Open the dashboard](https://yousufadnan52.github.io/Insurance-Three-Way-Reconciliation-Dashboard/)

Policy Match compares policy terms, premiums and claims. It flags unpaid balances, duplicate entries and claim events outside the coverage period.

Across **25,000 simulated policy terms**, 2,915 need review. Another 200 billing and claim records have no matching policy.

## Tech stack

| Tool | How it works |
| --- | --- |
| [Python](build.py) | Runs the checks, verifies totals against the source files and builds the dashboard. |
| [SQL and DuckDB](match.sql) | Finds duplicate IDs and totals payments and claims separately before joining them to policies. This prevents double counting. |
| [JavaScript and SVG](template.html) | Filters charts by business line and links each result to its source records. |
| [Playwright](test.py) | Tests filters, record details and CSV exports at desktop and phone widths. |

## Business use across ERPs

Teams can use the [field mapping sheet](mapping.csv) to align exports from different systems by insurer, policy number, term and currency.

- Finance can compare billed premiums with receipts before month-end close.
- Claims teams can check whether coverage was active on the event date.
- Audit teams can trace exceptions to individual invoices and payments.

## Try one policy

1. Open **Record review** and search for **P00023**.
2. Compare the $3,540 invoice with two payments of $1,695 each.
3. The payments total $3,390, leaving **$150 past due**.

## Run locally

Open `index.html` in a browser. To rebuild from the sample CSV files, run `python -m pip install -r requirements.txt` followed by `python build.py`.
