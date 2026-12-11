
# importing the libraries needed for delivery analysis
import pandas as pd
import sqlite3
from pathlib import Path
from contextlib import closing


# locating the database
BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "business_intelligence.db"


# setting the assumed currency conversion rate
BRL_TO_USD = 0.20


# loading the delivery data from the database
def load_delivery_data():

    # connecting to the database in read-only mode
    with closing(sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )) as conn:

        query = """
        SELECT
            order_id,
            customer_state,
            product_category_name_english,
            order_purchase_timestamp,
            order_delivered_customer_date,
            order_estimated_delivery_date,
            price,
            freight_value
        FROM sales
        """

        df = pd.read_sql_query(query, conn)

    # converting the delivery dates into datetime
    date_columns = [
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]

    for column in date_columns:

        df[column] = pd.to_datetime(
            df[column],
            errors="coerce"
        )

    # converting the monetary values into usd
    df["price_usd"] = df["price"] * BRL_TO_USD

    df["shipping_cost_usd"] = (
        df["freight_value"] * BRL_TO_USD
    )

    return df


# calculating delivery performance at the order level
def calculate_delivery_metrics(df):

    # grouping by order to avoid counting multiple items twice
    orders = df.groupby("order_id").agg(

        customer_state=(
            "customer_state",
            "first"
        ),

        purchase_date=(
            "order_purchase_timestamp",
            "first"
        ),

        delivered_date=(
            "order_delivered_customer_date",
            "first"
        ),

        estimated_date=(
            "order_estimated_delivery_date",
            "first"
        ),

        revenue=(
            "price_usd",
            "sum"
        ),

        shipping_cost=(
            "shipping_cost_usd",
            "sum"
        )

    ).reset_index()

    # removing orders with missing delivery dates
    orders = orders.dropna(subset=[
        "purchase_date",
        "delivered_date",
        "estimated_date"
    ]).copy()

    # calculating the delivery duration in days
    orders["delivery_days"] = (
        orders["delivered_date"]
        - orders["purchase_date"]
    ).dt.total_seconds() / 86400

    # removing invalid negative delivery durations
    orders = orders[
        orders["delivery_days"] >= 0
    ].copy()

    # comparing calendar dates to avoid incorrect late deliveries
    orders["delay_days"] = (
        orders["delivered_date"].dt.normalize()
        - orders["estimated_date"].dt.normalize()
    ).dt.days

    # identifying late deliveries
    orders["is_late"] = (
        orders["delay_days"] > 0
    ).astype(int)

    # identifying on-time deliveries
    orders["is_on_time"] = (
        orders["delay_days"] <= 0
    ).astype(int)

    # calculating the number of days an order was late
    orders["days_late"] = (
        orders["delay_days"].clip(lower=0)
    )

    # creating a month column for trend analysis
    orders["year_month"] = (
        orders["purchase_date"]
        .dt.to_period("M")
        .astype(str)
    )

    return orders


# calculating the main logistics metrics
def calculate_logistics_kpis(orders):

    if orders.empty:

        raise ValueError(
            "No valid delivery records are available."
        )

    total_orders = len(orders)

    late_orders = orders["is_late"].sum()

    on_time_orders = orders["is_on_time"].sum()

    # calculating the main delivery performance indicators
    kpis = {

        "total_orders":
            total_orders,

        "average_delivery_days":
            orders["delivery_days"].mean(),

        "late_orders":
            late_orders,

        "on_time_orders":
            on_time_orders,

        "late_delivery_rate":
            late_orders / total_orders * 100,

        "on_time_delivery_rate":
            on_time_orders / total_orders * 100,

        "total_shipping_cost":
            orders["shipping_cost"].sum(),

        "average_shipping_cost":
            orders["shipping_cost"].mean(),

        "average_delay_days":
            orders.loc[
                orders["is_late"] == 1,
                "days_late"
            ].mean() if late_orders else 0
    }

    return kpis


# analyzing delivery performance by customer state
def analyze_states(orders):

    summary = orders.groupby("customer_state").agg(

        total_orders=(
            "order_id",
            "nunique"
        ),

        average_delivery_days=(
            "delivery_days",
            "mean"
        ),

        late_orders=(
            "is_late",
            "sum"
        ),

        average_shipping_cost=(
            "shipping_cost",
            "mean"
        ),

        total_shipping_cost=(
            "shipping_cost",
            "sum"
        )

    ).reset_index()

    # calculating the late delivery rate for each state
    summary["late_delivery_rate"] = (
        summary["late_orders"]
        / summary["total_orders"]
        * 100
    )

    # calculating the on-time delivery rate
    summary["on_time_delivery_rate"] = (
        100 - summary["late_delivery_rate"]
    )

    return summary.round(2).sort_values(
        "late_delivery_rate",
        ascending=False
    )


