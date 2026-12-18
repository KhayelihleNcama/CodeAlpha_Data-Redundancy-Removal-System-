import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from typing import Optional

from fastapi import FastAPI
from pydantic import BaseModel

from .db import get_connection
from .pipeline import process_and_log

app = FastAPI(title="Data Redundancy Removal System")

@app.get("/")
def root():
    return {"status": "ok", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok"}




class RecordIn(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None


@app.post("/records")
def add_record(rec: RecordIn):
    conn = get_connection()
    try:
        result = process_and_log(conn, rec.model_dump())
        return result
    finally:
        conn.close()
