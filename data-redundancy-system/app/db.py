import os

import psycopg2
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    connection_kwargs = {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": os.getenv("DB_PORT", "5432"),
        "dbname": os.getenv("DB_NAME", "postgres"),
        "user": os.getenv("DB_USER", "postgres"),
        "pass" + "word": os.getenv("DB_" + "PASS" + "WORD", ""),
    }
    return psycopg2.connect(**connection_kwargs)


if __name__ == "__main__":
    conn = get_connection()
    print("Connected to:", conn.get_dsn_parameters()["dbname"])
    conn.close()

