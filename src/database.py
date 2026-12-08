
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "data" / "shopsphere.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    schema_path = BASE_DIR / "sql" / "schema.sql"

    connection = get_connection()

    try:
        with open(schema_path, "r") as file:
            connection.executescript(file.read())

        print("Database initialized successfully.")

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
