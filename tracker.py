"""Expense Tracker CLI - track spending in a local SQLite database."""
import argparse
import sqlite3
import sys
from datetime import date

DB_DEFAULT = "expenses.db"


def connect(db=DB_DEFAULT):
    conn = sqlite3.connect(db)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            day TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL CHECK (amount > 0),
            note TEXT DEFAULT ''
        )"""
    )
    return conn


def add_expense(conn, amount, category, note="", day=None):
    if amount <= 0:
        raise ValueError("Amount must be positive")
    day = day or date.today().isoformat()
    date.fromisoformat(day)  # validates format
    cur = conn.execute(
        "INSERT INTO expenses (day, category, amount, note) VALUES (?,?,?,?)",
        (day, category.lower().strip(), amount, note),
    )
    conn.commit()
    return cur.lastrowid


def list_expenses(conn, category=None, month=None):
    q, args = "SELECT id, day, category, amount, note FROM expenses WHERE 1=1", []
    if category:
        q += " AND category = ?"
        args.append(category.lower())
    if month:  # YYYY-MM
        q += " AND day LIKE ?"
        args.append(month + "-%")
    return conn.execute(q + " ORDER BY day, id", args).fetchall()


def summary(conn, month=None):
    q, args = "SELECT category, SUM(amount) FROM expenses", []
    if month:
        q += " WHERE day LIKE ?"
        args.append(month + "-%")
    q += " GROUP BY category ORDER BY SUM(amount) DESC"
    return conn.execute(q, args).fetchall()


def delete_expense(conn, expense_id):
    cur = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    return cur.rowcount > 0


def main(argv=None):
    p = argparse.ArgumentParser(description="Simple expense tracker")
    p.add_argument("--db", default=DB_DEFAULT)
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("add")
    a.add_argument("amount", type=float)
    a.add_argument("category")
    a.add_argument("--note", default="")
    a.add_argument("--date")

    l = sub.add_parser("list")
    l.add_argument("--category")
    l.add_argument("--month", help="YYYY-MM")

    s = sub.add_parser("summary")
    s.add_argument("--month", help="YYYY-MM")

    d = sub.add_parser("delete")
    d.add_argument("id", type=int)

    args = p.parse_args(argv)
    conn = connect(args.db)
    try:
        if args.cmd == "add":
            eid = add_expense(conn, args.amount, args.category, args.note, args.date)
            print(f"Added expense #{eid}")
        elif args.cmd == "list":
            rows = list_expenses(conn, args.category, args.month)
            for r in rows:
                print(f"#{r[0]:<3} {r[1]}  {r[2]:<12} {r[3]:>9.2f}  {r[4]}")
            print(f"Total: {sum(r[3] for r in rows):.2f}")
        elif args.cmd == "summary":
            for cat, total in summary(conn, args.month):
                print(f"{cat:<15} {total:>10.2f}")
        elif args.cmd == "delete":
            print("Deleted" if delete_expense(conn, args.id) else "Not found")
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
