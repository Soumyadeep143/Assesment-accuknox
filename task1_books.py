"""Task 1: fetch books from a REST API, store in SQLite, display them.

API: Open Library search (public, no key). See README for assumptions.
Usage: python task1_books.py [query] [limit]
"""
import sqlite3
import sys

import requests

API_URL = "https://openlibrary.org/search.json"
DB_PATH = "books.db"


def fetch_books(query: str, limit: int) -> list[dict]:
    resp = requests.get(
        API_URL,
        params={"q": query, "limit": limit, "fields": "title,author_name,first_publish_year"},
        timeout=8,
    )
    resp.raise_for_status()
    books = []
    for doc in resp.json().get("docs", []):
        authors = doc.get("author_name") or ["Unknown"]
        books.append(
            {
                "title": doc.get("title", "Untitled"),
                "author": ", ".join(authors),
                "year": doc.get("first_publish_year"),  # may be missing -> NULL
            }
        )
    return books


def init_db(conn: sqlite3.Connection) -> None:
    conn.execute(
        """CREATE TABLE IF NOT EXISTS books (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               title TEXT NOT NULL,
               author TEXT NOT NULL,
               year INTEGER,
               UNIQUE(title, author)
           )"""
    )


def store_books(conn: sqlite3.Connection, books: list[dict]) -> int:
    # INSERT OR IGNORE keeps reruns idempotent (no duplicate rows).
    before = conn.total_changes
    conn.executemany(
        "INSERT OR IGNORE INTO books (title, author, year) VALUES (:title, :author, :year)",
        books,
    )
    conn.commit()
    return conn.total_changes - before


def display_books(conn: sqlite3.Connection) -> None:
    rows = conn.execute("SELECT title, author, year FROM books ORDER BY year, title").fetchall()
    print(f"{'Title':<50} {'Author':<30} Year")
    print("-" * 90)
    for title, author, year in rows:
        print(f"{title[:49]:<50} {author[:29]:<30} {year if year else 'n/a'}")
    print(f"\n{len(rows)} book(s) in {DB_PATH}")


SAMPLE_DOCS = [
    {"title": "Fluent Python", "author_name": ["Luciano Ramalho"], "first_publish_year": 2015},
    {"title": "Python Crash Course", "author_name": ["Eric Matthes"], "first_publish_year": 2015},
    {"title": "Automate the Boring Stuff with Python", "author_name": ["Al Sweigart"], "first_publish_year": 2015},
    {"title": "Learning Python", "author_name": ["Mark Lutz"], "first_publish_year": 1999},
    {"title": "Think Python", "author_name": ["Allen B. Downey"], "first_publish_year": 2012},
    {"title": "Mystery Book", "author_name": None, "first_publish_year": None},
]


def fetch_from_mock() -> list[dict]:
    """Fallback: serve Open Library-shaped JSON from a local HTTP server and fetch it
    over real HTTP, so the same parsing code path is exercised."""
    import json
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            body = json.dumps({"docs": SAMPLE_DOCS}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    global API_URL
    original, API_URL = API_URL, f"http://127.0.0.1:{server.server_port}/search.json"
    try:
        return fetch_books("", 20)
    finally:
        API_URL = original
        server.shutdown()


def main() -> None:
    query = sys.argv[1] if len(sys.argv) > 1 else "python programming"
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    try:
        books = fetch_books(query, limit)
    except requests.RequestException as exc:
        print(f"Live API unavailable ({type(exc).__name__}); falling back to local mock API.\n")
        books = fetch_from_mock()
    with sqlite3.connect(DB_PATH) as conn:
        init_db(conn)
        added = store_books(conn, books)
        print(f"Fetched {len(books)} books, inserted {added} new.\n")
        display_books(conn)


if __name__ == "__main__":
    main()
