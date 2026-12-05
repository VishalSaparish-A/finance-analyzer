# main.py - basic expense tracker (CRUD) that links to the analytics menu
import sqlite3
from datetime import datetime

from finance_upgrade import analytics_menu, ensure_schema, DB_PATH


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS expenses (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            date TEXT NOT NULL,
                            category TEXT NOT NULL,
                            amount REAL NOT NULL,
                            description TEXT)''')
    ensure_schema()


def add_expense():
    date_s = input('Date YYYY-MM-DD (blank = today): ').strip()
    if not date_s:
        date_s = datetime.now().strftime('%Y-%m-%d')
    try:
        datetime.strptime(date_s, '%Y-%m-%d')
        category = input('Category: ').strip().title()
        amount = float(input('Amount: '))
    except ValueError:
        print('Invalid input. Nothing saved.')
        return
    if not category or amount <= 0:
        print('Category is required and amount must be positive. Nothing saved.')
        return
    description = input('Description (optional): ').strip()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            'INSERT INTO expenses (date, category, amount, description) VALUES (?, ?, ?, ?)',
            (date_s, category, amount, description))
    print('Saved.')


def view_expenses():
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            'SELECT id, date, category, amount, description FROM expenses '
            'ORDER BY date DESC, id DESC LIMIT 20').fetchall()
    if not rows:
        print('No expenses yet.')
        return
    print('ID  Date        Category       Amount   Description')
    for r in rows:
        print(f'{r[0]:<3} {r[1]:<11} {r[2]:<14} {r[3]:<8.2f} {r[4]}')


def delete_expense():
    try:
        exp_id = int(input('ID to delete: '))
    except ValueError:
        print('Please enter a number.')
        return
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute('DELETE FROM expenses WHERE id = ?', (exp_id,))
    print('Deleted.' if cur.rowcount else 'No expense with that ID.')


def main():
    init_db()
    while True:
        print('')
        print('=== Personal Finance Analyzer ===')
        print('1. Add expense')
        print('2. View last 20 expenses')
        print('3. Delete expense')
        print('4. Analytics (import, budgets, charts)')
        print('0. Exit')
        choice = input('Choose: ').strip()
        if choice == '1':
            add_expense()
        elif choice == '2':
            view_expenses()
        elif choice == '3':
            delete_expense()
        elif choice == '4':
            analytics_menu()
        elif choice == '0':
            print('Goodbye!')
            break
        else:
            print('Invalid choice.')


if __name__ == '__main__':
    main()