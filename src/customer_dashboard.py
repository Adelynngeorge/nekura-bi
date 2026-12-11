# importing the libraries needed for the customer dashboard
import streamlit as st
import pandas as pd
import plotly.express as px

from src.customer_analysis import run_customer_analysis


# loading and caching the customer analysis results
@st.cache_data
def load_customer_analysis():

    rfm, summary = run_customer_analysis()

    return rfm, summary


# creating the customer intelligence dashboard
def render_customer_dashboard():

    st.header("Customer Intelligence & RFM Analysis")

    st.markdown(
        "Analyze customer purchasing behavior, customer "
        "value and retention opportunities."
    )

    st.caption(
        "This analysis uses the full historical database "
        "independently of the dashboard filters."
    )

    # loading the customer analysis results
    with st.spinner("Analyzing customer behavior..."):

        rfm, summary = load_customer_analysis()

    # checking if customer data is available
    if rfm.empty:

        st.warning("No customer data is available.")

        return

    # calculating the total number of customers
    total_customers = len(rfm)

    # calculating the number of repeat customers
    repeat_customers = (
        rfm["frequency"] > 1
    ).sum()

    # calculating the repeat purchase rate
    repeat_rate = (
        repeat_customers / total_customers * 100
        if total_customers else 0
    )

    # calculating the average customer spending
    average_spending = rfm["monetary"].mean()

    # creating four columns for the customer metrics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Customers",
        f"{total_customers:,}"
    )

    col2.metric(
        "Repeat Customers",
        f"{repeat_customers:,}"
    )

    col3.metric(
        "Repeat Purchase Rate",
        f"{repeat_rate:.2f}%"
    )

    col4.metric(
        "Average Customer Spending",
        f"${average_spending:,.2f}"
    )

    st.divider()


    # explaining the customer segmentation method
    with st.expander("Understanding RFM Analysis"):

        st.markdown("""
        **Recency:** How recently a customer purchased.

        **Frequency:** How many orders a customer placed.

        **Monetary:** How much a customer spent.

        These three metrics help identify different
        customer groups based on purchasing behavior.

        The segments are based on historical business
        rules and are not verified churn predictions.
        """)


    # creating two columns for the customer charts
    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Customer Segment Distribution")

        # creating a donut chart for customer segments
        fig = px.pie(
            summary,
            names="customer_segment",
            values="total_customers",
            hole=0.45
        )

        # displaying the percentage of each segment
        fig.update_traces(
            textinfo="percent"
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="customer_distribution"
        , theme=None)


    with col2:

        st.subheader("Revenue by Customer Segment")

        # creating a bar chart for customer revenue
        fig = px.bar(
            summary.sort_values("total_revenue"),
            x="total_revenue",
            y="customer_segment",
            color="customer_segment",
            orientation="h",
            labels={
                "total_revenue": "Revenue (USD)",
                "customer_segment": "Customer Segment"
            }
        )

        # formatting the revenue chart
        fig.update_layout(
            xaxis_tickprefix="$",
            showlegend=False
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="customer_segment_revenue"
        , theme=None)


    # analyzing the average spending of each customer segment
    st.subheader("Average Spending by Customer Segment")

    fig = px.bar(
        summary.sort_values(
            "average_customer_value",
            ascending=False
        ),
        x="customer_segment",
        y="average_customer_value",
        color="customer_segment",
        labels={
            "customer_segment": "Customer Segment",
            "average_customer_value": "Average Spending (USD)"
        }
    )

    # formatting the spending chart
    fig.update_layout(
        yaxis_tickprefix="$",
        showlegend=False
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="average_customer_spending"
    , theme=None)


    # analyzing customer purchasing behavior
    st.subheader("Customer Purchasing Behavior")

    # selecting a sample to improve chart performance
    sample = rfm.sample(
        n=min(5000, len(rfm)),
        random_state=42
    )

    # creating a scatter plot for customer behavior
    fig = px.scatter(
        sample,
        x="recency",
        y="monetary",
        color="customer_segment",
        hover_data=["frequency"],
        opacity=0.6,
        labels={
            "recency": "Days Since Last Purchase",
            "monetary": "Customer Spending (USD)",
            "customer_segment": "Customer Segment",
            "frequency": "Total Orders"
        }
    )

    # formatting the customer spending axis
    fig.update_layout(
        yaxis_tickprefix="$"
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="customer_behavior"
    , theme=None)

    st.caption(
        "This chart displays a sample of up to "
        "5,000 customers for better performance."
    )


    # displaying the customer segmentation summary
    st.subheader("Customer Segment Performance")

    st.dataframe(
        summary,
        width="stretch",
        hide_index=True,
        column_config={
            "customer_segment": "Customer Segment",

            "total_customers": "Total Customers",

            "total_revenue":
                st.column_config.NumberColumn(
                    "Total Revenue",
                    format="$%.2f"
                ),

            "average_customer_value":
                st.column_config.NumberColumn(
                    "Average Customer Value",
                    format="$%.2f"
                ),

            "average_recency": "Average Recency",

            "average_frequency": "Average Frequency",

            "customer_percentage":
                st.column_config.NumberColumn(
                    "Customer Share",
                    format="%.2f%%"
                ),

            "revenue_percentage":
                st.column_config.NumberColumn(
                    "Revenue Share",
                    format="%.2f%%"
                )
        }
    )


    # creating business insights from customer segments
    st.subheader("Key Customer Insights")

    # finding the segment with the highest revenue
    top_revenue_segment = summary.loc[
        summary["total_revenue"].idxmax()
    ]

    # finding the largest customer segment
    largest_segment = summary.loc[
        summary["total_customers"].idxmax()
    ]

    # finding the segment with the highest average spending
    highest_value_segment = summary.loc[
        summary["average_customer_value"].idxmax()
    ]

    # displaying insights based on actual customer data
    st.markdown(
        f"**Highest Revenue Segment:** "
        f"{top_revenue_segment['customer_segment']} "
        f"generated "
        f"${top_revenue_segment['total_revenue']:,.2f} "
        f"in merchandise revenue."
    )

    st.markdown(
        f"**Largest Customer Segment:** "
        f"{largest_segment['customer_segment']} "
        f"contains "
        f"{largest_segment['total_customers']:,.0f} "
        f"customers."
    )

    st.markdown(
        f"**Highest Average Customer Value:** "
        f"{highest_value_segment['customer_segment']} "
        f"has an average spending of "
        f"${highest_value_segment['average_customer_value']:,.2f}."
    )


    # creating customer retention recommendations
    st.subheader("Customer Retention Strategies")

    strategies = {

        "Champions":
            "Offer exclusive rewards and early product access.",

        "Loyal Customers":
            "Introduce loyalty programs and personalized offers.",

        "Potential Loyalists":
            "Encourage repeat purchases through targeted promotions.",

        "New Customers":
            "Create welcome campaigns and product recommendations.",

        "At-Risk Customers":
            "Test personalized retention and reactivation campaigns.",

        "Lost Customers":
            "Evaluate customer win-back campaigns.",

        "Regular Customers":
            "Encourage repeat purchases through relevant promotions."
    }

    # converting the strategies into a dataframe
    strategy_df = pd.DataFrame(
        list(strategies.items()),
        columns=[
            "Customer Segment",
            "Recommended Strategy"
        ]
    )

    # displaying strategies for the available customer segments
    strategy_df = strategy_df[
        strategy_df["Customer Segment"].isin(
            summary["customer_segment"]
        )
    ]

    st.dataframe(
        strategy_df,
        width="stretch",
        hide_index=True
    )

    st.caption(
        "These recommendations are proposed business "
        "strategies that require further testing."
    )

    st.divider()


    # allowing users to download customer reports
    st.subheader("Download Customer Reports")

    st.markdown(
        "Export customer segmentation results "
        "for further business analysis."
    )

    col1, col2 = st.columns(2)

    with col1:

        # downloading the customer segment summary
        st.download_button(
            label="Download Segment Summary",
            data=summary.to_csv(index=False),
            file_name="customer_segments.csv",
            mime="text/csv",
            key="download_customer_segments"
        )

    with col2:

        # downloading the individual customer rfm scores
        st.download_button(
            label="Download RFM Analysis",
            data=rfm.to_csv(index=False),
            file_name="customer_rfm.csv",
            mime="text/csv",
            key="download_customer_rfm"
        )