"""Pure-Python tool logic. Kept separate from server.py so it is easy to unit test."""
from __future__ import annotations

import csv
import sqlite3
from collections import Counter
from pathlib import Path

NOTE_SUFFIXES = {".md", ".txt"}


def search_notes(query: str, folder: str, max_results: int = 10) -> list[dict]:
    """Case-insensitive search: a line matches if it contains every word in `query`."""
    root = Path(folder).expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Not a directory: {folder}")
    terms = [t.lower() for t in query.split() if t]
    if not terms:
        raise ValueError("Query is empty")

    hits: list[dict] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in NOTE_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for lineno, line in enumerate(text.splitlines(), start=1):
            low = line.lower()
            if all(t in low for t in terms):
                hits.append(
                    {
                        "file": str(path.relative_to(root)),
                        "line": lineno,
                        "text": line.strip()[:300],
                    }
                )
                if len(hits) >= max_results:
                    return hits
    return hits


def _to_float(value: str) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def summarize_csv(path: str, max_categories: int = 5) -> dict:
    """Row/column counts plus per-column stats (numeric or categorical)."""
    p = Path(path).expanduser()
    if not p.is_file():
        raise ValueError(f"File not found: {path}")

    with p.open(newline="", encoding="utf-8", errors="ignore") as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames or []
        values: dict[str, list[str]] = {c: [] for c in columns}
        n_rows = 0
        for row in reader:
            n_rows += 1
            for c in columns:
                values[c].append((row.get(c) or "").strip())

    summary: dict = {"file": p.name, "rows": n_rows, "columns": {}}
    for c, vals in values.items():
        present = [v for v in vals if v != ""]
        nums = [_to_float(v) for v in present]
        info: dict = {"missing": len(vals) - len(present)}
        if present and all(n is not None for n in nums):
            nums_f = [n for n in nums if n is not None]
            info.update(
                type="numeric",
                min=min(nums_f),
                max=max(nums_f),
                mean=round(sum(nums_f) / len(nums_f), 4),
            )
        else:
            info.update(
                type="categorical",
                unique=len(set(present)),
                top=Counter(present).most_common(max_categories),
            )
        summary["columns"][c] = info
    return summary


def query_sqlite(db_path: str, sql: str, max_rows: int = 100) -> dict:
    """Run a single read-only SELECT. The connection itself is opened read-only too."""
    stripped = sql.strip().rstrip(";").strip()
    if ";" in stripped:
        raise ValueError("Only a single statement is allowed")
    if stripped.split(None, 1)[0].lower() not in {"select", "with"}:
        raise ValueError("Only SELECT queries are allowed")

    p = Path(db_path).expanduser().resolve()
    if not p.is_file():
        raise ValueError(f"Database not found: {db_path}")

    conn = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    try:
        conn.execute("PRAGMA query_only = ON")
        cur = conn.execute(stripped)
        cols = [d[0] for d in cur.description or []]
        rows = cur.fetchmany(max_rows + 1)
    finally:
        conn.close()

    truncated = len(rows) > max_rows
    return {"columns": cols, "rows": [list(r) for r in rows[:max_rows]], "truncated": truncated}
