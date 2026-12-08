# ShopSphere – E-commerce Order and Inventory Management System

## 1. Project Overview

ShopSphere is a Python-based e-commerce order and inventory management system developed using SQLite. It manages products, customers, orders, coupons and inventory while preventing overselling through database transactions.

## 2. Technologies Used

- Python
- SQLite
- Pandas
- Faker
- Requests
- Pytest
- Flake8
- Git

## 3. Main Features

1. Product CRUD operations
2. Customer and order management
3. Inventory management
4. Transaction-based stock control
5. Overselling prevention
6. Pandas-based ETL data cleaning
7. Holiday data integration
8. SQL business analytics
9. Database indexing and query optimization
10. Automated testing

## 4. Dataset Scale

| Entity | Records |
|---|---:|
| Products | 5,000 |
| Customers | 1,000 |
| Orders | 20,000 |
| Order Items | 20,000 |
| Inventory | 5,000 |
| Coupons | 10 |
| Holidays | 3 |

The 20,000 synthetic orders cover November 1–30, 2026.

## 5. Project Structure

```text
ShopSphere/
├── data/
├── logs/
├── reports/
├── sql/
├── src/
├── tests/
├── requirements.txt
└── README.md
```

## 6. Installation

Clone the repository:

```bash
git clone https://github.com/jiteshvishwakarma21/ShopSphere.git
cd ShopSphere
```

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Generate synthetic data:

```bash
python -m src.seed_data
```

Run the application:

```bash
python -m src.main
```

Run the ETL pipeline:

```bash
python -m src.etl
```

Run holiday data integration:

```bash
python -m src.holiday_api
```

## 7. Database Design

The database contains seven tables:

- products
- customers
- orders
- order_items
- inventory
- coupons
- holidays

Relationships:

- One customer can place many orders.
- One coupon can be associated with many orders.
- One order can contain many order items.
- One product can appear in many order items.
- Each product has one inventory record.

The ER diagram is available at `reports/ShopSphere_ER_Diagram.png`.

## 8. Normalization (1NF, 2NF and 3NF)

- **1NF:** Each column stores atomic values, and each table has a primary key.
- **2NF:** Non-key attributes depend on the complete primary key.
- **3NF:** Non-key attributes depend on the key and not on other non-key attributes. Customer, product, order, coupon and inventory data are stored separately.

The `unit_price` in order_items preserves the historical price charged at the time of purchase.

## 9. ETL and Analytics

The ETL pipeline extracts 1,100 raw product records, cleans them into 1,000 records and loads them into SQLite.

The cleaning process handles duplicate records, missing prices, category standardization and derived columns.

Run SQL and Pandas cross-validation:

```bash
python -m src.analysis
```

The verified SQL and Pandas category sales results match.

## 10. Indexing and Query Optimization

The project uses indexes on:

- orders.order_date
- orders.status
- order_items.product_id
- products.category

The order-date query execution plan confirms the use of `idx_orders_date`.

## 11. Testing

Run automated tests:

```bash
python -m pytest -v
```

Five automated tests cover:

- Product existence
- Stock reduction
- Overselling prevention
- Negative stock validation
- Transaction rollback

Run code quality checks:

```bash
python -m flake8 src tests
```

## 12. Data Sources and Limitations

Product, customer and order records are synthetic and generated using Faker.

Holiday records use a local CSV fallback because the Nager.Date endpoint returned HTTP 204 during development.

The generated November dataset contains no rejected orders. Overselling prevention is verified separately through automated tests.

## 13. AI Tool Disclosure

ChatGPT was used for project planning, troubleshooting, code suggestions, documentation and report preparation. The implementation was reviewed and tested by the student.

## Author

Jitesh Vishwakarma