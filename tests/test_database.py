
# importing the libraries needed for database testing
import sqlite3
import pytest
import pandas as pd

from pathlib import Path
from contextlib import closing


# locating the nekura bi database
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "business_intelligence.db"


# loading the sales data once for all database tests
@pytest.fixture(scope="module")
def sales_data():

    with closing(sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )) as conn:

        df = pd.read_sql_query(
            "SELECT * FROM sales",
            conn
        )

    return df


# checking if the database exists
def test_database_exists():

    assert DB_PATH.exists()


# checking if the sales table exists
def test_sales_table_exists():

    with closing(sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )) as conn:

        result = conn.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name = 'sales'
            """
        ).fetchone()

    assert result is not None


# checking if the database is corrupted
def test_database_integrity():

    with closing(sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )) as conn:

        result = conn.execute(
            "PRAGMA integrity_check"
        ).fetchone()

    assert result[0] == "ok"


# checking if the sales table contains data
def test_sales_data_not_empty(sales_data):

    assert not sales_data.empty


# checking the total number of sales records
def test_sales_record_count(sales_data):

    assert len(sales_data) == 110197


# checking if all important columns exist
def test_required_columns(sales_data):

    required_columns = {
        "order_id",
        "order_item_id",
        "customer_unique_id",
        "product_id",
        "price",
        "freight_value",
        "customer_state",
        "order_purchase_timestamp",
        "product_category_name_english",
        "order_status"
    }

    assert required_columns.issubset(
        sales_data.columns
    )


# checking for duplicate order items
def test_no_duplicate_order_items(sales_data):

    duplicates = sales_data.duplicated(
        subset=["order_id", "order_item_id"]
    ).sum()

    assert duplicates == 0


# checking for missing order ids
def test_no_missing_order_ids(sales_data):

    assert sales_data["order_id"].notna().all()


# checking for missing customer ids
def test_no_missing_customer_ids(sales_data):

    assert sales_data["customer_unique_id"].notna().all()


# checking for missing product categories
def test_no_missing_product_categories(sales_data):

    assert sales_data[
        "product_category_name_english"
    ].notna().all()


# checking for missing or negative product prices
def test_valid_product_prices(sales_data):

    assert sales_data["price"].notna().all()
    assert (sales_data["price"] >= 0).all()


# checking for missing or negative shipping charges
def test_valid_shipping_charges(sales_data):

    assert sales_data["freight_value"].notna().all()
    assert (sales_data["freight_value"] >= 0).all()


# checking that the database only contains delivered orders
def test_delivered_orders_only(sales_data):

    assert (
        sales_data["order_status"] == "delivered"
    ).all()


# checking the total number of unique customers
def test_unique_customer_count(sales_data):

    assert (
        sales_data["customer_unique_id"].nunique()
        == 93358
    )


# checking the total number of unique orders
def test_unique_order_count(sales_data):

    assert (
        sales_data["order_id"].nunique()
        == 96478
    )
