
# importing the libraries needed for business reporting
import pandas as pd
import sqlite3

from pathlib import Path
from io import BytesIO
from contextlib import closing
from datetime import datetime

from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, LineChart, Reference

from src.customer_analysis import run_customer_analysis
from src.delivery_analysis import run_delivery_analysis


# locating the database
BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "business_intelligence.db"


# setting the assumed currency conversion rate
BRL_TO_USD = 0.20


# loading the business sales data
def load_sales_data():

    with closing(sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )) as conn:

        df = pd.read_sql_query(
            "SELECT * FROM sales",
            conn
        )

    # converting the purchase dates
    df["order_purchase_timestamp"] = pd.to_datetime(
        df["order_purchase_timestamp"],
        errors="coerce"
    )

    # converting the financial values into usd
    df["price_usd"] = df["price"] * BRL_TO_USD

    df["freight_value_usd"] = (
        df["freight_value"] * BRL_TO_USD
    )

    return df


# creating the executive summary
def create_executive_summary(df, rfm, logistics_kpis):

    # calculating the main business metrics
    revenue = df["price_usd"].sum()

    orders = df["order_id"].nunique()

    customers = df["customer_unique_id"].nunique()

    shipping = df["freight_value_usd"].sum()

    average_order_value = (
        revenue / orders if orders else 0
    )

    repeat_customers = (
        rfm["frequency"] > 1
    ).sum()

    repeat_rate = (
        repeat_customers / customers
        if customers else 0
    )

    # organizing the executive metrics
    summary = pd.DataFrame({

        "Metric": [

            "Merchandise Revenue (USD)",
            "Total Orders",
            "Unique Customers",
            "Average Order Value (USD)",
            "Total Shipping Charges (USD)",
            "Repeat Customers",
            "Repeat Purchase Rate",
            "Valid Delivery Orders",
            "Average Delivery Days",
            "On-Time Delivery Rate",
            "Late Delivery Rate",
            "Average Shipping Charge (USD)",
            "Average Delay Days",
            "Assumed USD per BRL",
            "Report Generated"

        ],

        "Value": [

            revenue,
            orders,
            customers,
            average_order_value,
            shipping,
            repeat_customers,
            repeat_rate,
            logistics_kpis["total_orders"],
            logistics_kpis["average_delivery_days"],
            logistics_kpis["on_time_delivery_rate"] / 100,
            logistics_kpis["late_delivery_rate"] / 100,
            logistics_kpis["average_shipping_cost"],
            logistics_kpis["average_delay_days"],
            BRL_TO_USD,
            datetime.now().strftime("%Y-%m-%d %H:%M")

        ]

    })

    return summary


# analyzing monthly revenue
def create_monthly_revenue(df):

    monthly = df.groupby("year_month").agg(

        revenue_usd=(
            "price_usd",
            "sum"
        ),

        total_orders=(
            "order_id",
            "nunique"
        ),

        total_customers=(
            "customer_unique_id",
            "nunique"
        ),

        shipping_charges_usd=(
            "freight_value_usd",
            "sum"
        )

    ).reset_index()

    # calculating the average order value
    monthly["average_order_value_usd"] = (
        monthly["revenue_usd"]
        / monthly["total_orders"]
    )

    # sorting the results by month
    monthly = monthly.sort_values(
        "year_month"
    ).reset_index(drop=True)

    # calculating monthly revenue growth
    monthly["revenue_growth_pct"] = (
        monthly["revenue_usd"]
        .pct_change()
        * 100
    )

    return monthly.round(2)


