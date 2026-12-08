
import random
from datetime import date, timedelta

from faker import Faker

from src.database import get_connection

fake = Faker("en_IN")
random.seed(42)
Faker.seed(42)


def seed_data():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        if cursor.execute(
            "SELECT COUNT(*) FROM products"
        ).fetchone()[0] > 0:
            print("Data already exists. Skipping seed.")
            return

        categories = [
            "Electronics", "Clothing", "Books",
            "Home", "Sports"
        ]

        product_ids = []

        # Generate 4,000 base products.
        for i in range(4000):
            cursor.execute("""
                INSERT INTO products
                (sku, product_name, category, price)
                VALUES (?, ?, ?, ?)
            """, (
                f"SKU{i + 1:05d}",
                fake.word().title(),
                random.choice(categories),
                round(random.uniform(100, 10000), 2)
            ))

            product_id = cursor.lastrowid
            product_ids.append(product_id)

            cursor.execute("""
                INSERT INTO inventory
                (product_id, stock_quantity)
                VALUES (?, ?)
            """, (product_id, random.randint(100, 250)))

        # Generate 1,000 customers.
        for i in range(1000):
            cursor.execute("""
                INSERT INTO customers
                (customer_name, email, city)
                VALUES (?, ?, ?)
            """, (
                fake.name(),
                f"customer{i + 1}@shopsphere.com",
                fake.city()
            ))

        # Generate 10 coupons.
        for i in range(10):
            cursor.execute("""
                INSERT INTO coupons
                (coupon_code, discount_percent, start_date, end_date)
                VALUES (?, ?, ?, ?)
            """, (
                f"SALE{i + 1}",
                random.choice([5, 10, 15, 20]),
                "2026-11-01",
                "2026-11-30"
            ))

        # Generate exactly 20,000 orders in November.
        start_date = date(2026, 11, 1)
        total_days = 30

        for i in range(20000):
            product_id = random.choice(product_ids)
            customer_id = random.randint(1, 1000)
            quantity = random.randint(1, 5)

            product = cursor.execute("""
                SELECT price FROM products
                WHERE product_id = ?
            """, (product_id,)).fetchone()

            stock = cursor.execute("""
                SELECT stock_quantity FROM inventory
                WHERE product_id = ?
            """, (product_id,)).fetchone()[0]

            order_date = start_date + timedelta(
                days=random.randint(0, total_days - 1)
            )

            coupon_id = random.choice(
                [None, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
            )

            status = (
                "placed" if quantity <= stock else "rejected"
            )

            cursor.execute("""
                INSERT INTO orders
                (order_number, customer_id, coupon_id,
                 order_date, status)
                VALUES (?, ?, ?, ?, ?)
            """, (
                f"ORD{i + 1:05d}",
                customer_id,
                coupon_id,
                order_date.isoformat(),
                status
            ))

            order_id = cursor.lastrowid

            cursor.execute("""
                INSERT INTO order_items
                (order_id, product_id, quantity,
                 unit_price, stock_at_attempt)
                VALUES (?, ?, ?, ?, ?)
            """, (
                order_id,
                product_id,
                quantity,
                product[0],
                stock
            ))

            if status == "placed":
                cursor.execute("""
                    UPDATE inventory
                    SET stock_quantity = stock_quantity - ?
                    WHERE product_id = ?
                """, (quantity, product_id))

        connection.commit()

        print("Synthetic data generated successfully.")
        print("Base products: 4000")
        print("Customers: 1000")
        print("Orders: 20000")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    seed_data()
