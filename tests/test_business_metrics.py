
# importing the libraries needed for financial testing
import sqlite3
import pandas as pd
import pytest

from pathlib import Path
from contextlib import closing


# locating the nekura bi database
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "business_intelligence.db"


# setting the assumed currency conversion rate
BRL_TO_USD = 0.20


# loading the financial data for testing
@pytest.fixture(scope="module")
def financial_data():

    with closing(sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )) as conn:

        df = pd.read_sql_query(
            "SELECT * FROM sales",
            conn
        )

    df["price_usd"] = df["price"] * BRL_TO_USD

    df["freight_value_usd"] = (
        df["freight_value"] * BRL_TO_USD
    )

    df["total_value_usd"] = (
        df["price_usd"] + df["freight_value_usd"]
    )

    return df


# checking the total merchandise revenue in brl
def test_total_revenue_brl(financial_data):

    revenue = financial_data["price"].sum()

    assert revenue == pytest.approx(
        13221498.11,
        abs=0.01
    )


# checking the total merchandise revenue in usd
def test_total_revenue_usd(financial_data):

    revenue = financial_data["price_usd"].sum()

    assert revenue == pytest.approx(
        2644299.62,
        abs=0.01
    )


# checking the total shipping charges in brl
def test_total_shipping_brl(financial_data):

    shipping = financial_data["freight_value"].sum()

    assert shipping == pytest.approx(
        2198275.64,
        abs=0.01
    )


# checking the total shipping charges in usd
def test_total_shipping_usd(financial_data):

    shipping = financial_data["freight_value_usd"].sum()

    assert shipping == pytest.approx(
        439655.13,
        abs=0.01
    )


# checking the combined merchandise and shipping value
def test_total_transaction_value(financial_data):

    total_value = financial_data["total_value_usd"].sum()

    assert total_value == pytest.approx(
        3083954.75,
        abs=0.01
    )


# checking the total number of orders
def test_total_orders(financial_data):

    orders = financial_data["order_id"].nunique()

    assert orders == 96478


# checking the total number of customers
def test_total_customers(financial_data):

    customers = financial_data[
        "customer_unique_id"
    ].nunique()

    assert customers == 93358


# checking the average order value
def test_average_order_value(financial_data):

    revenue = financial_data["price_usd"].sum()

    orders = financial_data["order_id"].nunique()

    average_order_value = revenue / orders

    assert average_order_value == pytest.approx(
        27.41,
        abs=0.01
    )


# checking that monthly revenue matches total revenue
def test_monthly_revenue_consistency(financial_data):

    monthly_revenue = financial_data.groupby(
        "year_month"
    )["price_usd"].sum()

    total_revenue = financial_data["price_usd"].sum()

    assert monthly_revenue.sum() == pytest.approx(
        total_revenue,
        abs=0.01
    )


# checking that category revenue matches total revenue
def test_category_revenue_consistency(financial_data):

    category_revenue = financial_data.groupby(
        "product_category_name_english"
    )["price_usd"].sum()

    total_revenue = financial_data["price_usd"].sum()

    assert category_revenue.sum() == pytest.approx(
        total_revenue,
        abs=0.01
    )


# checking that regional revenue matches total revenue
def test_regional_revenue_consistency(financial_data):

    regional_revenue = financial_data.groupby(
        "customer_state"
    )["price_usd"].sum()

    total_revenue = financial_data["price_usd"].sum()

    assert regional_revenue.sum() == pytest.approx(
        total_revenue,
        abs=0.01
    )


# checking the highest revenue product category
def test_top_product_category(financial_data):

    categories = financial_data.groupby(
        "product_category_name_english"
    )["price_usd"].sum()

    top_category = categories.idxmax()

    assert top_category == "health_beauty"


# checking the highest revenue state
def test_top_revenue_state(financial_data):

    states = financial_data.groupby(
        "customer_state"
    )["price_usd"].sum()

    top_state = states.idxmax()

    assert top_state == "SP"


# checking the highest revenue month
def test_top_revenue_month(financial_data):

    monthly_revenue = financial_data.groupby(
        "year_month"
    )["price_usd"].sum()

    top_month = monthly_revenue.idxmax()

    assert top_month == "2017-11"


# checking that the converted prices are not negative
def test_non_negative_revenue(financial_data):

    assert (financial_data["price_usd"] >= 0).all()


# checking that revenue shares add up to 100 percent
def test_revenue_share_percentage(financial_data):

    categories = financial_data.groupby(
        "product_category_name_english"
    )["price_usd"].sum()

    revenue_share = (
        categories / categories.sum()
    ) * 100

    assert revenue_share.sum() == pytest.approx(
        100,
        abs=0.01
    )


# checking the currency conversion calculation
def test_currency_conversion(financial_data):

    original_revenue = financial_data["price"].sum()

    converted_revenue = financial_data["price_usd"].sum()

    assert converted_revenue == pytest.approx(
        original_revenue * BRL_TO_USD,
        abs=0.01
    )
