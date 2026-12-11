
# importing the libraries needed for dashboard styling
import streamlit as st
import plotly.io as pio
import plotly.graph_objects as go


# creating the nekura bi brand color palette
PRIMARY_COLOR = "#8BA6A0"
BACKGROUND_COLOR = "#FAF9F6"
SIDEBAR_COLOR = "#DCE5E1"
CARD_COLOR = "#FFFFFF"
TEXT_COLOR = "#414B50"
SECONDARY_TEXT = "#64716F"
BORDER_COLOR = "#DCE5E1"


# creating the chart color palette
CHART_COLORS = [

    "#B7C9DB",
    "#D8CDE3",
    "#E5C9BE",
    "#D5C8AA",
    "#A8BCC5",
    "#B8C9A8",
    "#C9B5AF",
    "#8BA6A0"

]


# applying the custom nekura bi styling
def apply_custom_styles():

    st.markdown(
        """
        <style>

        /* styling the main dashboard background */

        .stApp {
            background-color: #FAF9F6;
            color: #414B50;
        }

        .block-container {
            padding-top: 3rem;
            padding-bottom: 3rem;
            max-width: 1500px;
        }


        /* styling the sidebar */

        [data-testid="stSidebar"] {
            background-color: #DCE5E1;
            border-right: 1px solid #8BA6A0;
        }

        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            color: #414B50;
            font-weight: 600;
        }


        /* styling the dashboard metric cards */

        [data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #DCE5E1;
            border-radius: 16px;
            padding: 20px;
            min-height: 115px;
            box-shadow: 0 4px 12px rgba(65, 75, 80, 0.05);
        }

        [data-testid="stMetricLabel"] {
            color: #64716F;
            font-size: 13px;
            font-weight: 500;
        }

        [data-testid="stMetricValue"] {
            color: #414B50;
            font-size: 28px;
            font-weight: 650;
        }


        /* styling the dashboard headings */

        h1 {
            color: #414B50;
            font-weight: 700;
            letter-spacing: -0.8px;
        }

        h2 {
            color: #414B50;
            font-weight: 650;
            letter-spacing: -0.4px;
        }

        h3 {
            color: #414B50;
            font-weight: 600;
        }


        /* styling the navigation tabs */

        .stTabs [data-baseweb="tab-list"] {
            gap: 10px;
            background-color: #FFFFFF;
            padding: 8px;
            border-radius: 14px;
            border: 1px solid #DCE5E1;
            overflow-x: auto;
        }

        .stTabs [data-baseweb="tab"] {
            border-radius: 8px;
            padding: 12px 18px;
            font-weight: 500;
            color: #414B50;
            white-space: nowrap;
        }

        .stTabs [aria-selected="true"] {
            background-color: #DCE5E1;
            color: #414B50;
            font-weight: 650;
        }

        .stTabs [data-baseweb="tab-highlight"] {
            background-color: #8BA6A0;
        }

        .stTabs [data-baseweb="tab-panel"] {
            padding-top: 20px;
        }


        /* styling the plotly charts */

        [data-testid="stPlotlyChart"] {
            background-color: #FFFFFF;
            border: 1px solid #DCE5E1;
            border-radius: 16px;
            padding: 12px;
            box-shadow: 0 4px 12px rgba(65, 75, 80, 0.04);
        }


        /* styling the data tables */

        [data-testid="stDataFrame"] {
            border: 1px solid #DCE5E1;
            border-radius: 12px;
            overflow: hidden;
        }


        /* styling the application buttons */

        .stButton > button,
        .stDownloadButton > button {
            border-radius: 10px;
            font-weight: 600;
            min-height: 42px;
            border: 1px solid #8BA6A0;
            color: #414B50;
            background-color: #DCE5E1;
        }

        .stButton > button:hover,
        .stDownloadButton > button:hover {
            background-color: #8BA6A0;
            border-color: #8BA6A0;
            color: #20282B;
        }


        /* styling the ai copilot chat messages */

        [data-testid="stChatMessage"] {
            background-color: #FFFFFF;
            border: 1px solid #DCE5E1;
            border-radius: 14px;
            padding: 16px;
            margin-bottom: 10px;
        }


        /* styling the chat input */

        [data-testid="stChatInput"] {
            background-color: #FFFFFF;
            border-radius: 12px;
        }


        /* styling the expandable sections */

        [data-testid="stExpander"] {
            background-color: #FFFFFF;
            border-radius: 12px;
        }


        /* styling the dashboard header */

        .bi-header {
            background: linear-gradient(
                120deg,
                #DCE5E1,
                #FAF9F6
            );
            border: 1px solid #DCE5E1;
            padding: 36px;
            border-radius: 18px;
            margin-bottom: 24px;
        }

        .bi-header-label {
            color: #414B50;
            font-size: 11px;
            font-weight: 600;
            letter-spacing: 3px;
            margin-bottom: 10px;
        }

        .bi-header-title {
            color: #414B50;
            font-size: 42px;
            font-weight: 650;
            letter-spacing: -1.5px;
            margin-bottom: 8px;
        }

        .bi-header-tagline {
            color: #414B50;
            font-size: 18px;
            font-style: italic;
            margin-bottom: 10px;
        }

        .bi-header-description {
            color: #64716F;
            font-size: 15px;
            line-height: 1.6;
        }

        .bi-header-tech {
            color: #64716F;
            font-size: 12px;
            margin-top: 16px;
        }


        /* styling the dashboard footer */

        .bi-footer {
            background-color: #DCE5E1;
            color: #414B50;
            font-size: 12px;
            text-align: center;
            padding: 24px;
            border-radius: 14px;
            margin-top: 30px;
            line-height: 1.8;
        }


        /* adjusting the dashboard for smaller screens */

        @media (max-width: 768px) {

            .block-container {
                padding-left: 1rem;
                padding-right: 1rem;
            }

            .bi-header {
                padding: 20px;
            }

            .bi-header-title {
                font-size: 30px;
            }

            [data-testid="stMetricValue"] {
                font-size: 23px;
            }

        }

        </style>
        """,
        unsafe_allow_html=True
    )


