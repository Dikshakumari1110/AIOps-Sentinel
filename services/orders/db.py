import os

import psycopg
from psycopg.rows import dict_row

DB_SETTINGS = {
    "host": os.getenv("DB_HOST", "postgres"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "user": os.environ["POSTGRES_USER"],
    "password": os.environ["POSTGRES_PASSWORD"],
    "dbname": os.environ["POSTGRES_DB"],
    "connect_timeout": 5,
}


def get_conn() -> psycopg.Connection:
    """Open a new database connection. Rows come back as dicts."""
    return psycopg.connect(**DB_SETTINGS, row_factory=dict_row)


def init_db() -> None:
    """Create the orders table if it does not exist yet."""
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id UUID PRIMARY KEY,
                item TEXT NOT NULL,
                quantity INTEGER NOT NULL CHECK (quantity > 0),
                status TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT now()
            )
            """
        )