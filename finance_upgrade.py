# finance_upgrade.py - budgets, CSV import, SQL analytics, charts, report
import sqlite3
from collections import Counter
from datetime import datetime

import matplotlib
matplotlib.use('Agg')  # lets us save charts as images without opening a window
import matplotlib.pyplot as plt
import pandas as pd

DB_PATH = 'finance.db'   # the database file (created automatically)
TABLE = 'expenses'
WARN_AT = 0.80           # warn when 80% of a budget is used


def get_conn():
    return sqlite3.connect(DB_PATH)


def ensure_schema():
    # creates the budgets table if it does not exist yet
    with get_conn() as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS budgets (
                            category TEXT PRIMARY KEY,
                            monthly_limit REAL NOT NULL CHECK (monthly_limit > 0))''')


# ---------- 1. CSV import with validation ----------
def import_csv(path):
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    df.columns = [c.strip().lower() for c in df.columns]
    missing = {'date', 'category', 'amount'} - set(df.columns)
    if missing:
        print('Import stopped. Missing columns: ' + ', '.join(sorted(missing)))
        return
    if 'description' not in df.columns:
        df['description'] = ''

    with get_conn() as conn:
        existing = set(conn.execute(
            f'SELECT date, lower(category), amount, description FROM {TABLE}').fetchall())

    good, reasons, seen = [], Counter(), set()
    for _, row in df.iterrows():
        date_s = row['date'].strip()
        cat = row['category'].strip().title()
        desc = row['description'].strip()

        try:
            date_s = datetime.strptime(date_s, '%Y-%m-%d').strftime('%Y-%m-%d')
        except ValueError:
            reasons['invalid date (need YYYY-MM-DD)'] += 1
            continue
        if not cat:
            reasons['empty category'] += 1
            continue
        try:
            amount = round(float(row['amount'].replace(',', '')), 2)
        except ValueError:
            reasons['amount is not a number'] += 1
            continue
        if amount <= 0:
            reasons['amount must be positive'] += 1
            continue

        key = (date_s, cat.lower(), amount, desc)
        if key in existing or key in seen:
            reasons['duplicate'] += 1
            continue
        seen.add(key)
        good.append((date_s, cat, amount, desc))

    if good:
        with get_conn() as conn:
            conn.executemany(
                f'INSERT INTO {TABLE} (date, category, amount, description) VALUES (?, ?, ?, ?)',
                good)

    print(f'Imported: {len(good)} | Skipped: {sum(reasons.values())} | Total rows: {len(df)}')
    for reason, n in reasons.most_common():
        print(f'  - {n} x {reason}')


# ---------- 2. Budgets ----------
def set_budget(category, limit):
    if limit <= 0:
        raise ValueError('Budget must be positive')
    with get_conn() as conn:
        conn.execute(
            'INSERT INTO budgets (category, monthly_limit) VALUES (?, ?) '
            'ON CONFLICT(category) DO UPDATE SET monthly_limit = excluded.monthly_limit',
            (category.strip().title(), limit))


def check_budgets(month=None):
    month = month or datetime.now().strftime('%Y-%m')
    sql = f'''
        SELECT b.category, b.monthly_limit, COALESCE(SUM(e.amount), 0) AS spent
        FROM budgets b
        LEFT JOIN {TABLE} e
               ON lower(e.category) = lower(b.category)
              AND strftime('%Y-%m', e.date) = ?
        GROUP BY b.category, b.monthly_limit
    '''
    with get_conn() as conn:
        rows = conn.execute(sql, (month,)).fetchall()
    if not rows:
        print('No budgets set yet.')
        return
    print(f'Budget status for {month}')
    for cat, limit, spent in rows:
        ratio = spent / limit
        if ratio > 1:
            status = f'OVER by {spent - limit:.2f}'
        elif ratio >= WARN_AT:
            status = f'WARNING ({ratio:.0%} used)'
        else:
            status = f'ok ({ratio:.0%} used)'
        print(f'  {cat:<15} {spent:>9.2f} / {limit:<9.2f} {status}')


# ---------- 3. SQL analytics ----------
def monthly_totals():
    sql = f'''SELECT strftime('%Y-%m', date) AS month, ROUND(SUM(amount), 2) AS total
              FROM {TABLE} GROUP BY month ORDER BY month'''
    with get_conn() as conn:
        return pd.read_sql_query(sql, conn)


def month_over_month():
    # LAG() looks at the previous row, so we can compare a month with the one before it
    sql = f'''
        WITH m AS (
            SELECT strftime('%Y-%m', date) AS month, SUM(amount) AS total
            FROM {TABLE} GROUP BY month
        )
        SELECT month,
               ROUND(total, 2) AS total,
               ROUND(LAG(total) OVER (ORDER BY month), 2) AS prev_total,
               ROUND((total - LAG(total) OVER (ORDER BY month)) * 100.0
                     / LAG(total) OVER (ORDER BY month), 1) AS change_pct
        FROM m ORDER BY month
    '''
    with get_conn() as conn:
        return pd.read_sql_query(sql, conn)


def top_categories(n=5):
    sql = f'''
        SELECT category, ROUND(SUM(amount), 2) AS total, COUNT(*) AS txns,
               ROUND(SUM(amount) * 100.0 / (SELECT SUM(amount) FROM {TABLE}), 1) AS share_pct
        FROM {TABLE} GROUP BY category ORDER BY total DESC LIMIT ?
    '''
    with get_conn() as conn:
        return pd.read_sql_query(sql, conn, params=(n,))


def average_daily_spend():
    # total spend divided by the number of days between first and last expense
    sql = f'SELECT SUM(amount), julianday(MAX(date)) - julianday(MIN(date)) + 1 FROM {TABLE}'
    with get_conn() as conn:
        total, days = conn.execute(sql).fetchone()
    return round(total / days, 2) if total else 0.0


# ---------- 4. Charts and report ----------
def save_charts(prefix='finance'):
    monthly = monthly_totals()
    cats = top_categories(10)
    if monthly.empty:
        print('No data to chart.')
        return
    plt.figure(figsize=(8, 4))
    plt.plot(monthly['month'], monthly['total'], marker='o')
    plt.title('Monthly spending trend')
    plt.xlabel('Month')
    plt.ylabel('Total spent')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f'{prefix}_monthly_trend.png', dpi=150)
    plt.close()

    plt.figure(figsize=(6, 6))
    plt.pie(cats['total'], labels=cats['category'], autopct='%1.1f%%')
    plt.title('Spending by category')
    plt.tight_layout()
    plt.savefig(f'{prefix}_category_breakdown.png', dpi=150)
    plt.close()
    print(f'Saved {prefix}_monthly_trend.png and {prefix}_category_breakdown.png')


def export_report(path='finance_report.txt'):
    lines = [
        'PERSONAL FINANCE SUMMARY',
        f'Generated: {datetime.now():%Y-%m-%d %H:%M}',
        '',
        f'Average daily spend: {average_daily_spend()}',
        '',
        'Month-over-month:',
        month_over_month().to_string(index=False),
        '',
        'Top categories:',
        top_categories(5).to_string(index=False),
    ]
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f'Report written to {path}')


# ---------- Analytics menu ----------
def analytics_menu():
    ensure_schema()
    while True:
        print('')
        print('--- Analytics ---')
        print('1. Import CSV')
        print('2. Set budget')
        print('3. Check budgets')
        print('4. Month-over-month')
        print('5. Top categories')
        print('6. Average daily spend')
        print('7. Save charts')
        print('8. Export report')
        print('0. Back')
        choice = input('Choose: ').strip()
        try:
            if choice == '1':
                import_csv(input('CSV path: ').strip())
            elif choice == '2':
                set_budget(input('Category: '), float(input('Monthly limit: ')))
            elif choice == '3':
                check_budgets(input('Month YYYY-MM (blank = current): ').strip() or None)
            elif choice == '4':
                print(month_over_month().to_string(index=False))
            elif choice == '5':
                print(top_categories().to_string(index=False))
            elif choice == '6':
                print('Average daily spend:', average_daily_spend())
            elif choice == '7':
                save_charts()
            elif choice == '8':
                export_report()
            elif choice == '0':
                break
        except (ValueError, FileNotFoundError, sqlite3.Error) as e:
            print('Error:', e)