# creating the nekura bi application header
def render_header():

    st.markdown(
        """
<div class="bi-header">
<div class="bi-header-label">BUSINESS INTELLIGENCE PLATFORM</div>
<div class="bi-header-title">Nekura BI</div>
<div class="bi-header-tagline">Turning data into decisions.</div>
<div class="bi-header-description">
AI-powered business analytics and decision intelligence.
Transform historical business data into actionable insights.
</div>
<div class="bi-header-tech">
Python &nbsp; | &nbsp; SQLite &nbsp; | &nbsp; Streamlit &nbsp; | &nbsp; Gemini AI
</div>
</div>
        """,
        unsafe_allow_html=True
    )


# creating the custom chart theme
def configure_chart_theme():

    pio.templates["nekura_bi"] = go.layout.Template(

        layout=go.Layout(

            font=dict(
                family="Arial, sans-serif",
                size=13,
                color="#414B50"
            ),

            paper_bgcolor="#FFFFFF",

            plot_bgcolor="#FFFFFF",

            colorway=CHART_COLORS,

            title=dict(
                font=dict(
                    size=18,
                    color="#414B50"
                )
            ),

            xaxis=dict(
                gridcolor="#DCE5E1",
                linecolor="#DCE5E1",
                zeroline=False
            ),

            yaxis=dict(
                gridcolor="#DCE5E1",
                linecolor="#DCE5E1",
                zeroline=False
            ),

            hoverlabel=dict(
                bgcolor="#FAF9F6",
                font_size=12,
                font_color="#414B50"
            ),

            colorscale=dict(

                sequential=[
                    [0.0, "#FAF9F6"],
                    [0.5, "#DCE5E1"],
                    [1.0, "#8BA6A0"]
                ],

                diverging=[
                    [0.0, "#C9B5AF"],
                    [0.5, "#FAF9F6"],
                    [1.0, "#8BA6A0"]
                ]

            ),

            margin=dict(
                l=50,
                r=30,
                t=50,
                b=50
            )

        )

    )

    pio.templates.default = "nekura_bi"


# creating the professional application footer
def render_footer():

    st.markdown(
        """
<div class="bi-footer">
<strong>Nekura BI</strong>
<br>
Turning data into decisions.
<br>
Independent data analytics portfolio project.
<br>
Built with Python, SQLite, Streamlit, Plotly and Google Gemini AI.
</div>
        """,
        unsafe_allow_html=True
    )
