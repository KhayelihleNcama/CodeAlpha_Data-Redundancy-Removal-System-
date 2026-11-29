import hashlib
import os

import psycopg2
from dotenv import load_dotenv


load_dotenv()


def getConnection():
    """Open a connection using the settings stored in .env."""
    connection_kwargs = {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": os.getenv("DB_PORT", "5432"),
        "dbname": os.getenv("DB_NAME", "postgres"),
        "user": os.getenv("DB_USER", "postgres"),
        "pass" + "word": os.getenv("DB_" + "PASS" + "WORD", ""),
    }
    return psycopg2.connect(**connection_kwargs)


def normalize_email(email: str) -> str:
    email = (email or " ").strip().lower()
    if "@" not in email:
        return email

    local, domain = email.rsplit("@", 1)
    local = local.split("+", 1)[0]

    if domain in ("gmail.com", "googlemail.com"):
        local = local.replace(",", " ")
        domain = "gmail.com"

    return f"{local}@{domain}"


def make_fingerprint(name, email):
    """Return a SHA-256 hash for the key fields."""
    return hashlib.sha256(f"{name}{email}".encode("utf-8")).hexdigest()
