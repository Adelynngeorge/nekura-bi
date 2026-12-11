
import pandas as pd
import plotly.express as px
import streamlit as st


def clean_label(column):
    return str(column).replace("_", " ").title()


def is_currency(column):
    name = str(column).lower()

    return "usd" in name


def render_visualization(df, key=None):

    if df.empty:
        return

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "string", "category"]
    ).columns.tolist()

    time_columns = [
        col for col in df.columns
        if any(
            word in col.lower()
            for word in [
                "month", "date", "year", "period"
            ]
        )
    ]

    # 1. Single-value KPI

    if len(df) == 1 and len(numeric_columns) == 1:

        column = numeric_columns[0]
        value = df[column].iloc[0]

        if pd.isna(value):
            return

        if is_currency(column):
            formatted = f"${value:,.2f}"

        elif float(value).is_integer():
            formatted = f"{value:,.0f}"

        else:
            formatted = f"{value:,.2f}"

        st.metric(
            clean_label(column),
            formatted
        )

        return

    if len(df) < 2:
        return

    # 2. Time-series line chart

    if time_columns and numeric_columns:

        x_column = time_columns[0]

        metrics = [
            col for col in numeric_columns
            if col != x_column
        ]

        if not metrics:
            return

        y_column = metrics[0]

        chart_data = df.sort_values(x_column)

        fig = px.line(
            chart_data,
            x=x_column,
            y=y_column,
            markers=True,
            title=f"{clean_label(y_column)} Over Time"
        )

        fig.update_layout(
            xaxis_title=clean_label(x_column),
            yaxis_title=clean_label(y_column)
        )

        if is_currency(y_column):
            fig.update_yaxes(tickprefix="$")

    # 3. Category comparison bar chart

    elif categorical_columns and numeric_columns:

        x_column = categorical_columns[0]
        y_column = numeric_columns[0]

        chart_data = (
            df.nlargest(20, y_column)
            .sort_values(y_column)
        )

        fig = px.bar(
            chart_data,
            x=y_column,
            y=x_column,
            orientation="h",
            title=(
                f"{clean_label(y_column)} "
                f"by {clean_label(x_column)}"
            ),
            color=y_column,
            color_continuous_scale="Blues"
        )

        fig.update_layout(
            coloraxis_showscale=False,
            xaxis_title=clean_label(y_column),
            yaxis_title=clean_label(x_column)
        )

        if is_currency(y_column):
            fig.update_xaxes(tickprefix="$")

    # 4. Numerical scatter plot

    elif len(numeric_columns) >= 2:

        x_column = numeric_columns[0]
        y_column = numeric_columns[1]

        fig = px.scatter(
            df,
            x=x_column,
            y=y_column,
            title=(
                f"{clean_label(y_column)} vs "
                f"{clean_label(x_column)}"
            )
        )

        fig.update_layout(
            xaxis_title=clean_label(x_column),
            yaxis_title=clean_label(y_column)
        )

    else:
        return

    # 5. Professional chart formatting

    fig.update_layout(
        height=450,
        margin=dict(
            l=20,
            r=20,
            t=60,
            b=20
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key=key
    , theme=None)
