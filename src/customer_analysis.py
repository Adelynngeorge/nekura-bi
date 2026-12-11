
# importing the libraries needed for customer analysis
import pandas as pd
import numpy as np
import sqlite3
from pathlib import Path
from contextlib import closing


# locating the database
BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "business_intelligence.db"


# setting the assumed currency conversion rate
BRL_TO_USD = 0.20


# loading customer purchase data
def load_customer_data():

    # connecting to the database in read-only mode
    with closing(sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )) as conn:

        # selecting the columns needed for customer analysis
        query = """
        SELECT
            customer_unique_id,
            order_id,
            order_purchase_timestamp,
            price
        FROM sales
        """

        df = pd.read_sql_query(query, conn)

    # converting purchase dates into datetime
    df["order_purchase_timestamp"] = pd.to_datetime(
        df["order_purchase_timestamp"],
        errors="coerce"
    )

    # removing records with missing customer information
    df = df.dropna(subset=[
        "customer_unique_id",
        "order_id",
        "order_purchase_timestamp",
        "price"
    ]).copy()

    # converting Brazilian currency into usd
    df["price_usd"] = df["price"] * BRL_TO_USD

    return df


# calculating the customer rfm scores
def calculate_rfm(df):

    # checking if customer data is available
    if df.empty:

        raise ValueError("No customer data is available.")

    # setting the reference date after the last purchase
    reference_date = (
        df["order_purchase_timestamp"].max().normalize()
        + pd.Timedelta(days=1)
    )

    # grouping the purchase data by unique customer
    rfm = df.groupby("customer_unique_id").agg(

        last_purchase=(
            "order_purchase_timestamp",
            "max"
        ),

        frequency=(
            "order_id",
            "nunique"
        ),

        monetary=(
            "price_usd",
            "sum"
        )

    ).reset_index()

    # calculating the number of days since the last purchase
    rfm["recency"] = (
        reference_date
        - rfm["last_purchase"].dt.normalize()
    ).dt.days

    # calculating the recency score
    rfm["r_score"] = (
        6 - np.ceil(
            rfm["recency"]
            .rank(method="average", pct=True) * 5
        )
    ).clip(1, 5).astype(int)

    # calculating the frequency score
    rfm["f_score"] = (
        rfm["frequency"]
        .clip(lower=1, upper=5)
        .astype(int)
    )

    # calculating the monetary score
    rfm["m_score"] = np.ceil(
        rfm["monetary"]
        .rank(method="average", pct=True) * 5
    ).clip(1, 5).astype(int)

    # calculating the combined rfm score
    rfm["rfm_score"] = (
        rfm["r_score"]
        + rfm["f_score"]
        + rfm["m_score"]
    )

    # assigning customers to different segments
    rfm["customer_segment"] = rfm.apply(
        segment_customer,
        axis=1
    )

    return rfm


# creating the customer segmentation rules
def segment_customer(row):

    r = row["r_score"]
    f = row["f_score"]
    m = row["m_score"]

    # identifying recent high-value repeat customers
    if r >= 4 and f >= 2 and m >= 4:

        return "Champions"

    # identifying inactive high-value repeat customers
    elif r <= 2 and f >= 2 and m >= 4:

        return "At-Risk Customers"

    # identifying loyal repeat customers
    elif r >= 3 and f >= 2:

        return "Loyal Customers"

    # identifying recent first-time customers
    elif r == 5 and f == 1:

        return "New Customers"

    # identifying customers with growth potential
    elif r >= 3 and m >= 3:

        return "Potential Loyalists"

    # identifying customers with long periods of inactivity
    elif r == 1:

        return "Lost Customers"

    else:

        return "Regular Customers"


# summarizing the customer segments
def summarize_segments(rfm):

    # calculating the performance of each customer segment
    summary = rfm.groupby("customer_segment").agg(

        total_customers=(
            "customer_unique_id",
            "nunique"
        ),

        total_revenue=(
            "monetary",
            "sum"
        ),

        average_customer_value=(
            "monetary",
            "mean"
        ),

        average_recency=(
            "recency",
            "mean"
        ),

        average_frequency=(
            "frequency",
            "mean"
        )

    ).reset_index()

    # calculating the percentage of customers in each segment
    summary["customer_percentage"] = (
        summary["total_customers"]
        / len(rfm)
        * 100
    )

    # calculating the total customer revenue
    total_revenue = summary["total_revenue"].sum()

    # calculating the revenue contribution of each segment
    summary["revenue_percentage"] = (
        summary["total_revenue"]
        / total_revenue
        * 100
        if total_revenue else 0
    )

    # rounding the summary results
    summary = summary.round(2)

    # sorting the segments by revenue
    summary = summary.sort_values(
        "total_revenue",
        ascending=False
    ).reset_index(drop=True)

    return summary


# running the complete customer analysis
def run_customer_analysis():

    # loading the customer purchase data
    df = load_customer_data()

    # calculating the customer rfm scores
    rfm = calculate_rfm(df)

    # creating the customer segment summary
    summary = summarize_segments(rfm)

    return rfm, summary


# testing the customer analysis in the terminal
if __name__ == "__main__":

    rfm, summary = run_customer_analysis()

    # calculating the main customer metrics
    total_customers = len(rfm)

    repeat_customers = (
        rfm["frequency"] > 1
    ).sum()

    repeat_rate = (
        repeat_customers / total_customers * 100
        if total_customers else 0
    )

    print("\nCUSTOMER INTELLIGENCE AND RFM ANALYSIS")

    print("\nTotal Customers:")
    print(f"{total_customers:,}")

    print("\nTotal Customer Revenue:")
    print(f"${rfm['monetary'].sum():,.2f}")

    print("\nRepeat Customers:")
    print(f"{repeat_customers:,}")

    print("\nRepeat Purchase Rate:")
    print(f"{repeat_rate:.2f}%")

    print("\nAverage Customer Spending:")
    print(f"${rfm['monetary'].mean():,.2f}")

    print("\nCustomer RFM Scores:")
    print(rfm.head(10).to_string(index=False))

    print("\nCustomer Segment Summary:")
    print(summary.to_string(index=False))

    # locating the folder for the processed data
    output_folder = BASE_DIR / "data" / "processed"

    output_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    # saving the individual customer rfm scores
    rfm.to_csv(
        output_folder / "customer_rfm.csv",
        index=False
    )

    # saving the customer segmentation summary
    summary.to_csv(
        output_folder / "customer_segments.csv",
        index=False
    )

    print("\nCustomer analysis completed successfully.")
