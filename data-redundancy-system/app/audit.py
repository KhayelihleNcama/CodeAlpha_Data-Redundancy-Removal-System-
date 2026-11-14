def log_decision(conn, record: dict, result: dict):
    with conn.cursor() as cur:
        cur.execute(
            """INSERT INTO ingestion_log (verdict,reasons, match_id,email,)
            VALUES (%S,%S,%S,%S)""",
            (
                result["verdict"],
                "; ".join(result["reasons"]),
                result.get("match_id"),
                record.get("email"),
            ),
        )
    conn.commit()

if __name__ == "__main__":
    from db import get_connection