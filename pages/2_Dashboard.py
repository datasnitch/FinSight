
import streamlit as st
import pandas as pd
import plotly.express as px
from database import get_connection


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="FinSight | Dashboard",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================================
# CUSTOM CSS STYLING
# ==========================================================

st.markdown("""
<style>
.stApp {
    background-color: #0F172A;
    color: #E2E8F0;
}

.block-container {
    padding-top: 2.5rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

h1, h2, h3, h4 {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}

p, li {
    color: #E2E8F0 !important;
}

label {
    color: #CBD5E1 !important;
}

.stCaption,
[data-testid="stCaptionContainer"] {
    color: #94A3B8 !important;
}

a.anchor-link {
    display: none !important;
}

[data-testid="stSidebar"] {
    background-color: #111C30;
    border-right: 1px solid #26364D;
}

[data-testid="stSidebar"] * {
    color: #E2E8F0;
}

[data-testid="stMetric"] {
    background-color: #1E293B;
    padding: 20px;
    border: 1px solid #334155;
    border-radius: 12px;
}

[data-testid="stMetricValue"] {
    color: #2DD4BF !important;
    font-weight: 700 !important;
}

[data-testid="stMetricLabel"] {
    color: #CBD5E1 !important;
}

.stTextInput input,
.stDateInput input {
    background-color: #1E293B !important;
    color: #FFFFFF !important;
    border: 1px solid #475569 !important;
    border-radius: 8px !important;
}

.stButton > button {
    background-color: #2DD4BF;
    color: #0F172A !important;
    border: 1px solid #2DD4BF;
    border-radius: 8px;
    font-weight: 600;
}

.stButton > button:hover {
    background-color: #14B8A6;
    border-color: #14B8A6;
    color: #0F172A !important;
}

[data-testid="stDataFrame"] {
    border: 1px solid #334155;
    border-radius: 10px;
}

hr {
    border-color: #334155 !important;
}

[data-testid="stAlert"] {
    border-radius: 10px;
}

#MainMenu,
footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ==========================================================
# PLOTLY CHART THEME
# ==========================================================

CHART_TEMPLATE = "plotly_dark"

CHART_LAYOUT = {
    "paper_bgcolor": "#1E293B",
    "plot_bgcolor": "#1E293B",
    "font": {
        "color": "#E2E8F0",
        "family": "Arial"
    },
    "margin": {
        "l": 20,
        "r": 20,
        "t": 65,
        "b": 30
    },
    "title_font": {
        "size": 17,
        "color": "#FFFFFF"
    },
    "legend": {
        "font": {
            "color": "#CBD5E1"
        }
    }
}


# ==========================================================
# APPLICATION HEADER
# ==========================================================

st.title("Financial Dashboard")

st.markdown("""
<p style="
    color: #94A3B8;
    font-size: 14px;
    letter-spacing: 1.5px;
    font-weight: 600;
    margin-top: -10px;
">
    PERSONAL FINANCE OVERVIEW AND ANALYTICS
</p>
""", unsafe_allow_html=True)

st.write(
    "Monitor expenses, analyse spending behaviour "
    "and understand your financial activities."
)

st.divider()


# ==========================================================
# DATABASE CONNECTION
# ==========================================================

@st.cache_data(ttl=30)
def load_transactions():

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                transaction_id,
                date,
                amount,
                category,
                description,
                payment_method
            FROM transactions
            ORDER BY date DESC, transaction_id DESC;
        """)

        rows = cursor.fetchall()

        columns = [
            "transaction_id",
            "date",
            "amount",
            "category",
            "description",
            "payment_method"
        ]

        df = pd.DataFrame(rows, columns=columns)

        if not df.empty:

            df["amount"] = pd.to_numeric(
                df["amount"],
                errors="coerce"
            )

            df["date"] = pd.to_datetime(
                df["date"],
                errors="coerce"
            )

            df["category"] = (
                df["category"]
                .fillna("Uncategorised")
                .astype(str)
                .str.strip()
                .str.title()
            )

            df["description"] = (
                df["description"]
                .fillna("")
                .astype(str)
                .str.strip()
            )

            df["payment_method"] = (
                df["payment_method"]
                .fillna("Unknown")
                .astype(str)
                .str.strip()
            )

            df = df.dropna(
                subset=["date", "amount"]
            )

        return df

    except Exception as error:
        st.error(
            f"Database connection failed: {error}"
        )
        return pd.DataFrame()

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================================
# LOAD DATA
# ==========================================================

