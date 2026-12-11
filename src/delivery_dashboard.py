
# importing the libraries needed for the delivery dashboard
import streamlit as st
import pandas as pd
import plotly.express as px

from src.delivery_analysis import run_delivery_analysis


# loading and caching the delivery analysis
@st.cache_data
def load_delivery_analysis():

    return run_delivery_analysis()


# creating the delivery and logistics dashboard
def render_delivery_dashboard():

    st.header("Delivery & Logistics Intelligence")

    st.markdown(
        "Analyze delivery performance, shipping charges "
        "and operational improvement opportunities."
    )

    st.caption(
        "This analysis uses the full historical database "
        "independently of the dashboard filters."
    )

    # loading the logistics data
    with st.spinner("Analyzing logistics performance..."):

        orders, kpis, states, monthly, categories = (
            load_delivery_analysis()
        )

    # creating the first row of logistics metrics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Valid Deliveries",
        f"{kpis['total_orders']:,}"
    )

    col2.metric(
        "Average Delivery Time",
        f"{kpis['average_delivery_days']:.2f} days"
    )

    col3.metric(
        "On-Time Delivery Rate",
        f"{kpis['on_time_delivery_rate']:.2f}%"
    )

    col4.metric(
        "Late Delivery Rate",
        f"{kpis['late_delivery_rate']:.2f}%"
    )

    # creating the second row of logistics metrics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Shipping Charges",
        f"${kpis['total_shipping_cost']:,.2f}"
    )

    col2.metric(
        "Average Shipping Charge",
        f"${kpis['average_shipping_cost']:,.2f}"
    )

    col3.metric(
        "Late Orders",
        f"{kpis['late_orders']:,}"
    )

    col4.metric(
        "Average Delay",
        f"{kpis['average_delay_days']:.2f} days"
    )

    st.caption(
        "Delivery metrics exclude orders with invalid or "
        "missing delivery dates. Shipping values represent "
        "recorded freight charges, not actual company expenses."
    )

    st.divider()


    # explaining how the delivery metrics are calculated
    with st.expander("Understanding Logistics Metrics"):

        st.markdown("""
        **Average Delivery Time:** The average time between
        order purchase and customer delivery.

        **On-Time Delivery Rate:** The percentage of orders
        delivered on or before the estimated delivery date.

        **Late Delivery Rate:** The percentage of orders
        delivered after the estimated delivery date.

        **Average Shipping Charge:** The average recorded
        freight charge per valid order.

        **Average Delay:** The average number of calendar
        days late among delayed orders.
        """)


    # analyzing monthly delivery trends
    st.subheader("Monthly Delivery Performance")

    fig = px.line(
        monthly,
        x="year_month",
        y="average_delivery_days",
        markers=True,
        labels={
            "year_month": "Purchase Month",
            "average_delivery_days": "Average Delivery Days"
        }
    )

    fig.update_layout(
        hovermode="x unified"
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="monthly_delivery_time"
    , theme=None)


    # analyzing monthly on-time and late delivery rates
    st.subheader("Monthly Delivery Reliability")

    fig = px.line(
        monthly,
        x="year_month",
        y=[
            "on_time_delivery_rate",
            "late_delivery_rate"
        ],
        markers=True,
        labels={
            "year_month": "Purchase Month",
            "value": "Delivery Rate (%)",
            "variable": "Delivery Status"
        }
    )

    fig.for_each_trace(
        lambda trace: trace.update(
            name=trace.name.replace("_", " ").title()
        )
    )

    fig.update_layout(
        hovermode="x unified",
        yaxis_ticksuffix="%"
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="monthly_delivery_reliability"
    , theme=None)


    # creating charts for regional delivery performance
    st.subheader("Regional Delivery Performance")

    # excluding states with very small order volumes
    minimum_orders = st.slider(
        "Minimum Orders per State",
        min_value=1,
        max_value=500,
        value=100,
        step=1
    )

    filtered_states = states[
        states["total_orders"] >= minimum_orders
    ]

    if filtered_states.empty:

        st.warning(
            "No states match the selected order threshold."
        )

    else:

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("**Late Delivery Rate by State**")

            fig = px.bar(
                filtered_states.nlargest(
                    10,
                    "late_delivery_rate"
                ).sort_values("late_delivery_rate"),
                x="late_delivery_rate",
                y="customer_state",
                orientation="h",
                color="late_delivery_rate",
                color_continuous_scale="Reds",
                hover_data=["total_orders"],
                labels={
                    "late_delivery_rate": "Late Delivery Rate (%)",
                    "customer_state": "Customer State",
                    "total_orders": "Total Orders"
                }
            )

            fig.update_layout(
                xaxis_ticksuffix="%",
                coloraxis_showscale=False
            )

            st.plotly_chart(
                fig,
                width="stretch",
                key="late_delivery_states"
            , theme=None)

        with col2:

            st.markdown("**Average Delivery Time by State**")

            fig = px.bar(
                filtered_states.nlargest(
                    10,
                    "average_delivery_days"
                ).sort_values("average_delivery_days"),
                x="average_delivery_days",
                y="customer_state",
                orientation="h",
                color="average_delivery_days",
                color_continuous_scale="Blues",
                hover_data=["total_orders"],
                labels={
                    "average_delivery_days": "Delivery Days",
                    "customer_state": "Customer State",
                    "total_orders": "Total Orders"
                }
            )

            fig.update_layout(
                coloraxis_showscale=False
            )

            st.plotly_chart(
                fig,
                width="stretch",
                key="average_delivery_states"
            , theme=None)


    # analyzing shipping charges across product categories
    st.subheader("Shipping Charges by Product Category")

    top_categories = categories.nlargest(
        10,
        "total_shipping_cost"
    ).sort_values("total_shipping_cost")

    fig = px.bar(
        top_categories,
        x="total_shipping_cost",
        y="product_category_name_english",
        orientation="h",
        color="total_shipping_cost",
        color_continuous_scale="Teal",
        labels={
            "total_shipping_cost": "Shipping Charges (USD)",
            "product_category_name_english": "Product Category"
        }
    )

    fig.update_layout(
        xaxis_tickprefix="$",
        coloraxis_showscale=False
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="category_shipping_charges"
    , theme=None)

    st.caption(
        "Category shipping analysis includes all delivered "
        "sales items, including orders missing delivery dates."
    )


    # analyzing the relationship between shipping and delivery time
    st.subheader("Shipping Charges vs. Delivery Time")

    # selecting a sample to improve dashboard performance
    sample = orders.sample(
        n=min(5000, len(orders)),
        random_state=42
    ).copy()

    # creating readable delivery status labels
    sample["delivery_status"] = sample["is_late"].map({
        0: "On Time",
        1: "Late"
    })

    fig = px.scatter(
        sample,
        x="shipping_cost",
        y="delivery_days",
        color="delivery_status",
        opacity=0.6,
        hover_data=["customer_state"],
        labels={
            "shipping_cost": "Shipping Charge (USD)",
            "delivery_days": "Delivery Days",
            "delivery_status": "Delivery Status",
            "customer_state": "Customer State"
        },
        color_discrete_map={
            "On Time": "#16A34A",
            "Late": "#DC2626"
        }
    )

    fig.update_layout(
        xaxis_tickprefix="$"
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="shipping_delivery_relationship"
    , theme=None)

    st.caption(
        "This chart displays up to 5,000 sampled orders. "
        "A relationship between shipping charges and delivery "
        "time does not establish causation."
    )


    # displaying the regional performance table
    st.subheader("Delivery Performance by State")

    st.dataframe(
        filtered_states,
        width="stretch",
        hide_index=True
    )


    # displaying monthly performance results
    with st.expander("Monthly Delivery Performance Data"):

        st.dataframe(
            monthly,
            width="stretch",
            hide_index=True
        )


    # displaying shipping performance results
    with st.expander("Product Category Shipping Data"):

        st.dataframe(
            categories,
            width="stretch",
            hide_index=True
        )


    # generating insights using actual logistics data
    st.divider()

    st.subheader("Key Operational Insights")

    if not filtered_states.empty:

        highest_late_state = filtered_states.loc[
            filtered_states["late_delivery_rate"].idxmax()
        ]

        slowest_state = filtered_states.loc[
            filtered_states["average_delivery_days"].idxmax()
        ]

        st.markdown(
            f"**Highest Late Delivery Rate:** "
            f"{highest_late_state['customer_state']} "
            f"has a late delivery rate of "
            f"{highest_late_state['late_delivery_rate']:.2f}% "
            f"across "
            f"{highest_late_state['total_orders']:,.0f} orders."
        )

        st.markdown(
            f"**Slowest Delivery Region:** "
            f"{slowest_state['customer_state']} "
            f"has an average delivery time of "
            f"{slowest_state['average_delivery_days']:.2f} days."
        )

    # identifying the month with the highest late delivery rate
    worst_month = monthly.loc[
        monthly["late_delivery_rate"].idxmax()
    ]

    st.markdown(
        f"**Highest Monthly Late Delivery Rate:** "
        f"{worst_month['year_month']} recorded a rate of "
        f"{worst_month['late_delivery_rate']:.2f}% "
        f"across {worst_month['total_orders']:,.0f} orders."
    )

    # identifying the category with the highest shipping charges
    highest_shipping_category = categories.loc[
        categories["total_shipping_cost"].idxmax()
    ]

    st.markdown(
        f"**Highest Shipping Charge Category:** "
        f"{highest_shipping_category['product_category_name_english']} "
        f"generated "
        f"${highest_shipping_category['total_shipping_cost']:,.2f} "
        f"in recorded shipping charges."
    )


    # creating operational improvement recommendations
    st.subheader("Strategic Recommendations")

    recommendations = pd.DataFrame({

        "Business Area": [
            "Regional Delivery",
            "Delivery Reliability",
            "Shipping Efficiency",
            "Demand Planning",
            "Customer Experience"
        ],

        "Recommended Strategy": [
            "Investigate delivery bottlenecks in regions with high late delivery rates.",
            "Monitor estimated delivery dates and evaluate carrier performance.",
            "Review freight pricing, product dimensions and shipping distances.",
            "Use historical order volumes to prepare for high-demand periods.",
            "Test proactive notifications for customers experiencing delivery delays."
        ]
    })

    st.dataframe(
        recommendations,
        width="stretch",
        hide_index=True
    )

    st.caption(
        "These recommendations are proposed strategies "
        "that require further investigation and business testing."
    )


    # allowing users to download logistics reports
    st.divider()

    st.subheader("Download Logistics Reports")

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            label="Download Delivery by State",
            data=states.to_csv(index=False),
            file_name="delivery_by_state.csv",
            mime="text/csv",
            key="download_delivery_states"
        )

        st.download_button(
            label="Download Monthly Delivery Report",
            data=monthly.to_csv(index=False),
            file_name="monthly_delivery.csv",
            mime="text/csv",
            key="download_monthly_delivery"
        )

    with col2:

        st.download_button(
            label="Download Shipping Category Report",
            data=categories.to_csv(index=False),
            file_name="shipping_by_category.csv",
            mime="text/csv",
            key="download_shipping_categories"
        )

        st.download_button(
            label="Download Order-Level Delivery Report",
            data=orders.to_csv(index=False),
            file_name="delivery_orders.csv",
            mime="text/csv",
            key="download_delivery_orders"
        )
