from duplicates import find_exact_duplicate
from storage import add_record
from validation import validate


def process_record(conn, record: dict) -> dict:
    problems = validate(record)
    if problems:
        return {"verdict": "FALSE_POSITIVE", "reasons": problems}

    match_id = find_exact_duplicate(conn, record["email"])
    if match_id:
        return {"verdict": "REDUNDANT", "reasons": ["email already stored"], "matched_id": match_id}

    add_record(conn, record["name"], record["email"], record.get("phone"))
    return {"verdict": "UNIQUE", "reasons": ["verified and new"]}

if __name__ == "__main__":
    from db import get_connection

    conn = get_connection()
    tests = [
        {"name": "Sipho Zulu", "email": "sipho.zulu@acme.co.za", "phone": "0825550104"},
        {"name": "SIPHO ZULU", "email": "Sipho.Zulu@ACME.co.za"},
        {"name": "test", "email": "lerato@@mail", "phone": "12345"},
    ]
    for t in tests:
        print(process_record(conn, t))
    conn.close()