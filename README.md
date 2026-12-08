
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

    git clone YOUR_GITHUB_REPOSITORY_URL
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

    pytest -v

Run code quality check:

    flake8 src tests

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
