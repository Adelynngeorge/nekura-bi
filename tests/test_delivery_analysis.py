
# importing the libraries needed for delivery analysis testing
import pandas as pd
import pytest

from src.delivery_analysis import (
    load_delivery_data,
    calculate_delivery_metrics,
    calculate_logistics_kpis,
    analyze_states,
    analyze_monthly_delivery,
    analyze_shipping_categories
)


# loading the delivery data for testing
@pytest.fixture(scope="module")
def delivery_data():

    return load_delivery_data()


# calculating the order level delivery metrics
@pytest.fixture(scope="module")
def delivery_orders(delivery_data):

    return calculate_delivery_metrics(delivery_data)


# calculating the logistics performance indicators
@pytest.fixture(scope="module")
def logistics_kpis(delivery_orders):

    return calculate_logistics_kpis(delivery_orders)


# creating the regional delivery summary
@pytest.fixture(scope="module")
def state_summary(delivery_orders):

    return analyze_states(delivery_orders)


# creating the monthly delivery summary
@pytest.fixture(scope="module")
def monthly_summary(delivery_orders):

    return analyze_monthly_delivery(delivery_orders)


# creating the shipping category summary
@pytest.fixture(scope="module")
def shipping_summary(delivery_data):

    return analyze_shipping_categories(delivery_data)


# checking if delivery data was loaded successfully
def test_delivery_data_not_empty(delivery_data):

    assert not delivery_data.empty


# checking the total number of sales records
def test_delivery_record_count(delivery_data):

    assert len(delivery_data) == 110197


# checking if delivery metrics contain data
def test_delivery_orders_not_empty(delivery_orders):

    assert not delivery_orders.empty


# checking that each order appears only once
def test_unique_delivery_orders(delivery_orders):

    assert delivery_orders["order_id"].is_unique


# checking that valid delivery orders do not exceed total orders
def test_valid_delivery_order_count(delivery_orders):

    assert 0 < len(delivery_orders) <= 96478


# checking that delivery times are not negative
def test_non_negative_delivery_days(delivery_orders):

    assert (delivery_orders["delivery_days"] >= 0).all()


# checking for missing delivery dates
def test_no_missing_delivery_dates(delivery_orders):

    assert delivery_orders["delivered_date"].notna().all()


# checking for missing estimated delivery dates
def test_no_missing_estimated_dates(delivery_orders):

    assert delivery_orders["estimated_date"].notna().all()


# checking for missing purchase dates
def test_no_missing_purchase_dates(delivery_orders):

    assert delivery_orders["purchase_date"].notna().all()


# checking that late delivery flags are valid
def test_valid_late_delivery_flags(delivery_orders):

    assert delivery_orders["is_late"].isin([0, 1]).all()


# checking that on-time delivery flags are valid
def test_valid_on_time_flags(delivery_orders):

    assert delivery_orders["is_on_time"].isin([0, 1]).all()


# checking that every order is either late or on time
def test_delivery_status_consistency(delivery_orders):

    status = (
        delivery_orders["is_late"]
        + delivery_orders["is_on_time"]
    )

    assert (status == 1).all()


# checking that days late cannot be negative
def test_non_negative_days_late(delivery_orders):

    assert (delivery_orders["days_late"] >= 0).all()


# checking that shipping charges cannot be negative
def test_non_negative_shipping_cost(delivery_orders):

    assert (delivery_orders["shipping_cost"] >= 0).all()


# checking the total number of valid delivery orders
def test_total_logistics_orders(
    delivery_orders,
    logistics_kpis
):

    assert (
        logistics_kpis["total_orders"]
        == len(delivery_orders)
    )


# checking the total number of late orders
def test_late_order_count(
    delivery_orders,
    logistics_kpis
):

    assert (
        logistics_kpis["late_orders"]
        == delivery_orders["is_late"].sum()
    )


# checking the total number of on-time orders
def test_on_time_order_count(
    delivery_orders,
    logistics_kpis
):

    assert (
        logistics_kpis["on_time_orders"]
        == delivery_orders["is_on_time"].sum()
    )


# checking that delivery percentages add up to 100
def test_delivery_percentage_total(logistics_kpis):

    total_percentage = (
        logistics_kpis["late_delivery_rate"]
        + logistics_kpis["on_time_delivery_rate"]
    )

    assert total_percentage == pytest.approx(
        100,
        abs=0.01
    )


# checking that the late delivery rate is valid
def test_valid_late_delivery_rate(logistics_kpis):

    assert 0 <= logistics_kpis["late_delivery_rate"] <= 100


# checking that the on-time delivery rate is valid
def test_valid_on_time_delivery_rate(logistics_kpis):

    assert 0 <= logistics_kpis["on_time_delivery_rate"] <= 100


# checking the average delivery time calculation
def test_average_delivery_days(
    delivery_orders,
    logistics_kpis
):

    expected_average = (
        delivery_orders["delivery_days"].mean()
    )

    assert logistics_kpis[
        "average_delivery_days"
    ] == pytest.approx(expected_average)


