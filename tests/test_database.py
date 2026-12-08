
import sqlite3
import pytest


@pytest.fixture
def connection():
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON")

    conn.executescript("""
        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            product_name TEXT NOT NULL,
            price REAL CHECK(price >= 0)
        );

        CREATE TABLE inventory (
            product_id INTEGER PRIMARY KEY,
            stock_quantity INTEGER CHECK(stock_quantity >= 0),
            FOREIGN KEY(product_id) REFERENCES products(product_id)
        );
    """)

    conn.execute(
        "INSERT INTO products VALUES (1, 'Mouse', 799)"
    )
    conn.execute(
        "INSERT INTO inventory VALUES (1, 10)"
    )

    yield conn
    conn.close()


def test_product_exists(connection):
    result = connection.execute(
        "SELECT product_name FROM products WHERE product_id = 1"
    ).fetchone()

    assert result[0] == "Mouse"


def test_stock_reduction(connection):
    connection.execute("""
        UPDATE inventory
        SET stock_quantity = stock_quantity - 3
        WHERE product_id = 1 AND stock_quantity >= 3
    """)

    stock = connection.execute(
        "SELECT stock_quantity FROM inventory WHERE product_id = 1"
    ).fetchone()[0]

    assert stock == 7


def test_prevent_overselling(connection):
    cursor = connection.execute("""
        UPDATE inventory
        SET stock_quantity = stock_quantity - 15
        WHERE product_id = 1 AND stock_quantity >= 15
    """)

    assert cursor.rowcount == 0

    stock = connection.execute(
        "SELECT stock_quantity FROM inventory WHERE product_id = 1"
    ).fetchone()[0]

    assert stock == 10


def test_negative_stock_rejected(connection):
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute(
            "UPDATE inventory SET stock_quantity = -5 WHERE product_id = 1"
        )


def test_transaction_rollback(connection):

    connection.execute(
        "INSERT INTO products VALUES (2, 'Keyboard', 1499)"
    )
    connection.execute(
        "INSERT INTO inventory VALUES (2, 5)"
    )

    with pytest.raises(sqlite3.IntegrityError):
        connection.execute(
            "INSERT INTO inventory VALUES (999, 10)"
        )

    connection.rollback()

    product = connection.execute(
        "SELECT * FROM products WHERE product_id = 2"
    ).fetchone()

    inventory = connection.execute(
        "SELECT * FROM inventory WHERE product_id = 2"
    ).fetchone()

    assert product is None
    assert inventory is None