# analyzing product category performance
def create_product_performance(df):

    products = df.groupby(
        "product_category_name_english"
    ).agg(

        revenue_usd=(
            "price_usd",
            "sum"
        ),

        total_items=(
            "order_id",
            "size"
        ),

        total_orders=(
            "order_id",
            "nunique"
        ),

        shipping_charges_usd=(
            "freight_value_usd",
            "sum"
        )

    ).reset_index()

    # calculating the revenue contribution
    total_revenue = products["revenue_usd"].sum()

    products["revenue_share_pct"] = (
        products["revenue_usd"]
        / total_revenue
        * 100
        if total_revenue else 0
    )

    return products.round(2).sort_values(
        "revenue_usd",
        ascending=False
    )


# analyzing revenue across customer states
def create_regional_revenue(df):

    regions = df.groupby("customer_state").agg(

        revenue_usd=(
            "price_usd",
            "sum"
        ),

        total_orders=(
            "order_id",
            "nunique"
        ),

        total_customers=(
            "customer_unique_id",
            "nunique"
        ),

        shipping_charges_usd=(
            "freight_value_usd",
            "sum"
        )

    ).reset_index()

    # calculating regional average order value
    regions["average_order_value_usd"] = (
        regions["revenue_usd"]
        / regions["total_orders"]
    )

    return regions.round(2).sort_values(
        "revenue_usd",
        ascending=False
    )


# formatting the excel worksheets
def format_worksheet(ws):

    # creating the header design
    header_fill = PatternFill(
        fill_type="solid",
        fgColor="17365D"
    )

    header_font = Font(
        color="FFFFFF",
        bold=True,
        size=11
    )

    alternate_fill = PatternFill(
        fill_type="solid",
        fgColor="EDF3F8"
    )

    # formatting the column headers
    for cell in ws[1]:

        cell.fill = header_fill

        cell.font = header_font

        cell.alignment = Alignment(
            vertical="center",
            wrap_text=True
        )

    ws.row_dimensions[1].height = 32

    # formatting the remaining rows
    for row in ws.iter_rows(min_row=2):

        for cell in row:

            if cell.row % 2 == 0:

                cell.fill = alternate_fill

            cell.alignment = Alignment(
                vertical="center"
            )

    # adjusting the column widths
    for column in ws.columns:

        max_length = 0

        column_letter = get_column_letter(
            column[0].column
        )

        for cell in column:

            if cell.value is not None:

                max_length = max(
                    max_length,
                    len(str(cell.value))
                )

        ws.column_dimensions[column_letter].width = min(
            max(max_length + 4, 15),
            45
        )

    # formatting currency and percentage columns
    currency_columns = {
        "total_revenue",
        "average_customer_value",
        "total_shipping_cost",
        "average_shipping_cost"
    }

    percentage_columns = {
        "customer_percentage",
        "revenue_percentage",
        "late_delivery_rate",
        "on_time_delivery_rate",
        "shipping_revenue_ratio"
    }

    for header in ws[1]:

        name = str(header.value).lower()

        for row_number in range(2, ws.max_row + 1):

            cell = ws.cell(
                row=row_number,
                column=header.column
            )

            if "usd" in name or name in currency_columns:

                cell.number_format = '$#,##0.00'

            elif name.endswith("_pct") or name in percentage_columns:

                # the percentage values are already multiplied by 100
                cell.number_format = '0.00"%"'

            elif isinstance(cell.value, float):

                cell.number_format = '#,##0.00'

            elif isinstance(cell.value, int):

                cell.number_format = '#,##0'

    # freezing the header row
    ws.freeze_panes = "A2"

    # enabling excel filters
    ws.auto_filter.ref = ws.dimensions

    # hiding the default gridlines
    ws.sheet_view.showGridLines = False


# formatting the executive summary values
def format_executive_summary(ws):

    for row_number in range(2, ws.max_row + 1):

        metric = str(
            ws.cell(row_number, 1).value
        )

        value = ws.cell(row_number, 2)

        if "(USD)" in metric:

            value.number_format = '$#,##0.00'

        elif "Rate" in metric:

            value.number_format = '0.00%'

        elif metric == "Assumed USD per BRL":

            value.number_format = '0.00'

        elif "Days" in metric:

            value.number_format = '0.00'

        elif isinstance(value.value, (int, float)):

            value.number_format = '#,##0'

    ws.column_dimensions["A"].width = 38

    ws.column_dimensions["B"].width = 25


