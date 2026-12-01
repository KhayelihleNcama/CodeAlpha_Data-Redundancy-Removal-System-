try:
    from .fingerprint import make_fingerprint
except ImportError:  # pragma: no cover - supports script execution from app/
    from fingerprint import make_fingerprint
#storage.py: saves a record

#add_record inserts a row, but with ON CONFLICT DO NOTHING.
#  If the fingerprint already exists, the database refuses the insert quietly.
#  This is your last line of defence: even if two requests arrive at the same moment,
#  the database allows only one.

def add_record(conn, name, email, phone=None, table_name: str = "Customers"):
    if not isinstance(email, str) or not email.strip():
        return False

    table_name = table_name.strip()
    if not table_name or any(not (ch.isalnum() or ch == "_") for ch in table_name):
        raise ValueError("Invalid table name")

    fingerprint = make_fingerprint(email)
    with conn.cursor() as cur:
        cur.execute(
            f"""INSERT INTO {table_name} (fingerprint, name, email, phone)
               VALUES (%s, %s, %s, %s)
               ON CONFLICT (fingerprint) DO NOTHING""",
            (fingerprint, name, email, phone),
        )
        inserted = cur.rowcount == 1

    conn.commit()
    return inserted


if __name__ == "__main__":
    try:
        from .db import get_connection
        from .duplicates import find_exact_duplicate
    except ImportError:  # pragma: no cover - supports script execution from app/
        from db import get_connection
        from duplicates import find_exact_duplicate

    conn = get_connection()
    try:
        print(add_record(conn, "Thandi Mokoena", "Thandi.Mokoena@gmail.com"))
        print(add_record(conn, "T. Mokoena", "thandimokoena+promo@gmail.com"))
        print(find_exact_duplicate(conn, "thandi.mokoena@gmail.com"))
    finally:
        conn.close()