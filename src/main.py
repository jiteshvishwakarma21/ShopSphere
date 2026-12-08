
import uuid
from src.database import get_connection


class ShopSphere:

    def add_product(self):
        connection = get_connection()

        try:
            sku = input("Enter SKU: ")
            name = input("Product name: ")
            category = input("Category: ")
            price = float(input("Price: "))
            stock = int(input("Opening stock: "))

            if price < 0 or stock < 0:
                raise ValueError("Price and stock cannot be negative.")

            connection.execute("BEGIN")

            cursor = connection.execute("""
                INSERT INTO products
                (sku, product_name, category, price)
                VALUES (?, ?, ?, ?)
            """, (sku, name, category, price))

            connection.execute("""
                INSERT INTO inventory (product_id, stock_quantity)
                VALUES (?, ?)
            """, (cursor.lastrowid, stock))

            connection.commit()
            print("Product added successfully.")

        except (ValueError, Exception) as error:
            connection.rollback()
            print("Error:", error)

        finally:
            connection.close()

    def view_products(self):
        connection = get_connection()

        products = connection.execute("""
            SELECT p.product_id, p.sku, p.product_name,
                   p.category, p.price, i.stock_quantity
            FROM products p
            JOIN inventory i ON p.product_id = i.product_id
        """).fetchall()

        print("\nID | SKU | NAME | CATEGORY | PRICE | STOCK")

        for product in products:
            print(product)

        connection.close()

    def update_product(self):
        connection = get_connection()

        try:
            product_id = int(input("Product ID: "))
            name = input("New product name: ")
            category = input("New category: ")
            price = float(input("New price: "))

            if price < 0:
                raise ValueError("Price cannot be negative.")

            cursor = connection.execute("""
                UPDATE products
                SET product_name = ?, category = ?, price = ?
                WHERE product_id = ?
            """, (name, category, price, product_id))

            connection.commit()

            if cursor.rowcount:
                print("Product updated successfully.")
            else:
                print("Product not found.")

        except (ValueError, Exception) as error:
            connection.rollback()
            print("Error:", error)

        finally:
            connection.close()

    def delete_product(self):
        connection = get_connection()

        try:
            product_id = int(input("Product ID to delete: "))

            connection.execute("BEGIN")

            connection.execute("""
                DELETE FROM inventory WHERE product_id = ?
            """, (product_id,))

            cursor = connection.execute("""
                DELETE FROM products WHERE product_id = ?
            """, (product_id,))

            if cursor.rowcount == 0:
                raise ValueError("Product not found.")

            connection.commit()
            print("Product deleted successfully.")

        except Exception as error:
            connection.rollback()
            print("Cannot delete product:", error)

        finally:
            connection.close()

    def place_order(self):
        connection = get_connection()

        try:
            product_id = int(input("Product ID: "))
            customer_id = int(input("Customer ID: "))
            quantity = int(input("Quantity: "))

            if quantity <= 0:
                raise ValueError("Quantity must be positive.")

            connection.execute("BEGIN IMMEDIATE")

            product = connection.execute("""
                SELECT p.price, i.stock_quantity
                FROM products p
                JOIN inventory i ON p.product_id = i.product_id
                WHERE p.product_id = ?
            """, (product_id,)).fetchone()

            customer = connection.execute("""
                SELECT customer_id FROM customers
                WHERE customer_id = ?
            """, (customer_id,)).fetchone()

            if product is None or customer is None:
                raise ValueError("Invalid product or customer.")

            price, stock = product
            status = "placed" if quantity <= stock else "rejected"

            cursor = connection.execute("""
                INSERT INTO orders
                (order_number, customer_id, order_date, status)
                VALUES (?, ?, date('now'), ?)
            """, (
                "ORD-" + uuid.uuid4().hex[:10].upper(),
                customer_id,
                status
            ))

            connection.execute("""
                INSERT INTO order_items
                (order_id, product_id, quantity,
                 unit_price, stock_at_attempt)
                VALUES (?, ?, ?, ?, ?)
            """, (cursor.lastrowid, product_id,
                  quantity, price, stock))

            if status == "placed":
                connection.execute("""
                    UPDATE inventory
                    SET stock_quantity = stock_quantity - ?
                    WHERE product_id = ?
                """, (quantity, product_id))

            connection.commit()

            if status == "placed":
                print("Order placed successfully!")
                print("Remaining stock:", stock - quantity)
            else:
                print("Order rejected! Insufficient stock.")
                print("Available stock:", stock)

        except Exception as error:
            connection.rollback()
            print("Order failed:", error)

        finally:
            connection.close()

    def view_orders(self):
        connection = get_connection()

        orders = connection.execute("""
            SELECT o.order_number, c.customer_name,
                   o.order_date, o.status,
                   p.product_name, oi.quantity
            FROM orders o
            JOIN customers c ON o.customer_id = c.customer_id
            JOIN order_items oi ON o.order_id = oi.order_id
            JOIN products p ON oi.product_id = p.product_id
            ORDER BY o.order_id DESC
            LIMIT 20
        """).fetchall()

        for order in orders:
            print(order)

        connection.close()

    def run(self):
        while True:
            print("\n===== SHOPSPHERE =====")
            print("1. Add Product")
            print("2. View Products")
            print("3. Update Product")
            print("4. Delete Product")
            print("5. Place Order")
            print("6. View Orders")
            print("7. Exit")

            choice = input("Enter choice: ")

            if choice == "1":
                self.add_product()
            elif choice == "2":
                self.view_products()
            elif choice == "3":
                self.update_product()
            elif choice == "4":
                self.delete_product()
            elif choice == "5":
                self.place_order()
            elif choice == "6":
                self.view_orders()
            elif choice == "7":
                print("Thank you for using ShopSphere!")
                break
            else:
                print("Invalid choice.")


if __name__ == "__main__":
    ShopSphere().run()