# creating the monthly revenue chart
def add_revenue_chart(ws):

    if ws.max_row < 3:

        return

    chart = LineChart()

    chart.title = "Monthly Merchandise Revenue"

    chart.y_axis.title = "Revenue (USD)"

    chart.x_axis.title = "Month"

    data = Reference(
        ws,
        min_col=2,
        min_row=1,
        max_row=ws.max_row
    )

    categories = Reference(
        ws,
        min_col=1,
        min_row=2,
        max_row=ws.max_row
    )

    chart.add_data(
        data,
        titles_from_data=True
    )

    chart.set_categories(categories)

    chart.height = 10

    chart.width = 22

    ws.add_chart(chart, "I2")


# creating the product revenue chart
def add_product_chart(ws):

    if ws.max_row < 2:

        return

    chart = BarChart()

    chart.type = "bar"

    chart.title = "Top 10 Product Categories"

    chart.x_axis.title = "Revenue (USD)"

    chart.y_axis.title = "Product Category"

    last_row = min(11, ws.max_row)

    data = Reference(
        ws,
        min_col=2,
        min_row=1,
        max_row=last_row
    )

    categories = Reference(
        ws,
        min_col=1,
        min_row=2,
        max_row=last_row
    )

    chart.add_data(
        data,
        titles_from_data=True
    )

    chart.set_categories(categories)

    chart.height = 12

    chart.width = 24

    ws.add_chart(chart, "H2")


# generating the complete excel business report
def generate_excel_report():

    # loading the sales data
    df = load_sales_data()

    if df.empty:

        raise ValueError("No sales data is available.")

    # running the customer intelligence analysis
    rfm, customer_summary = run_customer_analysis()

    # running the delivery intelligence analysis
    orders, logistics_kpis, states, monthly_delivery, categories = (
        run_delivery_analysis()
    )

    # generating the business reports
    executive = create_executive_summary(
        df,
        rfm,
        logistics_kpis
    )

    monthly = create_monthly_revenue(df)

    products = create_product_performance(df)

    regions = create_regional_revenue(df)

    # creating the excel file in memory
    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        # creating the individual excel worksheets
        reports = {

            "Executive Summary": executive,

            "Monthly Revenue": monthly,

            "Product Performance": products,

            "Regional Revenue": regions,

            "Customer Segments": customer_summary,

            "Delivery Performance": states,

            "Monthly Logistics": monthly_delivery,

            "Shipping Analysis": categories

        }

        # exporting each report into its own worksheet
        for sheet_name, report in reports.items():

            report.to_excel(
                writer,
                sheet_name=sheet_name,
                index=False
            )

            worksheet = writer.sheets[sheet_name]

            format_worksheet(worksheet)

        # formatting the executive summary
        format_executive_summary(
            writer.sheets["Executive Summary"]
        )

        # adding charts to the excel workbook
        add_revenue_chart(
            writer.sheets["Monthly Revenue"]
        )

        add_product_chart(
            writer.sheets["Product Performance"]
        )

    # returning the completed excel report
    output.seek(0)

    return output.getvalue()


# testing the report generator in the terminal
if __name__ == "__main__":

    # generating the excel report
    report = generate_excel_report()

    # creating the reports folder
    reports_folder = BASE_DIR / "reports"

    reports_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    # saving the excel workbook
    report_path = (
        reports_folder
        / "Business_Intelligence_Report.xlsx"
    )

    report_path.write_bytes(report)

    print("\nBUSINESS INTELLIGENCE REPORT")

    print("\nExcel report generated successfully.")

    print(f"\nReport location: {report_path}")

    print(f"\nFile size: {len(report):,} bytes")
