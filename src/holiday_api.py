
import logging
from pathlib import Path

import pandas as pd

from src.database import get_connection

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_FILE = BASE_DIR / "data" / "holidays.csv"

logging.basicConfig(
    filename=BASE_DIR / "logs" / "holiday_api.log",
    level=logging.INFO
)


def extract_holidays():
    return pd.read_csv(CSV_FILE)


def transform_holidays(df):
    df = df.rename(columns={
        "date": "holiday_date",
        "name": "holiday_name"
    })

    df["holiday_date"] = pd.to_datetime(
        df["holiday_date"], errors="coerce"
    )

    df = df.dropna(
        subset=["holiday_date", "holiday_name"]
    )

    df["holiday_date"] = df["holiday_date"].dt.strftime(
        "%Y-%m-%d"
    )

    df = df.drop_duplicates(subset="holiday_date")

    return df[[
        "holiday_date", "holiday_name", "country_code"
    ]]


def load_holidays(df):
    connection = get_connection()

    try:
        connection.executemany("""
            INSERT OR IGNORE INTO holidays
            (holiday_date, holiday_name, country_code)
            VALUES (?, ?, ?)
        """, df.itertuples(index=False, name=None))

        connection.commit()

        logging.info("Holiday CSV loaded successfully.")
        print("Holiday records loaded:", len(df))

    except Exception:
        connection.rollback()
        logging.exception("Holiday loading failed.")
        raise

    finally:
        connection.close()


def run():
    try:
        raw_data = extract_holidays()
        clean_data = transform_holidays(raw_data)

        print("Extracted records:", len(raw_data))
        print("Cleaned records:", len(clean_data))

        load_holidays(clean_data)

    except Exception:
        logging.exception("Holiday ETL failed.")
        raise


if __name__ == "__main__":
    run()
