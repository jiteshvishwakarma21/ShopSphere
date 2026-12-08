import pandas as pd

from src.database import get_connection


def validate_category_sales():
    connection = get_connection()

    try:
        # Calculate category sales using SQL.
        sql_result = pd.read_sql_query("""
            SELECT
                p.category,
                SUM(oi.quantity) AS units_sold,
                ROUND(
                    SUM(oi.quantity * oi.unit_price), 2
                ) AS revenue
            FROM products p
            JOIN order_items oi
                ON p.product_id = oi.product_id
            JOIN orders o
                ON oi.order_id = o.order_id
            WHERE o.status = 'placed'
            GROUP BY p.category
            ORDER BY p.category
        """, connection)

        # Read the same data into Pandas.
        products = pd.read_sql_query(
            "SELECT product_id, category FROM products",
            connection
        )

        items = pd.read_sql_query("""
            SELECT order_id, product_id, quantity, unit_price
            FROM order_items
        """, connection)

        orders = pd.read_sql_query("""
            SELECT order_id
            FROM orders
            WHERE status = 'placed'
        """, connection)

        # Join the data using Pandas.
        data = items.merge(products, on="product_id")
        data = data.merge(orders, on="order_id")

        data["revenue"] = data["quantity"] * data["unit_price"]

        pandas_result = (
            data.groupby("category", as_index=False)
            .agg(
                units_sold=("quantity", "sum"),
                revenue=("revenue", "sum")
            )
            .sort_values("category")
            .reset_index(drop=True)
        )

        pandas_result["revenue"] = pandas_result["revenue"].round(2)

        print("\nSQL Results:")
        print(sql_result.to_string(index=False))

        print("\nPandas Results:")
        print(pandas_result.to_string(index=False))

        # Compare both results.
        pd.testing.assert_frame_equal(
            sql_result.reset_index(drop=True),
            pandas_result,
            check_dtype=False,
            check_exact=False,
            atol=0.01
        )

        print("\nSUCCESS: SQL and Pandas results match.")

    finally:
        connection.close()


if __name__ == "__main__":
    validate_category_sales()
