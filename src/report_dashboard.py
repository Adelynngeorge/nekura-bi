
# importing the libraries needed for business reporting
import streamlit as st
from datetime import datetime

from src.report_generator import generate_excel_report


# creating the business reporting dashboard
def render_report_dashboard():

    st.header("Business Intelligence Reports")

    st.markdown(
        "Generate and download comprehensive Excel reports "
        "containing business performance metrics, customer "
        "insights, and operational analytics."
    )

    st.caption(
        "Reports use the full historical database independently "
        "of the dashboard filters."
    )

    st.divider()

    # displaying the report overview
    col1, col2, col3 = st.columns(3)

    col1.metric("Report Format", "Excel")

    col2.metric("Worksheets", "8")

    col3.metric("Currency", "USD")

    st.divider()

    # displaying the contents of the business report
    st.subheader("Report Contents")

    report_sections = [

        (
            "Executive Summary",
            "Key business metrics and overall performance."
        ),

        (
            "Monthly Revenue",
            "Historical revenue trends and monthly growth."
        ),

        (
            "Product Performance",
            "Product category revenue and sales performance."
        ),

        (
            "Regional Revenue",
            "Revenue performance across customer states."
        ),

        (
            "Customer Segments",
            "RFM customer segmentation and spending behavior."
        ),

        (
            "Delivery Performance",
            "Regional delivery times and late delivery rates."
        ),

        (
            "Monthly Logistics",
            "Historical delivery and logistics trends."
        ),

        (
            "Shipping Analysis",
            "Shipping charges across product categories."
        )

    ]

    for title, description in report_sections:

        with st.container(border=True):

            st.markdown(f"**{title}**")

            st.caption(description)

    st.divider()

    # creating the report generation section
    st.subheader("Generate Business Report")

    st.markdown(
        "Create a formatted Excel workbook with business "
        "metrics, analytical tables, and charts."
    )

    # generating the excel report when the button is clicked
    if st.button(
        "Generate Excel Report",
        type="primary",
        key="generate_business_report"
    ):

        with st.spinner("Generating your business report..."):

            try:

                report_bytes = generate_excel_report()

                report_date = datetime.now().strftime(
                    "%Y_%m_%d"
                )

                st.session_state["business_report"] = (
                    report_bytes
                )

                st.session_state["business_report_name"] = (
                    f"Nekura_BI_Report_{report_date}.xlsx"
                )

            except Exception:

                st.session_state.pop(
                    "business_report", None
                )

                st.session_state.pop(
                    "business_report_name", None
                )

                st.error(
                    "Unable to generate the business report. "
                    "Please check the database and try again."
                )

    # allowing users to download the generated report
    if "business_report" in st.session_state:

        st.success(
            "Your business report is ready to download."
        )

        st.download_button(

            label="Download Excel Report",

            data=st.session_state["business_report"],

            file_name=st.session_state[
                "business_report_name"
            ],

            mime=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),

            key="download_business_report"

        )

        report_size = len(
            st.session_state["business_report"]
        ) / 1024

        st.caption(
            f"Report size: {report_size:,.2f} KB"
        )

    st.divider()

    # explaining the limitations of the report
    with st.expander("Report Methodology and Limitations"):

        st.markdown("""

        - Reports are based on historical delivered orders.
        - Merchandise revenue excludes shipping charges.
        - USD values use an assumed conversion rate of
          0.20 USD per BRL.
        - Customer segments are based on RFM analysis.
        - Delivery metrics use orders with valid delivery dates.
        - Shipping charges do not represent actual logistics costs.
        - Reports are intended for business intelligence analysis.

        """)

    st.caption(
        "Nekura BI | Turning data into decisions."
    )
