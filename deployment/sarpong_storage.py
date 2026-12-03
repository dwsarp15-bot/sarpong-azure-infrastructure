import json
import os
import sqlite3
from pathlib import Path

# Database location
if os.getenv("SARPONG_DB_PATH"):
    DB_PATH = Path(os.environ["SARPONG_DB_PATH"])
elif os.name == "nt":
    DB_PATH = Path(__file__).resolve().parent / "data" / "sarpong.db"
else:
    DB_PATH = Path("/home/data/sarpong.db")

DB_PATH.parent.mkdir(parents=True, exist_ok=True)

COLLECTIONS = ("customers", "products", "sales")


def get_connection():
    connection = sqlite3.connect(
        str(DB_PATH),
        timeout=30
    )
    connection.execute("PRAGMA busy_timeout = 30000")
    return connection


def initialise_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS app_data (
                collection TEXT PRIMARY KEY,
                records TEXT NOT NULL
            )
        """)

        for collection in COLLECTIONS:
            connection.execute(
                """
                INSERT OR IGNORE INTO app_data
                (collection, records)
                VALUES (?, '[]')
                """,
                (collection,)
            )


def load_all():
    initialise_database()

    with get_connection() as connection:
        rows = connection.execute(
            "SELECT collection, records FROM app_data"
        ).fetchall()

    data = {
        name: json.loads(records)
        for name, records in rows
    }

    return {
        name: data.get(name, [])
        for name in COLLECTIONS
    }


def save_all(customers, products, sales):
    initialise_database()

    records = {
        "customers": customers,
        "products": products,
        "sales": sales
    }

    with get_connection() as connection:
        connection.execute("BEGIN IMMEDIATE")

        for collection, values in records.items():
            connection.execute(
                """
                UPDATE app_data
                SET records = ?
                WHERE collection = ?
                """,
                (
                    json.dumps(values, ensure_ascii=False),
                    collection
                )
            )


def database_location():
    return str(DB_PATH)
