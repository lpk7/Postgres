from typing import Final
from pathlib import Path
import os

import psycopg
from psycopg import Connection

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"

if ENV_FILE.exists():
    with open(ENV_FILE) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key, value)

DB_NAME: Final[str] = os.getenv("DB_NAME", "inventorydb")
DB_USER: Final[str] = os.getenv("DB_USER", "app_user")
DB_PASSWORD: Final[str] = os.getenv("DB_PASSWORD", "123456")
DB_HOST: Final[str] = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT: Final[int] = int(os.getenv("DB_PORT", "5432"))

_CONN: Connection | None = None


def connect() -> None:
    global _CONN
    _CONN = psycopg.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
        autocommit=True,
    )


def close() -> None:
    if _CONN is not None:
        _CONN.close()


def get_conn() -> Connection:
    if _CONN is None:
        raise RuntimeError("Database connection has not been established")
    return _CONN
