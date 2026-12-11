
# importing the libraries needed for excel report testing
import pytest
import pandas as pd

from io import BytesIO
from openpyxl import load_workbook

from src.report_generator import generate_excel_report


# defining the expected worksheets in the business report
EXPECTED_SHEETS = [

    "Executive Summary",
    "Monthly Revenue",
    "Product Performance",
    "Regional Revenue",
    "Customer Segments",
    "Delivery Performance",
    "Monthly Logistics",
    "Shipping Analysis"

]


# generating the excel report once for all tests
@pytest.fixture(scope="module")
def report_bytes():

    return generate_excel_report()


# loading the generated excel workbook
@pytest.fixture(scope="module")
def workbook(report_bytes):

    wb = load_workbook(
        BytesIO(report_bytes)
    )

    yield wb

    wb.close()


# checking if the report was generated successfully
def test_report_generated(report_bytes):

    assert report_bytes is not None


# checking if the report returns downloadable bytes
def test_report_bytes_type(report_bytes):

    assert isinstance(report_bytes, bytes)


# checking if the generated report contains data
def test_report_not_empty(report_bytes):

    assert len(report_bytes) > 0


# checking if the report is a valid excel file
def test_valid_excel_workbook(workbook):

    assert workbook is not None


# checking the total number of worksheets
def test_total_worksheets(workbook):

    assert len(workbook.sheetnames) == 8


# checking if all expected worksheets exist
def test_expected_worksheets(workbook):

    assert set(EXPECTED_SHEETS).issubset(
        workbook.sheetnames
    )


# checking the worksheet order
def test_worksheet_order(workbook):

    assert workbook.sheetnames == EXPECTED_SHEETS


# checking that every worksheet contains data
@pytest.mark.parametrize("sheet_name", EXPECTED_SHEETS)
def test_worksheet_not_empty(workbook, sheet_name):

    sheet = workbook[sheet_name]

    assert sheet.max_row > 1

    assert sheet.max_column > 1


# checking the executive summary column headers
def test_executive_summary_headers(workbook):

    sheet = workbook["Executive Summary"]

    assert sheet["A1"].value == "Metric"

    assert sheet["B1"].value == "Value"


# checking that the executive summary contains metrics
def test_executive_summary_metrics(workbook):

    sheet = workbook["Executive Summary"]

    assert sheet.max_row >= 15


# checking that the monthly revenue sheet contains revenue
def test_monthly_revenue_column(report_bytes):

    df = pd.read_excel(

        BytesIO(report_bytes),

        sheet_name="Monthly Revenue"

    )

    assert "revenue_usd" in df.columns


# checking the total monthly merchandise revenue
def test_monthly_revenue_total(report_bytes):

    df = pd.read_excel(

        BytesIO(report_bytes),

        sheet_name="Monthly Revenue"

    )

    tolerance = len(df) * 0.005 + 0.01

    assert df["revenue_usd"].sum() == pytest.approx(

        2644299.62,

        abs=tolerance

    )


# checking the total product merchandise revenue
def test_product_revenue_total(report_bytes):

    df = pd.read_excel(

        BytesIO(report_bytes),

        sheet_name="Product Performance"

    )

    tolerance = len(df) * 0.005 + 0.01

    assert df["revenue_usd"].sum() == pytest.approx(

        2644299.62,

        abs=tolerance

    )


# checking the total regional merchandise revenue
def test_regional_revenue_total(report_bytes):

    df = pd.read_excel(

        BytesIO(report_bytes),

        sheet_name="Regional Revenue"

    )

    tolerance = len(df) * 0.005 + 0.01

    assert df["revenue_usd"].sum() == pytest.approx(

        2644299.62,

        abs=tolerance

    )


# checking the total number of customers in the report
def test_customer_segment_total(report_bytes):

    df = pd.read_excel(

        BytesIO(report_bytes),

        sheet_name="Customer Segments"

    )

    assert df["total_customers"].sum() == 93358


# checking the customer segment revenue
def test_customer_segment_revenue(report_bytes):

    df = pd.read_excel(

        BytesIO(report_bytes),

        sheet_name="Customer Segments"

    )

    tolerance = len(df) * 0.005 + 0.01

    assert df["total_revenue"].sum() == pytest.approx(

        2644299.62,

        abs=tolerance

    )


# checking that the delivery performance sheet has data
def test_delivery_performance_data(report_bytes):

    df = pd.read_excel(

        BytesIO(report_bytes),

        sheet_name="Delivery Performance"

    )

    assert not df.empty

    assert "late_delivery_rate" in df.columns


# checking that the delivery percentages are valid
def test_delivery_rate_range(report_bytes):

    df = pd.read_excel(

        BytesIO(report_bytes),

        sheet_name="Delivery Performance"

    )

    assert df["late_delivery_rate"].between(
        0, 100
    ).all()


# checking that the monthly logistics sheet has data
def test_monthly_logistics_data(report_bytes):

    df = pd.read_excel(

        BytesIO(report_bytes),

        sheet_name="Monthly Logistics"

    )

    assert not df.empty


# checking the total shipping charges
def test_shipping_analysis_total(report_bytes):

    df = pd.read_excel(

        BytesIO(report_bytes),

        sheet_name="Shipping Analysis"

    )

    tolerance = len(df) * 0.005 + 0.01

    assert df["total_shipping_cost"].sum() == pytest.approx(

        439655.13,

        abs=tolerance

    )


# checking if the monthly revenue chart exists
def test_monthly_revenue_chart(workbook):

    sheet = workbook["Monthly Revenue"]

    assert len(sheet._charts) >= 1


# checking if the product performance chart exists
def test_product_performance_chart(workbook):

    sheet = workbook["Product Performance"]

    assert len(sheet._charts) >= 1


# checking that worksheet headers are frozen
@pytest.mark.parametrize("sheet_name", EXPECTED_SHEETS)
def test_frozen_headers(workbook, sheet_name):

    sheet = workbook[sheet_name]

    assert sheet.freeze_panes == "A2"


# checking that worksheet headers have formatting
@pytest.mark.parametrize("sheet_name", EXPECTED_SHEETS)
def test_header_formatting(workbook, sheet_name):

    sheet = workbook[sheet_name]

    assert sheet["A1"].font.bold is True


# checking if the report can be saved and reopened
def test_report_download(report_bytes, tmp_path):

    report_path = tmp_path / "Nekura_BI_Report.xlsx"

    report_path.write_bytes(report_bytes)

    assert report_path.exists()

    assert report_path.stat().st_size > 0

    downloaded_workbook = load_workbook(report_path)

    try:

        assert len(downloaded_workbook.sheetnames) == 8

    finally:

        downloaded_workbook.close()
