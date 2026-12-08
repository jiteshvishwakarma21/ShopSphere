
import logging
import random
from pathlib import Path

import pandas as pd
from faker import Faker

from src.database import get_connection

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_FILE = BASE_DIR / "data" / "raw_products.csv"
CLEAN_FILE = BASE_DIR / "data" / "cleaned_products.csv"

fake = Faker("en_IN")
random.seed(42)

logging.basicConfig(
    filename=BASE_DIR / "logs" / "etl.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def extract_data():
    categories = [
        "Electronics", "Clothing", "Books", "Home", "Sports"
    ]

    records = []

    for i in range(1000):
        category = random.choice(categories)

        records.append({
            "sku": f"ETL{i + 1:04d}",
            "product_name": fake.word().title(),
            "category": random.choice([
                category, category.lower(), category.upper()
            ]),
            "price": (
                None if i % 20 == 0
                else round(random.uniform(100, 10000), 2)
            ),
            "created_date": fake.date_between(
                start_date="-1y", end_date="today"
            )
        })

    # Add 100 duplicate SKU records.
    duplicates = random.sample(records, 100)
    records.extend(duplicates)

    random.shuffle(records)

    pd.DataFrame(records).to_csv(RAW_FILE, index=False)
    logging.info("Extraction completed: %s raw records.", len(records))
    print(f"Extracted {len(records)} raw records.")


def transform_data():
    df = pd.read_csv(RAW_FILE)
    raw_count = len(df)

    # Standardise category names.
    df["category"] = df["category"].str.strip().str.title()

    # Remove duplicate SKUs.
    df = df.drop_duplicates(subset="sku", keep="first").copy()
    logging.info(
        "Transformation: %s duplicate records removed.",
        raw_count - len(df)
    )

    # Convert prices and replace missing values.
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    missing_prices = df["price"].isna().sum()
    df["price"] = df["price"].fillna(
        df.groupby("category")["price"].transform("median")
    )
    logging.info(
        "Transformation: %s missing prices handled.", missing_prices
    )

    # Convert dates.
    df["created_date"] = pd.to_datetime(
        df["created_date"], errors="coerce"
    )

    # Remove records that cannot be loaded safely.
    df = df.dropna(
        subset=["sku", "product_name", "category", "price",
                "created_date"]
    ).copy()

    # Engineer a price category.
    df["price_band"] = pd.cut(
        df["price"],
        bins=[-1, 1000, 5000, float("inf")],
        labels=["Budget", "Mid-range", "Premium"]
    )

    # Calculate category averages and merge them back.
    category_summary = (
        df.groupby("category", as_index=False)["price"]
        .mean()
        .rename(columns={"price": "category_avg_price"})
    )

    df = df.merge(category_summary, on="category", how="left")

    df["created_date"] = df["created_date"].dt.strftime("%Y-%m-%d")

    df.to_csv(CLEAN_FILE, index=False)
    logging.info(
        "Transformation completed: %s clean records.", len(df)
    )

    print(f"Cleaned records: {len(df)}")
    print("\nRecords by category:")
    print(df.groupby("category")["sku"].count())

    return df


def load_data(df):
    connection = get_connection()

    try:
        inserted_rows = 0
        # Add the new columns if they do not exist.
        columns = [
            row[1] for row in connection.execute(
                "PRAGMA table_info(products)"
            ).fetchall()
        ]

        if "created_date" not in columns:
            connection.execute(
                "ALTER TABLE products ADD COLUMN created_date TEXT"
            )

        if "price_band" not in columns:
            connection.execute(
                "ALTER TABLE products ADD COLUMN price_band TEXT"
            )

        connection.execute("BEGIN")

        for row in df.itertuples(index=False):
            cursor = connection.execute("""
                INSERT OR IGNORE INTO products
                (sku, product_name, category, price,
                 created_date, price_band)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                row.sku,
                row.product_name,
                row.category,
                float(row.price),
                row.created_date,
                str(row.price_band)
            ))

            if cursor.rowcount:
                inserted_rows += 1
                connection.execute("""
                    INSERT INTO inventory
                    (product_id, stock_quantity)
                    VALUES (?, 0)
                """, (cursor.lastrowid,))

        connection.commit()
        logging.info(
            "ETL load completed: %s new products inserted.",
            inserted_rows
        )
        print("Data loaded into SQLite successfully.")

    except Exception:
        connection.rollback()
        logging.exception("ETL load failed.")
        raise

    finally:
        connection.close()


def run_pipeline():
    logging.info("ETL pipeline started.")
    try:
        extract_data()
        df = transform_data()
        load_data(df)
        logging.info("ETL pipeline completed successfully.")
    except Exception:
        logging.exception("ETL pipeline failed.")
        raise


if __name__ == "__main__":
    run_pipeline()