df = load_transactions()


# ==========================================================
# DATE FILTER AND DASHBOARD
# ==========================================================

if df.empty:

    st.warning(
        "No transactions found. Add expenses to get started."
    )

else:

    # ------------------------------------------------------
    # DATE FILTER
    # ------------------------------------------------------

    st.subheader("Date Range Filter")

    minimum_date = df["date"].min().date()
    maximum_date = df["date"].max().date()

    selected_dates = st.date_input(
        "Select transaction period",
        value=(minimum_date, maximum_date),
        min_value=minimum_date,
        max_value=maximum_date
    )

    if isinstance(selected_dates, (tuple, list)):

        if len(selected_dates) == 2:
            start_date, end_date = selected_dates

        elif len(selected_dates) == 1:
            start_date = selected_dates[0]
            end_date = selected_dates[0]

        else:
            start_date = minimum_date
            end_date = maximum_date

    else:
        start_date = selected_dates
        end_date = selected_dates

    if start_date > end_date:

        st.error("Start date cannot be after end date.")
        filtered_df = df.iloc[0:0].copy()

    else:

        filtered_df = df[
            (df["date"].dt.date >= start_date)
            & (df["date"].dt.date <= end_date)
        ].copy()

    st.caption(
        f"Showing transactions from "
        f"{start_date.strftime('%d %b %Y')} to "
        f"{end_date.strftime('%d %b %Y')}"
    )

    st.divider()

    # ------------------------------------------------------
    # FINANCIAL OVERVIEW
    # ------------------------------------------------------

    st.subheader("Financial Overview")

    if filtered_df.empty:

        st.info(
            "No transactions found for the selected date range."
        )

    else:

        total_expenses = filtered_df["amount"].sum()
        total_transactions = len(filtered_df)
        average_expense = filtered_df["amount"].mean()
        highest_expense = filtered_df["amount"].max()

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Total Expenses",
                f"₹{total_expenses:,.2f}"
            )

        with col2:
            st.metric(
                "Transactions",
                f"{total_transactions:,}"
            )

        with col3:
            st.metric(
                "Average Expense",
                f"₹{average_expense:,.2f}"
            )

        with col4:
            st.metric(
                "Highest Expense",
                f"₹{highest_expense:,.2f}"
            )

        st.divider()

        # --------------------------------------------------
        # SPENDING ANALYSIS
        # --------------------------------------------------

        st.subheader("Spending Analysis")

        left, right = st.columns(2)

        # CATEGORY ANALYSIS

        category_data = (
            filtered_df
            .groupby("category", as_index=False)["amount"]
            .sum()
            .sort_values(
                "amount",
                ascending=False
            )
        )

        with left:

            fig_category = px.bar(
                category_data,
                x="category",
                y="amount",
                title="Expenses by Category",
                color="category",
                color_discrete_sequence=[
                    "#2DD4BF",
                    "#38BDF8",
                    "#818CF8",
                    "#F59E0B",
                    "#A78BFA",
                    "#FB7185",
                    "#34D399"
                ],
                labels={
                    "category": "Category",
                    "amount": "Amount (₹)"
                },
                template=CHART_TEMPLATE
            )

            fig_category.update_layout(**CHART_LAYOUT)
            fig_category.update_layout(showlegend=False)

            fig_category.update_traces(
                marker_line_width=0,
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Amount: ₹%{y:,.2f}"
                    "<extra></extra>"
                )
            )

            st.plotly_chart(
                fig_category,
                use_container_width=True
            )

        # --------------------------------------------------
        # MONTHLY SPENDING ANALYSIS
        # --------------------------------------------------

        monthly_df = filtered_df.copy()

        monthly_df["month"] = (
            monthly_df["date"]
            .dt.to_period("M")
            .dt.to_timestamp()
        )

        monthly_data = (
            monthly_df
            .groupby("month", as_index=False)["amount"]
            .sum()
            .sort_values("month")
        )

        with right:

            fig_monthly = px.line(
                monthly_data,
                x="month",
                y="amount",
                markers=True,
                title="Monthly Spending Trend",
                labels={
                    "month": "Month",
                    "amount": "Amount (₹)"
                },
                template=CHART_TEMPLATE
            )

            fig_monthly.update_layout(**CHART_LAYOUT)

            fig_monthly.update_traces(
                line={
                    "color": "#2DD4BF",
                    "width": 3
                },
                marker={
                    "color": "#2DD4BF",
                    "size": 9
                },
                hovertemplate=(
                    "<b>%{x|%B %Y}</b><br>"
                    "Spending: ₹%{y:,.2f}"
                    "<extra></extra>"
                )
            )

            st.plotly_chart(
                fig_monthly,
                use_container_width=True
            )

        st.divider()

        # --------------------------------------------------
        # PAYMENT METHOD ANALYSIS
        # --------------------------------------------------

        st.subheader("Payment Method Analysis")

        payment_data = (
            filtered_df
            .groupby(
                "payment_method",
                as_index=False
            )["amount"]
            .sum()
            .sort_values(
                "amount",
                ascending=False
            )
        )

        fig_payment = px.pie(
            payment_data,
            names="payment_method",
            values="amount",
            hole=0.55,
            title="Spending Distribution by Payment Method",
            color_discrete_sequence=[
                "#2DD4BF",
                "#38BDF8",
                "#818CF8",
                "#F59E0B",
                "#FB7185"
            ],
            template=CHART_TEMPLATE
        )

        # FIX: Apply the base layout and legend separately.
        # This avoids passing "legend" twice to update_layout().

        fig_payment.update_layout(**CHART_LAYOUT)

        fig_payment.update_layout(
            legend=dict(
                orientation="h",
                y=-0.15,
                x=0.5,
                xanchor="center"
            )
        )

        fig_payment.update_traces(
            textposition="inside",
            textinfo="percent+label",
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Amount: ₹%{value:,.2f}<br>"
                "Share: %{percent}"
                "<extra></extra>"
            )
        )

        st.plotly_chart(
            fig_payment,
            use_container_width=True
        )

        st.divider()

        # --------------------------------------------------
        # CATEGORY SUMMARY TABLE
        # --------------------------------------------------

        st.subheader("Category-wise Summary")

        category_summary = (
            filtered_df
            .groupby("category", as_index=False)
            .agg(
                Total_Spending=("amount", "sum"),
                Transactions=("transaction_id", "count"),
                Average_Expense=("amount", "mean")
            )
            .sort_values(
                "Total_Spending",
                ascending=False
            )
        )

        st.dataframe(
            category_summary,
            use_container_width=True,
            hide_index=True,
            column_config={
                "category": st.column_config.TextColumn(
                    "Category"
                ),
                "Total_Spending": st.column_config.NumberColumn(
                    "Total Spending",
                    format="₹%.2f"
                ),
                "Transactions": st.column_config.NumberColumn(
                    "Transactions",
                    format="%d"
                ),
                "Average_Expense": st.column_config.NumberColumn(
                    "Average Expense",
                    format="₹%.2f"
                )
            }
        )

        st.divider()

        # --------------------------------------------------
        # RECENT TRANSACTIONS
        # --------------------------------------------------

        st.subheader("Recent Transactions")

        recent = (
            filtered_df
            .sort_values(
                ["date", "transaction_id"],
                ascending=False
            )
            .head(10)
            .copy()
        )

        recent["date"] = recent["date"].dt.strftime(
            "%d %b %Y"
        )

        st.dataframe(
            recent,
            use_container_width=True,
            hide_index=True,
            column_config={
                "transaction_id": st.column_config.NumberColumn(
                    "Transaction ID",
                    format="%d"
                ),
                "date": "Date",
                "amount": st.column_config.NumberColumn(
                    "Amount",
                    format="₹%.2f"
                ),
                "category": "Category",
                "description": "Description",
                "payment_method": "Payment Method"
            }
        )


# ==========================================================
# REFRESH DASHBOARD
# ==========================================================

st.divider()

if st.button(
    "Refresh Dashboard",
    use_container_width=False
):
    st.cache_data.clear()
    st.rerun()


# ==========================================================
# FOOTER
# ==========================================================

st.markdown("""
<div style="
    text-align: center;
    color: #94A3B8;
    font-size: 13px;
    padding: 20px;
    line-height: 1.8;
">
    <strong style="color: #E2E8F0;">FinSight</strong>
    <br>
    Personal Finance Intelligence Platform
    <br>
    Powered by Python, PostgreSQL, Pandas and Plotly
</div>
""", unsafe_allow_html=True)
