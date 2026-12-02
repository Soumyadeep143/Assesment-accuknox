"""Task 2: fetch student test scores from an API, compute the average, plot a bar chart.

No public "student scores" API exists, so by default this starts a tiny local
mock REST API (see README, assumption A2) and fetches from it over real HTTP.
Point it at any real API returning [{"name":..., "score":...}] with:
    python task2_scores.py --url https://example.com/scores
"""
import argparse
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import matplotlib

matplotlib.use("Agg")  # render to file; works without a display
import matplotlib.pyplot as plt
import requests

SAMPLE_STUDENTS = [
    {"name": "Aarav", "score": 78},
    {"name": "Bina", "score": 92},
    {"name": "Chirag", "score": 65},
    {"name": "Divya", "score": 88},
    {"name": "Esha", "score": 54},
    {"name": "Farhan", "score": 71},
    {"name": "Gauri", "score": 96},
    {"name": "Harsh", "score": 83},
]


class MockHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/students":
            body = json.dumps(SAMPLE_STUDENTS).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)

    def log_message(self, *args):  # keep console clean
        pass


def start_mock_server() -> tuple[HTTPServer, str]:
    server = HTTPServer(("127.0.0.1", 0), MockHandler)  # port 0 = any free port
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_port}/students"


def fetch_scores(url: str) -> list[dict]:
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    # Skip malformed records instead of crashing.
    return [s for s in data if isinstance(s.get("score"), (int, float)) and s.get("name")]


def average(students: list[dict]) -> float:
    if not students:
        raise ValueError("no valid student records")
    return sum(s["score"] for s in students) / len(students)


def plot(students: list[dict], avg: float, out: str) -> None:
    names = [s["name"] for s in students]
    scores = [s["score"] for s in students]
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(names, scores, color="#4C78A8")
    ax.axhline(avg, color="#E45756", linestyle="--", label=f"Average = {avg:.2f}")
    ax.bar_label(bars, padding=2)
    ax.set_ylim(0, 105)
    ax.set_xlabel("Student")
    ax.set_ylabel("Test score")
    ax.set_title("Student test scores")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    print(f"Chart saved to {out}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", help="scores API URL (default: local mock API)")
    parser.add_argument("--out", default="scores_chart.png")
    args = parser.parse_args()

    server = None
    url = args.url
    if not url:
        server, url = start_mock_server()
    try:
        students = fetch_scores(url)
    except requests.RequestException as exc:
        raise SystemExit(f"API request failed: {exc}")
    finally:
        if server:
            server.shutdown()

    avg = average(students)
    print(f"Fetched {len(students)} students from {url}")
    for s in students:
        print(f"  {s['name']:<10} {s['score']}")
    print(f"Average score: {avg:.2f}")
    plot(students, avg, args.out)


if __name__ == "__main__":
    main()
