
# importing the libraries needed for customer analysis testing
import pandas as pd
import pytest

from src.customer_analysis import (
    load_customer_data,
    calculate_rfm,
    segment_customer,
    summarize_segments
)


# loading the customer data once for all tests
@pytest.fixture(scope="module")
def customer_data():

    return load_customer_data()


# calculating the rfm scores for testing
@pytest.fixture(scope="module")
def rfm_data(customer_data):

    return calculate_rfm(customer_data)


# creating the customer segment summary
@pytest.fixture(scope="module")
def segment_summary(rfm_data):

    return summarize_segments(rfm_data)


# checking if customer data was loaded successfully
def test_customer_data_not_empty(customer_data):

    assert not customer_data.empty


# checking the total number of unique customers
def test_total_unique_customers(customer_data):

    assert (
        customer_data["customer_unique_id"].nunique()
        == 93358
    )


# checking if the rfm calculation returns data
def test_rfm_data_not_empty(rfm_data):

    assert not rfm_data.empty


# checking if each customer has only one rfm record
def test_unique_rfm_customers(rfm_data):

    assert rfm_data["customer_unique_id"].is_unique


# checking the total number of rfm records
def test_rfm_customer_count(rfm_data):

    assert len(rfm_data) == 93358


# checking if all required rfm columns exist
def test_required_rfm_columns(rfm_data):

    required_columns = {

        "customer_unique_id",
        "recency",
        "frequency",
        "monetary",
        "r_score",
        "f_score",
        "m_score",
        "rfm_score",
        "customer_segment"

    }

    assert required_columns.issubset(
        rfm_data.columns
    )


# checking if recency values are valid
def test_valid_recency(rfm_data):

    assert (rfm_data["recency"] >= 1).all()


# checking if purchase frequency is valid
def test_valid_frequency(rfm_data):

    assert (rfm_data["frequency"] >= 1).all()


# checking if customer spending is valid
def test_valid_monetary(rfm_data):

    assert (rfm_data["monetary"] >= 0).all()


# checking if recency scores are between 1 and 5
def test_recency_score_range(rfm_data):

    assert rfm_data["r_score"].between(1, 5).all()


# checking if frequency scores are between 1 and 5
def test_frequency_score_range(rfm_data):

    assert rfm_data["f_score"].between(1, 5).all()


# checking if monetary scores are between 1 and 5
def test_monetary_score_range(rfm_data):

    assert rfm_data["m_score"].between(1, 5).all()


# checking if the combined rfm score is valid
def test_total_rfm_score_range(rfm_data):

    assert rfm_data["rfm_score"].between(3, 15).all()


# checking if the combined score was calculated correctly
def test_rfm_score_calculation(rfm_data):

    expected_score = (
        rfm_data["r_score"]
        + rfm_data["f_score"]
        + rfm_data["m_score"]
    )

    assert (
        rfm_data["rfm_score"] == expected_score
    ).all()


# checking if every customer has a segment
def test_no_missing_customer_segments(rfm_data):

    assert rfm_data["customer_segment"].notna().all()


# checking if all customer segments are recognized
def test_valid_customer_segments(rfm_data):

    valid_segments = {

        "Champions",
        "Loyal Customers",
        "Potential Loyalists",
        "New Customers",
        "At-Risk Customers",
        "Lost Customers",
        "Regular Customers"

    }

    actual_segments = set(
        rfm_data["customer_segment"].unique()
    )

    assert actual_segments.issubset(valid_segments)


# checking if champions are classified correctly
def test_champion_customer():

    customer = pd.Series({

        "r_score": 5,
        "f_score": 5,
        "m_score": 5

    })

    assert segment_customer(customer) == "Champions"


# checking if loyal customers are classified correctly
def test_loyal_customer():

    customer = pd.Series({

        "r_score": 3,
        "f_score": 4,
        "m_score": 3

    })

    assert (
        segment_customer(customer)
        == "Loyal Customers"
    )


# checking if new customers are classified correctly
def test_new_customer():

    customer = pd.Series({

        "r_score": 5,
        "f_score": 1,
        "m_score": 2

    })

    assert (
        segment_customer(customer)
        == "New Customers"
    )


# checking if at-risk customers are classified correctly
def test_at_risk_customer():

    customer = pd.Series({

        "r_score": 1,
        "f_score": 4,
        "m_score": 5

    })

    assert (
        segment_customer(customer)
        == "At-Risk Customers"
    )


# checking if lost customers are classified correctly
def test_lost_customer():

    customer = pd.Series({

        "r_score": 1,
        "f_score": 1,
        "m_score": 1

    })

    assert (
        segment_customer(customer)
        == "Lost Customers"
    )


# checking if potential loyalists are classified correctly
def test_potential_loyalist():

    customer = pd.Series({

        "r_score": 4,
        "f_score": 1,
        "m_score": 4

    })

    assert (
        segment_customer(customer)
        == "Potential Loyalists"
    )


# checking if regular customers are classified correctly
def test_regular_customer():

    customer = pd.Series({

        "r_score": 2,
        "f_score": 1,
        "m_score": 2

    })

    assert (
        segment_customer(customer)
        == "Regular Customers"
    )


# checking if the segment summary contains every customer
def test_segment_customer_total(segment_summary):

    assert (
        segment_summary["total_customers"].sum()
        == 93358
    )


# checking if customer revenue matches merchandise revenue
def test_customer_revenue_total(rfm_data):

    total_revenue = rfm_data["monetary"].sum()

    assert total_revenue == pytest.approx(
        2644299.62,
        abs=0.01
    )


# checking if segment revenue matches total customer revenue
def test_segment_revenue_consistency(
    rfm_data,
    segment_summary
):

    total_revenue = rfm_data["monetary"].sum()

    segment_revenue = (
        segment_summary["total_revenue"].sum()
    )

    assert segment_revenue == pytest.approx(
        total_revenue,
        abs=0.05
    )


# checking if customer percentages add up to 100
def test_customer_percentage_total(segment_summary):

    total_percentage = (
        segment_summary["customer_percentage"].sum()
    )

    assert total_percentage == pytest.approx(
        100,
        abs=0.05
    )


# checking if revenue percentages add up to 100
def test_revenue_percentage_total(segment_summary):

    total_percentage = (
        segment_summary["revenue_percentage"].sum()
    )

    assert total_percentage == pytest.approx(
        100,
        abs=0.05
    )


# checking that empty customer data is rejected
def test_empty_customer_data():

    empty_data = pd.DataFrame()

    with pytest.raises(ValueError):

        calculate_rfm(empty_data)


# checking that multiple items in one order are not
# counted as multiple purchases
def test_frequency_counts_unique_orders():

    sample_data = pd.DataFrame({

        "customer_unique_id": ["A", "A", "A"],
        "order_id": ["101", "101", "102"],
        "order_purchase_timestamp": pd.to_datetime([
            "2018-01-01",
            "2018-01-01",
            "2018-01-05"
        ]),
        "price_usd": [10.0, 20.0, 30.0]

    })

    result = calculate_rfm(sample_data)

    assert result.iloc[0]["frequency"] == 2

    assert result.iloc[0]["monetary"] == pytest.approx(60.0)

    assert result.iloc[0]["recency"] == 1
