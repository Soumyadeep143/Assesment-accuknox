"""Task 3: read users (name, email) from a CSV and insert them into SQLite.

Usage: python task3_csv_import.py [users.csv]
"""
import csv
import re
import sqlite3
import sys

DB_PATH = "users.db"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def init_db(conn: sqlite3.Connection) -> None:
    conn.execute(
        """CREATE TABLE IF NOT EXISTS users (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               name TEXT NOT NULL,
               email TEXT NOT NULL UNIQUE
           )"""
    )


def read_users(path: str) -> tuple[list[tuple[str, str]], list[str]]:
    valid, rejected = [], []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for line_no, row in enumerate(reader, start=2):  # header is line 1
            name = (row.get("name") or "").strip()
            email = (row.get("email") or "").strip().lower()
            if not name or not EMAIL_RE.match(email):
                rejected.append(f"line {line_no}: {row}")
                continue
            valid.append((name, email))
    return valid, rejected


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else "users.csv"
    try:
        users, rejected = read_users(path)
    except FileNotFoundError:
        sys.exit(f"CSV file not found: {path}")

    with sqlite3.connect(DB_PATH) as conn:
        init_db(conn)
        before = conn.total_changes
        # Parameterised query -> no SQL injection; OR IGNORE skips duplicate emails.
        conn.executemany("INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)", users)
        inserted = conn.total_changes - before
        conn.commit()
        total = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]

    print(f"Read {len(users)} valid row(s); inserted {inserted}, "
          f"skipped {len(users) - inserted} duplicate(s); {len(rejected)} rejected.")
    for r in rejected:
        print("  rejected ->", r)
    print(f"Total users in {DB_PATH}: {total}")


if __name__ == "__main__":
    main()
