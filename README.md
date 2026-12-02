# AccuKnox AI Security Engineer Trainee – Assignment 1

Three small Python scripts (Python 3.11, `pip install -r requirements.txt`).

| Task | Script | Run |
|------|--------|-----|
| 1. API -> SQLite -> display (books) | `task1_books.py` | `python task1_books.py ["query"] [limit]` |
| 2. Scores API -> average -> bar chart | `task2_scores.py` | `python task2_scores.py [--url URL]` |
| 3. CSV -> SQLite (users) | `task3_csv_import.py` | `python task3_csv_import.py [users.csv]` |
| 4. Most complex Python code | [Assesment-uk](https://github.com/Soumyadeep143/Assesment-uk) | RAG service (chunking, embeddings, retriever, grounding, FastAPI, evaluation) plus a LangGraph agent, with tests and evals |
| 5. Most complex database code | [ProdIntel-Analyst `backend/app/database.py`](https://github.com/Soumyadeep143/ProdIntel-Analyst/blob/HEAD/backend/app/database.py) | SQLite tables (documents, memory) with an inline schema migration, plus a ChromaDB vector store for semantic retrieval |

## Assumptions (documented as the brief allows)

- **A1 – Books API:** Open Library search API (`openlibrary.org/search.json`, no key). Missing author -> "Unknown", missing year -> NULL. Rows are unique on (title, author), so reruns don't duplicate.
- **A1b – Fallback:** if the live API is unreachable (it timed out on the author's network), the script says so and fetches the same JSON shape from a local mock HTTP server so the pipeline still runs. This is printed, never silent.
- **A2 – Scores API:** no standard public "student scores" API exists, so by default the script starts a small local mock REST API (`/students` returning `[{"name","score"}]`) and fetches it over real HTTP. Use `--url` for any real API with the same shape. Malformed records are skipped. The chart is saved as `scores_chart.png` with the average drawn as a dashed line.
- **A3 – CSV:** header row `name,email`. Emails are lower-cased and validated with a simple regex; rows with a blank name or invalid email are reported and skipped. `email` is UNIQUE, so duplicates (case-insensitive) and reruns are ignored. Inserts use parameterised queries.
- SQLite files (`books.db`, `users.db`) are created in the working directory.

## Written answers
Assignments 2 and 3: see [ANSWERS.md](ANSWERS.md).