# checking the average shipping charge calculation
def test_average_shipping_cost(
    delivery_orders,
    logistics_kpis
):

    expected_average = (
        delivery_orders["shipping_cost"].mean()
    )

    assert logistics_kpis[
        "average_shipping_cost"
    ] == pytest.approx(expected_average)


# checking that regional delivery data contains all valid orders
def test_state_order_consistency(
    delivery_orders,
    state_summary
):

    assert (
        state_summary["total_orders"].sum()
        == len(delivery_orders)
    )


# checking that regional late delivery rates are valid
def test_state_late_delivery_rates(state_summary):

    assert state_summary[
        "late_delivery_rate"
    ].between(0, 100).all()


# checking that monthly delivery data contains all valid orders
def test_monthly_order_consistency(
    delivery_orders,
    monthly_summary
):

    assert (
        monthly_summary["total_orders"].sum()
        == len(delivery_orders)
    )


# checking that monthly delivery rates are valid
def test_monthly_delivery_rates(monthly_summary):

    assert monthly_summary[
        "late_delivery_rate"
    ].between(0, 100).all()


# checking that shipping categories contain all sales items
def test_shipping_category_item_count(
    delivery_data,
    shipping_summary
):

    assert (
        shipping_summary["total_items"].sum()
        == len(delivery_data)
    )


# checking total shipping charges across product categories
def test_shipping_category_revenue_consistency(
    delivery_data,
    shipping_summary
):

    expected_shipping = (
        delivery_data["shipping_cost_usd"].sum()
    )

    actual_shipping = (
        shipping_summary["total_shipping_cost"].sum()
    )

    # allowing for rounding across multiple categories
    tolerance = len(shipping_summary) * 0.005 + 0.01

    assert actual_shipping == pytest.approx(
        expected_shipping,
        abs=tolerance
    )


# creating sample orders to test delivery calculations
@pytest.fixture
def sample_delivery_data():

    return pd.DataFrame({

        "order_id": ["A", "A", "B", "C"],

        "customer_state": ["SP", "SP", "RJ", "MG"],

        "order_purchase_timestamp": pd.to_datetime([
            "2018-01-01",
            "2018-01-01",
            "2018-01-01",
            "2018-01-01"
        ]),

        "order_delivered_customer_date": pd.to_datetime([
            "2018-01-05 15:00:00",
            "2018-01-05 15:00:00",
            "2018-01-08 12:00:00",
            "2018-01-03 10:00:00"
        ]),

        "order_estimated_delivery_date": pd.to_datetime([
            "2018-01-05",
            "2018-01-05",
            "2018-01-05",
            "2018-01-05"
        ]),

        "price_usd": [20.0, 30.0, 40.0, 50.0],

        "shipping_cost_usd": [5.0, 3.0, 6.0, 4.0]

    })


# checking that multiple items are grouped into one order
def test_multiple_items_per_order(sample_delivery_data):

    result = calculate_delivery_metrics(
        sample_delivery_data
    )

    assert len(result) == 3


# checking that deliveries on the estimated date are on time
def test_same_day_delivery_is_on_time(sample_delivery_data):

    result = calculate_delivery_metrics(
        sample_delivery_data
    )

    order = result.loc[
        result["order_id"] == "A"
    ].iloc[0]

    assert order["is_on_time"] == 1

    assert order["is_late"] == 0

    assert order["delay_days"] == 0


# checking that late deliveries are identified correctly
def test_late_delivery_calculation(sample_delivery_data):

    result = calculate_delivery_metrics(
        sample_delivery_data
    )

    order = result.loc[
        result["order_id"] == "B"
    ].iloc[0]

    assert order["is_late"] == 1

    assert order["days_late"] == 3


# checking that early deliveries are identified correctly
def test_early_delivery_calculation(sample_delivery_data):

    result = calculate_delivery_metrics(
        sample_delivery_data
    )

    order = result.loc[
        result["order_id"] == "C"
    ].iloc[0]

    assert order["is_on_time"] == 1

    assert order["days_late"] == 0


# checking that shipping charges are grouped correctly
def test_order_shipping_total(sample_delivery_data):

    result = calculate_delivery_metrics(
        sample_delivery_data
    )

    order = result.loc[
        result["order_id"] == "A"
    ].iloc[0]

    assert order["shipping_cost"] == pytest.approx(8.0)

    assert order["revenue"] == pytest.approx(50.0)


# checking the late delivery rate using sample data
def test_sample_late_delivery_rate(sample_delivery_data):

    orders = calculate_delivery_metrics(
        sample_delivery_data
    )

    kpis = calculate_logistics_kpis(orders)

    assert kpis["late_delivery_rate"] == pytest.approx(
        100 / 3
    )


# checking that empty delivery data is rejected
def test_empty_logistics_data():

    with pytest.raises(ValueError):

        calculate_logistics_kpis(pd.DataFrame())
