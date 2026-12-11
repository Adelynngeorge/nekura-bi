import pandas as pd
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "business_intelligence.db"


def run_query(query):
    with sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    ) as conn:
        return pd.read_sql_query(query, conn)


print("Connected to business intelligence database!")

# Caculation of Executive KPI 

kpi_query = """
SELECT
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_unique_id) AS total_customers,
    COUNT(*) AS items_sold,
    ROUND(SUM(price), 2) AS merchandise_sales,
    ROUND(SUM(freight_value), 2) AS shipping_charges,
    ROUND(SUM(total_item_value), 2) AS total_sales,
    ROUND(
        SUM(price) / COUNT(DISTINCT order_id),
        2
    ) AS average_order_value
FROM sales
"""

kpis = run_query(kpi_query)

print("\nEXECUTIVE KPIs")
print("=" * 60)
print(kpis.T)

#monthly sales analysis
# Monthly sales analysis

monthly_query = """
SELECT
    year_month,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(price), 2) AS monthly_sales
FROM sales
GROUP BY year_month
ORDER BY year_month
"""

monthly_sales = run_query(monthly_query)

print("\nMONTHLY SALES TRENDS")
print("=" * 60)
print(monthly_sales.to_string(index=False))

#product category performance analysis

category_query = """
SELECT
    product_category_name_english AS category,
    COUNT(*) AS items_sold,
    ROUND(SUM(price), 2) AS merchandise_sales
FROM sales
GROUP BY product_category_name_english
ORDER BY merchandise_sales DESC
LIMIT 10
"""

top_categories = run_query(category_query)

print("\nTOP 10 PRODUCT CATEGORIES")
print("=" * 60)
print(top_categories.to_string(index=False))

#geographical sales analysis

state_query = """
SELECT
    customer_state,
    COUNT(DISTINCT customer_unique_id) AS customers,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(price), 2) AS merchandise_sales
FROM sales
GROUP BY customer_state
ORDER BY merchandise_sales DESC
LIMIT 10
"""

top_states = run_query(state_query)

print("\nTOP 10 STATES BY SALES")
print("=" * 60)
print(top_states.to_string(index=False))

#delivery performance analysis
delivery_query = """
WITH order_level AS (
    SELECT
        order_id,
        MAX(delivery_days) AS delivery_days,
        MAX(is_late) AS is_late
    FROM sales
    GROUP BY order_id
)
SELECT
    ROUND(AVG(delivery_days), 2) AS avg_delivery_days,
    SUM(is_late) AS late_orders,
    COUNT(is_late) AS orders_with_known_status,
    ROUND(AVG(is_late) * 100, 2) AS late_delivery_rate
FROM order_level
"""

delivery = run_query(delivery_query)

print("\nDELIVERY PERFORMANCE")
print("=" * 60)
print(delivery.T)