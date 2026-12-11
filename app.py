import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3

from pathlib import Path
from contextlib import closing

from src.visualization import render_visualization

from src.customer_dashboard import render_customer_dashboard
from src.delivery_dashboard import render_delivery_dashboard
from src.report_dashboard import render_report_dashboard

from src.styles import (
    apply_custom_styles,
    configure_chart_theme,
    render_header,
    render_footer,
    CHART_COLORS
)


# Page configuration
st.set_page_config(
    page_title="Nekura BI | Business Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Apply dashboard styling
apply_custom_styles()
configure_chart_theme()


# Database configuration
BASE_DIR = Path(__file__).resolve().parent

DB_PATH = (
    BASE_DIR
    / "database"
    / "business_intelligence.db"
)

BRL_TO_USD = 0.20


# Load sales data
@st.cache_data
def load_data():

    with closing(
        sqlite3.connect(
            DB_PATH.as_uri() + "?mode=ro",
            uri=True
        )
    ) as conn:

        df = pd.read_sql_query(
            "SELECT * FROM sales",
            conn
        )

    df["order_purchase_timestamp"] = pd.to_datetime(
        df["order_purchase_timestamp"]
    )

    df["price_usd"] = (
        df["price"] * BRL_TO_USD
    )

    df["freight_value_usd"] = (
        df["freight_value"] * BRL_TO_USD
    )

    return df


# Retrieve sales records
df = load_data()


# Sidebar filters
st.sidebar.title("Nekura BI")

st.sidebar.caption(
    "Business Intelligence Workspace"
)

st.sidebar.divider()

st.sidebar.header("Dashboard Filters")


# Date range
min_date = df["order_purchase_timestamp"].min().date()

max_date = df["order_purchase_timestamp"].max().date()

date_range = st.sidebar.date_input(
    "Purchase Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)


# Product category filter
selected_categories = st.sidebar.multiselect(
    "Product Categories",
    sorted(
        df["product_category_name_english"]
        .dropna()
        .unique()
    ),
    placeholder="All Categories"
)


# Customer state filter
selected_states = st.sidebar.multiselect(
    "Customer States",
    sorted(
        df["customer_state"]
        .dropna()
        .unique()
    ),
    placeholder="All States"
)


# Apply date filters
if len(date_range) == 2:

    df = df[
        (
            df["order_purchase_timestamp"].dt.date
            >= date_range[0]
        )
        &
        (
            df["order_purchase_timestamp"].dt.date
            <= date_range[1]
        )
    ]

else:

    st.sidebar.info(
        "Select a start and end date."
    )


# Apply category filters
if selected_categories:

    df = df[
        df["product_category_name_english"]
        .isin(selected_categories)
    ]


# Apply state filters
if selected_states:

    df = df[
        df["customer_state"]
        .isin(selected_states)
    ]


# Filtered record count
st.sidebar.divider()

st.sidebar.metric(
    "Filtered Sales Records",
    f"{len(df):,}"
)

st.sidebar.caption(
    "Leave categories and states empty "
    "to include all available records."
)


# Main application header
render_header()

st.caption(
    f"Reporting currency: USD | "
    f"Assumed exchange rate: "
    f"{BRL_TO_USD} USD per BRL"
)


# creating the main dashboard navigation tabs
(
    dashboard_tab,
    copilot_tab,
    customer_tab,
    delivery_tab,
    report_tab
) = st.tabs([
    "Executive Dashboard",
    "AI Copilot",
    "Customer Intelligence",
    "Delivery & Logistics",
    "Business Reports"
])


# Executive dashboard
with dashboard_tab:

    st.header("Executive Overview")

    st.caption(
        "Monitor sales performance, customer activity, "
        "and revenue trends across the business."
    )

    if df.empty:

        st.warning(
            "No sales records match your selected filters."
        )

    else:

        # Business performance metrics
        revenue = df["price_usd"].sum()

        orders = df["order_id"].nunique()

        customers = df["customer_unique_id"].nunique()

        aov = revenue / orders if orders else 0


        # KPI cards
        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Merchandise Revenue",
            f"${revenue:,.2f}"
        )

        col2.metric(
            "Total Orders",
            f"{orders:,}"
        )

        col3.metric(
            "Unique Customers",
            f"{customers:,}"
        )

        col4.metric(
            "Average Order Value",
            f"${aov:,.2f}"
        )

        st.divider()


        # Monthly revenue analysis
        st.subheader("Monthly Revenue Trends")

        st.caption(
            "Merchandise revenue performance over time."
        )

        monthly = (
            df.groupby(
                "year_month",
                as_index=False
            )["price_usd"]
            .sum()
            .sort_values("year_month")
        )

        fig = px.line(
            monthly,
            x="year_month",
            y="price_usd",
            markers=True,
            labels={
                "year_month": "Month",
                "price_usd": "Revenue (USD)"
            },
            color_discrete_sequence=[
                CHART_COLORS[0]
            ],
            template="business_intelligence"
        )

        fig.update_traces(
            line=dict(
                width=3,
                color=CHART_COLORS[0]
            ),
            marker=dict(
                size=7,
                color=CHART_COLORS[0]
            ),
            fill="tozeroy",
            fillcolor="rgba(139, 166, 160, 0.12)"
        )

        fig.update_layout(
            yaxis_tickprefix="$",
            hovermode="x unified",
            height=400,
            showlegend=False
        )

        st.plotly_chart(
            fig,
            width="stretch",
            theme=None,
            key="monthly_revenue"
        )


        # Product category analysis
        st.subheader("Top 10 Product Categories")

        st.caption(
            "Highest-performing product categories "
            "based on merchandise revenue."
        )

        categories = (
            df.groupby(
                "product_category_name_english",
                as_index=False
            )["price_usd"]
            .sum()
            .nlargest(10, "price_usd")
            .sort_values("price_usd")
        )

        fig = px.bar(
            categories,
            x="price_usd",
            y="product_category_name_english",
            orientation="h",
            color="product_category_name_english",
            color_discrete_sequence=CHART_COLORS,
            labels={
                "price_usd": "Revenue (USD)",
                "product_category_name_english": "Category"
            },
            template="business_intelligence"
        )

        fig.update_traces(
            marker_line_width=0
        )

        fig.update_layout(
            xaxis_tickprefix="$",
            showlegend=False,
            height=450,
            yaxis_title=None
        )

        st.plotly_chart(
            fig,
            width="stretch",
            theme=None,
            key="category_revenue"
        )


        # Geographic revenue analysis
        st.subheader("Revenue by Customer State")

        st.caption(
            "Revenue distribution across the "
            "ten highest-performing customer states."
        )

        states = (
            df.groupby(
                "customer_state",
                as_index=False
            )["price_usd"]
            .sum()
            .nlargest(10, "price_usd")
            .sort_values(
                "price_usd",
                ascending=False
            )
        )

        fig = px.bar(
            states,
            x="customer_state",
            y="price_usd",
            color="customer_state",
            color_discrete_sequence=CHART_COLORS,
            labels={
                "customer_state": "State",
                "price_usd": "Revenue (USD)"
            },
            template="business_intelligence"
        )

        fig.update_traces(
            marker_line_width=0
        )

        fig.update_layout(
            yaxis_tickprefix="$",
            showlegend=False,
            height=400
        )

        st.plotly_chart(
            fig,
            width="stretch",
            theme=None,
            key="state_revenue"
        )


# AI business intelligence assistant
with copilot_tab:

    st.header("AI Business Intelligence Assistant")

    st.markdown(
        "Ask questions about your business data "
        "and receive analytical insights, SQL results, "
        "and visualizations."
    )

    st.caption(
        "The assistant queries the full database "
        "independently of the dashboard filters. "
        "Query results may be sent to Gemini "
        "to generate business insights."
    )


    # Example business questions
    with st.expander("Example Business Questions"):

        st.markdown("""
        - What are the top 5 product categories by revenue in USD?
        - Show monthly merchandise revenue in USD.
        - Which states generate the most revenue in USD?
        - How many unique customers are there?
        - What is the average order value in USD?
        - Which month generated the highest revenue?
        - What is the total merchandise revenue in USD?
        - Which product categories have the most orders?
        """)


    # Initialize conversation history
    if "messages" not in st.session_state:

        st.session_state.messages = []


    # Clear conversation
    if st.button(
        "Clear Conversation",
        key="clear_copilot"
    ):

        st.session_state.messages = []

        st.rerun()


    # Display previous messages
    for index, message in enumerate(
        st.session_state.messages
    ):

        with st.chat_message(message["role"]):

            st.markdown(message["content"])


            # Previous SQL queries
            if "sql" in message:

                with st.expander("View Generated SQL"):

                    st.code(
                        message["sql"],
                        language="sql"
                    )


            # Previous query results
            if "data" in message:

                st.dataframe(
                    message["data"],
                    width="stretch",
                    hide_index=True
                )


                # Previous visualizations
                try:

                    render_visualization(
                        message["data"],
                        key=f"chat_chart_{index}"
                    )

                except Exception:

                    st.warning(
                        "Unable to display the chart."
                    )


            # Previous business insights
            if "insights" in message:

                st.divider()

                st.subheader(
                    "Business Insights & Recommendations"
                )

                st.markdown(
                    message["insights"]
                )


    # Business question input
    question = st.chat_input(
        "Ask a question about your business data..."
    )


    if question:

        # Save user message
        st.session_state.messages.append({
            "role": "user",
            "content": question
        })


        # Display user message
        with st.chat_message("user"):

            st.markdown(question)


        # Generate assistant response
        with st.chat_message("assistant"):

            with st.spinner(
                "Analyzing business data..."
            ):

                try:

                    from src.copilot import ask_copilot

                    sql, results = ask_copilot(question)

                except Exception:

                    answer = (
                        "Unable to complete the analysis. "
                        "Check your AI configuration "
                        "or try another business question."
                    )

                    st.error(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                else:

                    # Prepare response
                    if results.empty:

                        answer = (
                            "No matching records were found."
                        )

                    else:

                        answer = (
                            f"Analysis complete. "
                            f"Your query returned "
                            f"{len(results)} result(s)."
                        )

                    st.markdown(answer)


                    # Display SQL query
                    with st.expander("View Generated SQL"):

                        st.code(
                            sql,
                            language="sql"
                        )


                    # Display query results
                    st.dataframe(
                        results,
                        width="stretch",
                        hide_index=True
                    )


                    # Save assistant response
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sql": sql,
                        "data": results
                    })

                    message_index = (
                        len(st.session_state.messages) - 1
                    )


                    # Generate visualization
                    try:

                        render_visualization(
                            results,
                            key=f"chat_chart_{message_index}"
                        )

                    except Exception:

                        st.warning(
                            "The query was successful, "
                            "but a visualization "
                            "could not be created."
                        )


                    # Generate business insights
                    if not results.empty:

                        with st.spinner(
                            "Generating business insights..."
                        ):

                            try:

                                from src.insights import (
                                    generate_insights
                                )

                                insights = generate_insights(
                                    question,
                                    results
                                )

                                st.divider()

                                st.subheader(
                                    "Business Insights "
                                    "& Recommendations"
                                )

                                st.markdown(insights)

                                st.session_state.messages[
                                    message_index
                                ]["insights"] = insights

                            except Exception:

                                st.warning(
                                    "The query was successful, "
                                    "but business insights "
                                    "could not be generated."
                                )


# Customer intelligence dashboard
with customer_tab:

    render_customer_dashboard()


# Delivery and logistics dashboard
with delivery_tab:

    render_delivery_dashboard()
    
# displaying the business reporting dashboard
with report_tab:

    render_report_dashboard()   


# Application footer
render_footer()
