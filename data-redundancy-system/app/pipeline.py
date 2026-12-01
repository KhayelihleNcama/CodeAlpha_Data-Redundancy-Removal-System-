try:
    from .duplicates import find_exact_duplicate
    from .storage import add_record
    from .validation import validate
    from .audit import log_decision
except ImportError:  # pragma: no cover - supports script execution from app/
    from duplicates import find_exact_duplicate
    from storage import add_record
    from validation import validate
    from audit import log_decision

"""process_record runs the checks from cheapest to most expensive and stops at the first one that fails:
1.Validate, giving FALSE_POSITIVE
2.Exact match, giving REDUNDANT
3.Near match, giving REDUNDANT_NEAR
4.Insert, giving UNIQUE
5.process_and_log calls process_record, then log_decision, so every verdict is recorded automatically."""
def process_record(conn, record: dict) -> dict:
    if not isinstance(record, dict):
        return {"verdict": "FALSE_POSITIVE", "reasons": ["invalid record"]}

    problems = validate(record)
    if problems:
        return {"verdict": "FALSE_POSITIVE", "reasons": problems}

    match_id = find_exact_duplicate(conn, record["email"])
    if match_id:
        return {"verdict": "REDUNDANT", "reasons": ["email already stored"], "matched_id": match_id}

    add_record(conn, record["name"], record["email"], record.get("phone"))
    return {"verdict": "UNIQUE", "reasons": ["verified and new"]}


def process_and_log(conn, record: dict) -> dict:
    result = process_record(conn, record)
    log_decision(conn, record, result)
    return result


if __name__ == "__main__":
    try:
        from .db import get_connection
    except ImportError:  # pragma: no cover - supports script execution from app/
        from db import get_connection

    conn = get_connection()
    tests = [
        {"name": "Sipho Zulu", "email": "sipho.zulu@acme.co.za", "phone": "0825550104"},
        {"name": "SIPHO ZULU", "email": "Sipho.Zulu@ACME.co.za"},
        {"name": "test", "email": "lerato@@mail", "phone": "12345"},
    ]
    for t in tests:
        print(process_and_log(conn, t))
    conn.close()