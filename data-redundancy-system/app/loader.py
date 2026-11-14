import csv
from collections import Counter

from pipeline import process_and_log


def load_csv(conn, path) -> dict:
    counts = Counter()
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            result = process_and_log(conn, row)
            counts[result["verdict"]] += 1
    return dict(counts)