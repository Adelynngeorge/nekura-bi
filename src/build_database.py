import pandas as pd
import sqlite3
from pathlib import Path

# Define project paths
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
DB_DIR = BASE_DIR / "database"

# Load all five datasets
orders = pd.read_csv(RAW_DIR / "olist_orders_dataset.csv")
items = pd.read_csv(RAW_DIR / "olist_order_items_dataset.csv")
customers = pd.read_csv(RAW_DIR / "olist_customers_dataset.csv")
products = pd.read_csv(RAW_DIR / "olist_products_dataset.csv")
categories = pd.read_csv(RAW_DIR / "product_category_name_translation.csv")

# Store datasets in a dictionary
datasets = {
    "Orders": orders,
    "Order Items": items,
    "Customers": customers,
    "Products": products,
    "Categories": categories
}

# Explore each dataset
for name, df in datasets.items():
    print("\n" + "=" * 50)
    print(f"DATASET: {name}")
    print("=" * 50)

    print(f"Total rows: {df.shape[0]:,}")
    print(f"Total columns: {df.shape[1]}")
    print(f"Missing values: {df.isnull().sum().sum():,}")
    print(f"Duplicate rows: {df.duplicated().sum():,}")

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nMissing values by column:")
    print(df.isnull().sum())

print("\nData exploration completed successfully!")


# Data Cleaning and Transformation

print("\nStarting data cleaning and transformation...")

data_columns = {
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
}
for column in data_columns:
    orders[column] = pd.to_datetime(orders[column], errors="coerce")
print ("\nOrder status distribution:")
print(orders["order_status"].value_counts())

clean_orders = orders[orders["order_status"] == "delivered"].copy()

products[products
         ["product_category_name"] == (products["product_category_name"].isnull())]

products = products.rename(columns={"products_name_lenght": "product_name_length", "product_description_lenght": "product_description_length"})

clean_orders["delivery_days"] = (clean_orders["order_delivered_customer_date"] - clean_orders["order_purchase_timestamp"]).dt.total_seconds() / 86400

clean_orders["is_late"] = (
    clean_orders["order_delivered_customer_date"]
    > clean_orders["order_estimated_delivery_date"]
).astype("Int64")


clean_orders.loc[
    clean_orders["order_delivered_customer_date"].isna(),
    "is_late"
] = pd.NA

print("\nDATA CLEANING RESULTS")
print("=" * 50)

print(f"Original orders: {len(orders):,}")
print(f"Delivered orders: {len(clean_orders):,}")
print(f"Excluded orders: {len(orders) - len(clean_orders):,}")

print(
    "Missing product categories:",
    products["product_category_name"].isna().sum()
)

print(
    "Average delivery days:",
    round(clean_orders["delivery_days"].mean(), 2)
)

print(
    "Late delivery rate:",
    round(clean_orders["is_late"].mean() * 100, 2),
    "%"
)

print("\nData cleaning completed successfully!")
    
      # Final product category cleaning
products["product_category_name"] = (
    products["product_category_name"].fillna("Unknown")
)

print(
    "Remaining missing product categories:",
    products["product_category_name"].isna().sum()
)

# Merage of datasets

print("\nStarting data merging...")

sales = clean_orders.merge(
    items,
    on="order_id",
    how="inner",
    validate="one_to_many"
)

sales = sales.merge(
    customers,
    on="customer_id",
    how="left",
    validate="many_to_one"
)

sales = sales.merge(
    products,
    on="product_id",
    how="left",
    validate="many_to_one"
)

sales = sales.merge(
    categories,
    on="product_category_name",
    how="left",
    validate="many_to_one"
)

sales["product_category_name_english"] = (
    sales["product_category_name_english"]
    .fillna("Unknown")
)

# Feature engineering
sales["total_item_value"] = (
    sales["price"] + sales["freight_value"]
)

sales["year"] = sales["order_purchase_timestamp"].dt.year
sales["month"] = sales["order_purchase_timestamp"].dt.month

sales["year_month"] = (
    sales["order_purchase_timestamp"]
    .dt.strftime("%Y-%m")
)

sales["day_of_week"] = (
    sales["order_purchase_timestamp"]
    .dt.day_name()
)

# Displaying business metrics
print("\nDATA MERGING RESULTS")
print("=" * 50)

print(f"Total sales records: {len(sales):,}")
print(f"Total columns: {len(sales.columns)}")
print(f"Unique orders: {sales['order_id'].nunique():,}")
print(f"Unique customers: {sales['customer_unique_id'].nunique():,}")
print(f"Merchandise sales: R$ {sales['price'].sum():,.2f}")
print(f"Shipping charges: R$ {sales['freight_value'].sum():,.2f}")
print(f"Total sales value: R$ {sales['total_item_value'].sum():,.2f}")

print("\nData merging completed successfully!")

# Processing data sets
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

sales.to_csv(
    PROCESSED_DIR / "cleaned_sales.csv",
    index=False
)

print("\nCleaned dataset saved successfully!")

#create SQL database 
DB_DIR.mkdir(parents=True, exist_ok=True)

db_path = DB_DIR / "business_intelligence.db"

with sqlite3.connect(db_path) as conn:

    sales.to_sql(
        "sales",
        conn,
        if_exists="replace",
        index=False
    )

    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_order_item
        ON sales(order_id, order_item_id)
    """)

    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_year_month
        ON sales(year_month)
    """)

    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_category
        ON sales(product_category_name_english)
    """)

    result = conn.execute(
        "SELECT COUNT(*) FROM sales"
    ).fetchone()

    print("\nDATABASE RESULTS")
    print("=" * 50)
    print(f"Database records: {result[0]:,}")
    print(f"Database location: {db_path}")

print("\nSQLite database created successfully!")

# ==========================================
# CURRENCY CONVERSION: BRL TO USD
# ==========================================

BRL_TO_USD = 0.20

sales["price_usd"] = (
    sales["price"] * BRL_TO_USD
)

sales["freight_value_usd"] = (
    sales["freight_value"] * BRL_TO_USD
)

sales["total_item_value_usd"] = (
    sales["price_usd"] + sales["freight_value_usd"]
)

# Save updated CSV
sales.to_csv(
    PROCESSED_DIR / "cleaned_sales.csv",
    index=False
)

# Update SQLite database
with sqlite3.connect(db_path) as conn:
    sales.to_sql(
        "sales",
        conn,
        if_exists="replace",
        index=False
    )

    conn.execute("""
        CREATE UNIQUE INDEX idx_order_item
        ON sales(order_id, order_item_id)
    """)

    conn.execute("""
        CREATE INDEX idx_year_month
        ON sales(year_month)
    """)

    conn.execute("""
        CREATE INDEX idx_category
        ON sales(product_category_name_english)
    """)
#currency conversion results from BRL to USD
print("\nUSD CONVERSION RESULTS")
print("=" * 50)

print(f"Merchandise sales: ${sales['price_usd'].sum():,.2f}")
print(f"Shipping charges: ${sales['freight_value_usd'].sum():,.2f}")
print(f"Total sales: ${sales['total_item_value_usd'].sum():,.2f}")

print("\nCurrency conversion completed successfully!")