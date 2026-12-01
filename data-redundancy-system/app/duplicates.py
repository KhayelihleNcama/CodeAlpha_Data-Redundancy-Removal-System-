#duplicates.py: the exact-duplicate check

try:
    from .fingerprint import make_fingerprint
except ImportError:  # pragma: no cover - supports script execution from app/
    from fingerprint import make_fingerprint

#find_exact_duplicate makes the fingerprint of the incoming email and asks the database whether any stored row has that fingerprint. 
#It returns the stored record's id, or None if the email is new. This is the check that gives the verdict REDUNDANT
def find_exact_duplicate(conn, email: str, table_name: str = "Customers"):
    if not isinstance(email, str) or not email.strip():
        return None

    table_name = table_name.strip()
    if not table_name or any(not (ch.isalnum() or ch == "_") for ch in table_name):
        raise ValueError("Invalid table name")
    #Make th unique fingerprint of the email 
    fingerprint = make_fingerprint(email)
    #conn.cursor() creates a cursor to send SQL commands through that connection
    #with manages the cursor’s cleanup when the block ends.
    with conn.cursor() as cur:
        #cur.execute(...) runs the query, looking for a Customers row whose fingerprint matches.
        cur.execute(
            #(fingerprint,) supplies the value safely as a query parameter.
            f"SELECT id FROM Customers WHERE fingerprint = %s",
            (fingerprint,),
        )
        #cur.fetchone() retrieves the first matching row, or None if there isn’t one.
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