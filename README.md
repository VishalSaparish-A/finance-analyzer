# Personal Finance Analyzer

A command-line expense tracker built with Python and SQLite. It imports expenses
from CSV files with validation, tracks monthly budgets, runs SQL analytics, and
saves charts and a summary report.

## Features
- Add, view and delete expenses (SQLite database)
- Bulk CSV import that rejects invalid rows and detects duplicates, then reports
  how many rows were skipped and why
- Monthly budget limits per category, with a warning at 80% and an alert when over
- SQL analytics: month-over-month change (window function LAG), top spending
  categories, average daily spend
- Charts saved as images (monthly trend and category breakdown)
- Text summary report export

## Tech used
Python, SQLite, pandas, matplotlib

## Project files
- `main.py`: main menu with add, view and delete expense
- `finance_upgrade.py`: CSV import, budgets, analytics, charts, report
- `sample_expenses.csv`: sample data (the last 5 rows are deliberately invalid
  to test validation)

## How to run
1. Install Python 3.9 or newer.
2. Install the libraries:
   `python -m pip install pandas matplotlib`
3. Run the program:
   `python main.py`
4. Choose `4` (Analytics), then `1` and enter `sample_expenses.csv`.

## Sample results
Import result: 20 rows imported, 5 skipped (invalid date, empty category,
bad amount, negative amount, duplicate).

| Month | Total | Change |
|---|---|---|
| 2026-10 | 9250 | - |
| 2026-11 | 10200 | +10.3% |
| 2026-12 | 9890 | -3.0% |

Average daily spend: 444.55


## Screenshots

### 1. Monthly Expense Trend
![Monthly Expense Trend](finance_monthly_trend.png)

### 2. Category-wise Expense Breakdown
![Category-wise Expenses](finance_category_breakdown.png)


## What I learned
- Writing SQL beyond basic CRUD: GROUP BY, date functions and window functions
- Validating data before saving it
- Using parameterised queries (?) to avoid SQL injection

## Limitations and future work
- Command-line only, with no web or mobile interface
- Single user, with no login
- Future work: a Streamlit dashboard and automatic expense categories
