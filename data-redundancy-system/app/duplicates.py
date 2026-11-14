try:
    from .fingerprint import make_fingerprint
except ImportError:  # pragma: no cover - supports script execution from app/
    from fingerprint import make_fingerprint


def find_exact_duplicate(conn, email: str, table_name: str = "Customers"):
    if not isinstance(email, str) or not email.strip():
        return None

    table_name = table_name.strip()
    if not table_name or any(not (ch.isalnum() or ch == "_") for ch in table_name):
        raise ValueError("Invalid table name")

    fingerprint = make_fingerprint(email)
    with conn.cursor() as cur:
        cur.execute(
            f"SELECT id FROM {table_name} WHERE fingerprint = %s",
            (fingerprint,),
        )
        row = cur.fetchone()

    return row[0] if row else None


if __name__ == "__main__":
    try:
        from .db import get_connection
    except ImportError:  # pragma: no cover - supports script execution from app/
        from db import get_connection

    conn = get_connection()
    try:
        print(find_exact_duplicate(conn, "nobody@nowhere.com"))
    finally:
        conn.close() 