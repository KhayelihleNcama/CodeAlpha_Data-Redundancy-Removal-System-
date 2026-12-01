import csv
from collections import Counter
from pathlib import Path

try:
    from .pipeline import process_and_log
except ImportError:  # pragma: no cover - supports script execution from app/
    from pipeline import process_and_log


def load_csv(conn, path) -> dict:
    counts = Counter()
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row is None:
                continue
            if not any((value is not None and str(value).strip()) for value in row.values()):
                continue
            result = process_and_log(conn, row)
            verdict = result.get("verdict")
            if verdict:
                counts[verdict] += 1
    return dict(counts)


if __name__ == "__main__":
    try:
        from .db import get_connection
    except ImportError:  # pragma: no cover - supports script execution from app/
        from db import get_connection

    sample = Path(__file__).resolve().parent.parent / "data" / "sample.csv"
    if not sample.exists():
        print(f"No sample CSV found at {sample}. Provide a file path to load_csv().")
        raise SystemExit(0)

    conn = get_connection()
    try:
        print(load_csv(conn, sample))
    finally:
        conn.close()