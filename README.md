# Expense Tracker CLI

A command-line app to log and summarise your spending, stored in a local SQLite database.

## What it demonstrates
- Python `argparse` with sub-commands (`add`, `list`, `summary`, `delete`)
- SQLite via the standard `sqlite3` module (parameterised queries, `CHECK` constraints)
- Input validation and clean separation of logic (functions) from the CLI layer
- Unit tests with `unittest` using an in-memory database

## Requirements
Python 3.8+. No external packages.

## Usage
```bash
python tracker.py add 45.50 food --note "Lunch with team"
python tracker.py add 12 transport --date 2026-01-15
python tracker.py list --month 2026-01
python tracker.py summary
python tracker.py delete 2
```

## Run the tests
```bash
python -m unittest discover tests
```

## How it works
Each expense is a row (`id, day, category, amount, note`). `connect()` creates the table if it doesn't exist. Categories are normalised to lowercase so "Food" and "food" group together. `summary` uses `GROUP BY category` to total spending.

## Ideas to extend
CSV export, monthly budgets with warnings, a charts command using matplotlib.
