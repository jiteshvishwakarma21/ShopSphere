
# ShopSphere - E-commerce Order and Inventory Management

## Project Overview

ShopSphere is a Python-based e-commerce order and
inventory management system developed using SQLite.

It manages products, customers, orders, coupons and
inventory while preventing overselling.

## Technologies Used

- Python
- SQLite
- Pandas
- Faker
- Requests
- Pytest
- Flake8
- Git

## Features

1. Product CRUD operations
2. Customer and order management
3. Inventory management
4. Transaction-based stock control
5. Overselling prevention
6. Pandas ETL data cleaning
7. Public holiday CSV integration
8. SQL business analysis
9. Database indexing
10. Automated testing

## Project Structure

ShopSphere/
    data/
    src/
    tests/
    sql/
    reports/
    logs/
    requirements.txt
    README.md

## Installation on macOS

Clone the repository:

    git clone https://github.com/jiteshvishwakarma21/ShopSphere.git
    cd ShopSphere

Create virtual environment:

    python3 -m venv venv
    source venv/bin/activate

Install dependencies:

    pip install -r requirements.txt

Initialize database:

    python -m src.database

Generate synthetic data:

    python -m src.seed_data

Run application:

    python -m src.main

Run ETL pipeline:

    python -m src.etl

Import holiday records:

    python -m src.holiday_api

Run tests:

    python -m pytest -v

Run code quality check:

    python -m flake8 src tests

## Analysis

Run SQL and Pandas cross-validation:

    python -m src.analysis

ETL logs are stored in logs/etl.log.

## ER Diagram

The database contains these relationships:

- Customers (1) to Orders (many).
- Coupons (1) to Orders (many); coupon selection is optional.
- Orders (1) to Order Items (many).
- Products (1) to Order Items (many).
- Products (1) to Inventory (1).

## Normalization (1NF, 2NF and 3NF)

- 1NF: Each column stores individual values, and each table has a primary key.
- 2NF: Non-key attributes depend on the complete primary key. The tables use single-column primary keys.
- 3NF: Non-key attributes depend on the key and not on other non-key attributes. Customer, product, order, coupon and inventory data are stored in separate tables.

Order item unit_price preserves the historical price charged at the time of purchase.

## Database

The project uses SQLite with seven tables:

- products
- customers
- orders
- order_items
- inventory
- coupons
- holidays

## Testing

Automated tests cover product existence,
stock reduction, overselling prevention and
negative stock validation.

## Data Source

Synthetic product, customer and order records
are generated using Faker.

Holiday records use a local CSV fallback because
the Nager.Date endpoint returned HTTP 204
during development.

## Author

Jitesh Vishwakarma
