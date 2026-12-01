from pathlib import Path
from fastapi.responses import FileResponse
from typing import Optional

from fastapi import FastAPI
from pydantic import BaseModel

from db import get_connection
from pipeline import process_and_log

app = FastAPI(title="Data Redundancy Removal System")

#api.py: processes records over the web
#It exposes the pipeline as web addresses using FastAPI. GET /health answers "ok", and POST /records accepts a record as JSON, runs
#it through process_and_log and returns the verdict. It's what a frontend will talk to.
class RecordIn(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/records")
def add_record_endpoint(rec: RecordIn):
    conn = get_connection()
    try:
        return process_and_log(conn, rec.model_dump())
    finally:
        conn.close()


@app.get("/log")
def get_log(limit: int = 20):
    keys = ["id", "created_at", "verdict", "reasons", "matched_id", "email"]
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT id, created_at, verdict, reasons, matched_id, email
                   FROM ingestion_log ORDER BY id DESC LIMIT %s""",
                (min(limit, 100),),
            )
            rows = cur.fetchall()
    finally:
        conn.close()
    return [dict(zip(keys, row)) for row in rows]



STATIC = Path(__file__).parent / "static"


@app.get("/")
def home():
    return FileResponse(STATIC / "index.html")
