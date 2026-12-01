
#audit.py: the logbook

#log_decision writes one row into the ingestion_log table with the verdict,
# the reasons, the matched record's id and the email.
#  Nothing the system decides is lost
def log_decision(conn, record: dict, result: dict):
    if not isinstance(record, dict):
        raise TypeError("record must be a dict")
    if not isinstance(result, dict):
        raise TypeError("result must be a dict")

    verdict = result.get("verdict", "UNKNOWN")
    reasons = result.get("reasons") or []
    if isinstance(reasons, (list, tuple)):
        reasons_text = "; ".join(str(reason) for reason in reasons)
    else:
        reasons_text = str(reasons)

    with conn.cursor() as cur:
        cur.execute(
            """INSERT INTO ingestion_log (verdict, reasons, match_id, email)
            VALUES (%s, %s, %s, %s)""",
            (
                verdict,
                reasons_text,
                result.get("match_id"),
                record.get("email"),
            ),
        )
    conn.commit()



if __name__ == "__main__":
    try:
        from .db import get_connection
    except ImportError:  # pragma: no cover - supports script execution from app/
        from db import get_connection

    conn = get_connection()
    fake_record = {"email": "demo@acme.co.za"}
    fake_result = {"verdict": "FALSE_POSITIVE", "reasons": ["invalid name", "invalid phone"]}
    log_decision(conn, fake_record, fake_result)

    with conn.cursor() as cur:
        cur.execute("SELECT verdict, reasons, email FROM ingestion_log ORDER BY id DESC LIMIT 1")
        print(cur.fetchone())
    conn.close() 