# analyzing monthly delivery performance
def analyze_monthly_delivery(orders):

    monthly = orders.groupby("year_month").agg(

        total_orders=(
            "order_id",
            "nunique"
        ),

        average_delivery_days=(
            "delivery_days",
            "mean"
        ),

        late_orders=(
            "is_late",
            "sum"
        ),

        average_shipping_cost=(
            "shipping_cost",
            "mean"
        )

    ).reset_index()

    # calculating the monthly late delivery rate
    monthly["late_delivery_rate"] = (
        monthly["late_orders"]
        / monthly["total_orders"]
        * 100
    )

    # calculating the monthly on-time delivery rate
    monthly["on_time_delivery_rate"] = (
        100 - monthly["late_delivery_rate"]
    )

    return monthly.round(2).sort_values(
        "year_month"
    )


# analyzing shipping charges by product category
def analyze_shipping_categories(df):

    categories = df.groupby(
        "product_category_name_english"
    ).agg(

        total_items=(
            "order_id",
            "size"
        ),

        total_revenue=(
            "price_usd",
            "sum"
        ),

        total_shipping_cost=(
            "shipping_cost_usd",
            "sum"
        ),

        average_shipping_cost=(
            "shipping_cost_usd",
            "mean"
        )

    ).reset_index()

    # calculating shipping charges relative to revenue
    categories["shipping_revenue_ratio"] = (
        categories["total_shipping_cost"]
        .div(
            categories["total_revenue"].where(
                categories["total_revenue"] > 0
            )
        )
        * 100
    )

    return categories.round(2).sort_values(
        "total_shipping_cost",
        ascending=False
    )


# running the complete delivery analysis
def run_delivery_analysis():

    # loading the original sales records
    df = load_delivery_data()

    # creating order-level delivery records
    orders = calculate_delivery_metrics(df)

    # calculating the logistics metrics
    kpis = calculate_logistics_kpis(orders)

    # analyzing delivery performance by state
    states = analyze_states(orders)

    # analyzing monthly delivery trends
    monthly = analyze_monthly_delivery(orders)

    # analyzing shipping charges by product category
    categories = analyze_shipping_categories(df)

    return orders, kpis, states, monthly, categories


# testing the delivery analysis in the terminal
if __name__ == "__main__":

    orders, kpis, states, monthly, categories = (
        run_delivery_analysis()
    )

    print("\nDELIVERY AND LOGISTICS INTELLIGENCE")

    print("\nTotal Orders with Valid Delivery Dates:")
    print(f"{kpis['total_orders']:,}")

    print("\nAverage Delivery Time:")
    print(f"{kpis['average_delivery_days']:.2f} days")

    print("\nOn-Time Delivery Rate:")
    print(f"{kpis['on_time_delivery_rate']:.2f}%")

    print("\nLate Delivery Rate:")
    print(f"{kpis['late_delivery_rate']:.2f}%")

    print("\nLate Orders:")
    print(f"{kpis['late_orders']:,}")

    print("\nTotal Shipping Charges:")
    print(f"${kpis['total_shipping_cost']:,.2f}")

    print("\nAverage Shipping Charge per Order:")
    print(f"${kpis['average_shipping_cost']:,.2f}")

    print("\nAverage Delay for Late Orders:")
    print(f"{kpis['average_delay_days']:.2f} days")

    print("\nDelivery Performance by State:")
    print(states.to_string(index=False))

    print("\nMonthly Delivery Performance:")
    print(monthly.to_string(index=False))

    print("\nTop 10 Categories by Shipping Charges:")
    print(categories.head(10).to_string(index=False))

    # locating the folder for the processed data
    output_folder = BASE_DIR / "data" / "processed"

    output_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    # saving the delivery analysis reports
    orders.to_csv(
        output_folder / "delivery_orders.csv",
        index=False
    )

    states.to_csv(
        output_folder / "delivery_by_state.csv",
        index=False
    )

    monthly.to_csv(
        output_folder / "monthly_delivery.csv",
        index=False
    )

    categories.to_csv(
        output_folder / "shipping_by_category.csv",
        index=False
    )

    print("\nDelivery analysis completed successfully.")
