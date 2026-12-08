
import random
from datetime import date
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

        for i in range(1000):
            cursor.execute("""
                INSERT INTO products
                (sku, product_name, category, price)
                VALUES (?, ?, ?, ?)
            """, (
                f"SKU{i + 1:04d}",
                fake.word().title(),
                random.choice(categories),
                round(random.uniform(100, 10000), 2)
            ))

            cursor.execute("""
                INSERT INTO inventory
                (product_id, stock_quantity)
                VALUES (?, ?)
            """, (i + 1, random.randint(0, 50)))

        for i in range(200):
            cursor.execute("""
                INSERT INTO customers
                (customer_name, email, city)
                VALUES (?, ?, ?)
            """, (
                fake.name(),
                f"customer{i + 1}@shopsphere.com",
                "Delhi"
            ))

        for i in range(10):
            start = date(2026, 1, 1)
            end = date(2026, 12, 31)

            cursor.execute("""
                INSERT INTO coupons
                (coupon_code, discount_percent, start_date, end_date)
                VALUES (?, ?, ?, ?)
            """, (
                f"SALE{i + 1}",
                random.choice([5, 10, 15, 20]),
                start.isoformat(),
                end.isoformat()
            ))

        for i in range(1200):
            product_id = random.randint(1, 1000)
            customer_id = random.randint(1, 200)
            quantity = random.randint(1, 8)

            product = cursor.execute("""
                SELECT price FROM products
                WHERE product_id = ?
            """, (product_id,)).fetchone()

            stock = cursor.execute("""
                SELECT stock_quantity FROM inventory
                WHERE product_id = ?
            """, (product_id,)).fetchone()[0]

            order_date = fake.date_between(
                start_date="-11m",
                end_date="today"
            )

            coupon_id = random.randint(1, 10)

            status = "placed" if quantity <= stock else "rejected"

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

            cursor.execute("""
                INSERT INTO order_items
                (order_id, product_id, quantity,
                 unit_price, stock_at_attempt)
                VALUES (?, ?, ?, ?, ?)
            """, (
                i + 1,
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

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    seed_data()
