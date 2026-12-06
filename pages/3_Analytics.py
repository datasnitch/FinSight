
import streamlit as st
import pandas as pd
import plotly.express as px
from database import get_connection


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="FinSight | Analytics",
    page_icon=None,
    layout="wide"
)


# ==========================================================
# CUSTOM CSS
# ==========================================================

st.markdown("""
<style>
.stApp {
    background-color: #0F172A;
    color: #E2E8F0;
}

.block-container {
    padding-top: 2.5rem;
    max-width: 1500px;
}

h1, h2, h3 {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}

p, label {
    color: #CBD5E1 !important;
}

a.anchor-link {
    display: none !important;
}

[data-testid="stSidebar"] {
    background-color: #111C30;
}

[data-testid="stMetric"] {
    background-color: #1E293B;
    border: 1px solid #334155;
    padding: 18px;
    border-radius: 12px;
}

[data-testid="stMetricValue"] {
    color: #2DD4BF !important;
}

[data-testid="stMetricLabel"] {
    color: #CBD5E1 !important;
}

.stButton > button {
    background-color: #2DD4BF;
    color: #0F172A !important;
    border-radius: 8px;
    border: none;
    font-weight: 600;
}

hr {
    border-color: #334155 !important;
}

#MainMenu, footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ==========================================================
# PLOTLY THEME
# ==========================================================

CHART_LAYOUT = {
    "paper_bgcolor": "#1E293B",
    "plot_bgcolor": "#1E293B",
    "font": {"color": "#E2E8F0"},
    "margin": {"l": 20, "r": 20, "t": 60, "b": 30}
}


# ==========================================================
# HEADER
# ==========================================================

st.title("Advanced Financial Analytics")

st.markdown("""
<p style="
    color: #94A3B8;
    font-size: 14px;
    letter-spacing: 1.5px;
    font-weight: 600;
">
    SPENDING BEHAVIOUR AND FINANCIAL INTELLIGENCE
</p>
""", unsafe_allow_html=True)

st.write(
    "Understand your spending patterns, identify unusual "
    "transactions and discover actionable financial insights."
)

st.divider()


# ==========================================================
# DATABASE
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

            df["date"] = pd.to_datetime(
                df["date"], errors="coerce"
            )

            df["amount"] = pd.to_numeric(
                df["amount"], errors="coerce"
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

            df = df[df["amount"] > 0].copy()

        return df

    except Exception as error:
        st.error(f"Database error: {error}")
        return pd.DataFrame()

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


df = load_transactions()


# ==========================================================
# CHECK DATA
# ==========================================================

if df.empty:

    st.warning(
        "No transaction data available. Add transactions first."
    )

    st.stop()


# ==========================================================
# DATE FILTER
# ==========================================================

st.subheader("Analysis Period")

minimum_date = df["date"].min().date()
maximum_date = df["date"].max().date()

selected_dates = st.date_input(
    "Select date range",
    value=(minimum_date, maximum_date),
    min_value=minimum_date,
    max_value=maximum_date
)

if isinstance(selected_dates, (tuple, list)):

    if len(selected_dates) == 2:
        start_date, end_date = selected_dates

    elif len(selected_dates) == 1:
        start_date = end_date = selected_dates[0]

    else:
        start_date, end_date = minimum_date, maximum_date

else:
    start_date = end_date = selected_dates


if start_date > end_date:
    st.error("Invalid date range.")
    st.stop()


analysis_df = df[
    (df["date"].dt.date >= start_date)
    & (df["date"].dt.date <= end_date)
].copy()


if analysis_df.empty:
    st.warning("No transactions in this date range.")
    st.stop()


st.caption(
    f"Analysing {len(analysis_df)} transactions "
    f"from {start_date.strftime('%d %b %Y')} "
    f"to {end_date.strftime('%d %b %Y')}"
)

st.divider()


# ==========================================================
# 1. SPENDING BEHAVIOUR
# ==========================================================

st.subheader("Spending Behaviour")

total_spending = analysis_df["amount"].sum()
average_transaction = analysis_df["amount"].mean()
median_transaction = analysis_df["amount"].median()
transaction_count = len(analysis_df)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Spending",
    f"₹{total_spending:,.2f}"
)

col2.metric(
    "Average Transaction",
    f"₹{average_transaction:,.2f}"
)

col3.metric(
    "Median Transaction",
    f"₹{median_transaction:,.2f}"
)

col4.metric(
    "Total Transactions",
    f"{transaction_count:,}"
)

st.divider()


# ==========================================================
# 2. DAILY SPENDING TREND
# ==========================================================

st.subheader("Daily Spending Trend")

# Corrected: create a date column before grouping.
daily_data = (
    analysis_df
    .assign(day=analysis_df["date"].dt.date)
    .groupby("day", as_index=False)
    .agg(amount=("amount", "sum"))
    .rename(columns={"day": "date"})
    .sort_values("date")
)

fig_daily = px.area(
    daily_data,
    x="date",
    y="amount",
    markers=True,
    title="Daily Expense Pattern",
    labels={
        "date": "Date",
        "amount": "Spending (₹)"
    },
    template="plotly_dark"
)

fig_daily.update_traces(
    line_color="#2DD4BF",
    fillcolor="rgba(45,212,191,0.15)"
)

fig_daily.update_layout(**CHART_LAYOUT)

st.plotly_chart(
    fig_daily,
    use_container_width=True
)

st.divider()


# ==========================================================
# 3. CATEGORY SPENDING PATTERNS
# ==========================================================

st.subheader("Category Spending Patterns")

category_data = (
    analysis_df
    .groupby("category", as_index=False)
    .agg(
        total_spending=("amount", "sum"),
        transaction_count=("transaction_id", "count"),
        average_spending=("amount", "mean")
    )
    .sort_values(
        "total_spending",
        ascending=False
    )
)

category_data["percentage"] = (
    category_data["total_spending"]
    / total_spending
    * 100
)

left, right = st.columns(2)

with left:

    fig_category = px.bar(
        category_data,
        x="category",
        y="total_spending",
        color="category",
        title="Spending by Category",
        labels={
            "category": "Category",
            "total_spending": "Amount (₹)"
        },
        template="plotly_dark"
    )

    fig_category.update_layout(**CHART_LAYOUT)
    fig_category.update_layout(showlegend=False)

    st.plotly_chart(
        fig_category,
        use_container_width=True
    )


with right:

    fig_category_pie = px.pie(
        category_data,
        names="category",
        values="total_spending",
        hole=0.5,
        title="Category Contribution",
        template="plotly_dark"
    )

    fig_category_pie.update_layout(**CHART_LAYOUT)

    st.plotly_chart(
        fig_category_pie,
        use_container_width=True
    )


st.dataframe(
    category_data,
    use_container_width=True,
    hide_index=True,
    column_config={
        "category": "Category",
        "total_spending": st.column_config.NumberColumn(
            "Total Spending",
            format="₹%.2f"
        ),
        "transaction_count": st.column_config.NumberColumn(
            "Transactions",
            format="%d"
        ),
        "average_spending": st.column_config.NumberColumn(
            "Average Spending",
            format="₹%.2f"
        ),
        "percentage": st.column_config.NumberColumn(
            "Share of Spending",
            format="%.2f%%"
        )
    }
)

st.divider()


# ==========================================================
# 4. UNUSUAL TRANSACTION DETECTION - IQR
# ==========================================================

st.subheader("Unusual Transaction Detection")

st.write(
    "The IQR method identifies transactions that are "
    "significantly higher or lower than the typical spending range."
)

q1 = analysis_df["amount"].quantile(0.25)
q3 = analysis_df["amount"].quantile(0.75)

iqr = q3 - q1

lower_limit = max(0, q1 - (1.5 * iqr))
upper_limit = q3 + (1.5 * iqr)

analysis_df["unusual"] = (
    (analysis_df["amount"] > upper_limit)
    | (analysis_df["amount"] < lower_limit)
)

unusual_transactions = analysis_df[
    analysis_df["unusual"]
].copy()

normal_transactions = analysis_df[
    ~analysis_df["unusual"]
].copy()

col1, col2, col3 = st.columns(3)

col1.metric(
    "Unusual Transactions",
    len(unusual_transactions)
)

col2.metric(
    "Normal Transactions",
    len(normal_transactions)
)

col3.metric(
    "Upper Spending Threshold",
    f"₹{upper_limit:,.2f}"
)

if not unusual_transactions.empty:

    st.warning(
        "Potentially unusual transactions detected. "
        "Review these records to check whether they are expected."
    )

    unusual_display = unusual_transactions.copy()

    unusual_display["date"] = (
        unusual_display["date"].dt.strftime("%d %b %Y")
    )

    st.dataframe(
        unusual_display[
            [
                "transaction_id",
                "date",
                "amount",
                "category",
                "description",
                "payment_method"
            ]
        ],
        use_container_width=True,
        hide_index=True,
        column_config={
            "amount": st.column_config.NumberColumn(
                "Amount",
                format="₹%.2f"
            )
        }
    )

else:

    st.success(
        "No unusual transactions were detected "
        "using the current IQR threshold."
    )

st.caption(
    "Note: Statistical outliers are not necessarily fraudulent "
    "or incorrect transactions."
)

st.divider()


# ==========================================================
# 5. RECURRING EXPENSE IDENTIFICATION
# ==========================================================

st.subheader("Recurring Expense Analysis")

recurring_data = (
    analysis_df
    .groupby(
        ["category", "description"],
        dropna=False,
        as_index=False
    )
    .agg(
        occurrences=("transaction_id", "count"),
        total_amount=("amount", "sum"),
        average_amount=("amount", "mean"),
        first_date=("date", "min"),
        last_date=("date", "max")
    )
)

recurring_data = (
    recurring_data[
        recurring_data["occurrences"] >= 2
    ]
    .sort_values(
        ["occurrences", "total_amount"],
        ascending=False
    )
)

if not recurring_data.empty:

    st.dataframe(
        recurring_data,
        use_container_width=True,
        hide_index=True,
        column_config={
            "category": "Category",
            "description": "Description",
            "occurrences": st.column_config.NumberColumn(
                "Occurrences",
                format="%d"
            ),
            "total_amount": st.column_config.NumberColumn(
                "Total Amount",
                format="₹%.2f"
            ),
            "average_amount": st.column_config.NumberColumn(
                "Average Amount",
                format="₹%.2f"
            ),
            "first_date": st.column_config.DateColumn(
                "First Transaction",
                format="DD MMM YYYY"
            ),
            "last_date": st.column_config.DateColumn(
                "Last Transaction",
                format="DD MMM YYYY"
            )
        }
    )

    st.caption(
        "These are repeated category-description combinations, "
        "not confirmed subscriptions or scheduled payments."
    )

else:

    st.info(
        "No repeated category-description combinations "
        "were found in this period."
    )

st.divider()


# ==========================================================
# 6. MONTHLY SPENDING COMPARISON
# ==========================================================

st.subheader("Monthly Spending Comparison")

monthly_df = analysis_df.copy()

monthly_df["month"] = (
    monthly_df["date"].dt.to_period("M").astype(str)
)

monthly_data = (
    monthly_df
    .groupby("month", as_index=False)
    .agg(
        total_spending=("amount", "sum"),
        transactions=("transaction_id", "count")
    )
    .sort_values("month")
)

# pct_change returns NaN for the first month.
# This is expected because there is no previous month to compare.
monthly_data["change_percentage"] = (
    monthly_data["total_spending"].pct_change() * 100
)

fig_monthly = px.bar(
    monthly_data,
    x="month",
    y="total_spending",
    title="Monthly Expense Comparison",
    labels={
        "month": "Month",
        "total_spending": "Spending (₹)"
    },
    template="plotly_dark",
    color_discrete_sequence=["#2DD4BF"]
)

fig_monthly.update_layout(**CHART_LAYOUT)
fig_monthly.update_layout(showlegend=False)

st.plotly_chart(
    fig_monthly,
    use_container_width=True
)

st.dataframe(
    monthly_data,
    use_container_width=True,
    hide_index=True,
    column_config={
        "month": "Month",
        "total_spending": st.column_config.NumberColumn(
            "Total Spending",
            format="₹%.2f"
        ),
        "transactions": st.column_config.NumberColumn(
            "Transactions",
            format="%d"
        ),
        "change_percentage": st.column_config.NumberColumn(
            "Change from Previous Month",
            format="%.2f%%"
        )
    }
)

st.divider()


# ==========================================================
# 7. AUTOMATIC FINANCIAL INSIGHTS
# ==========================================================

st.subheader("Financial Insights")

highest_category = category_data.iloc[0]

highest_day = (
    analysis_df
    .assign(
        weekday=analysis_df["date"].dt.day_name()
    )
    .groupby("weekday")["amount"]
    .sum()
    .sort_values(ascending=False)
)

highest_payment = (
    analysis_df
    .groupby("payment_method")["amount"]
    .sum()
    .sort_values(ascending=False)
)

st.markdown(
    f"""
**Insight 1 — Highest Spending Category**

Your highest spending category is **{highest_category['category']}**,
accounting for **₹{highest_category['total_spending']:,.2f}**
({highest_category['percentage']:.1f}% of total spending).
"""
)

st.markdown(
    f"""
**Insight 2 — Average Transaction**

Your average transaction amount is
**₹{average_transaction:,.2f}**.
"""
)

if not highest_day.empty:

    st.markdown(
        f"""
**Insight 3 — Highest Spending Weekday**

Your highest recorded spending by weekday is
**{highest_day.index[0]}**.
"""
    )

if not highest_payment.empty:

    payment_percentage = (
        highest_payment.iloc[0] / total_spending * 100
    )

    st.markdown(
        f"""
**Insight 4 — Most Used Payment Method by Spending**

Your highest spending payment method is
**{highest_payment.index[0]}**,
representing {payment_percentage:.1f}% of spending.
"""
    )

st.markdown(
    f"""
**Insight 5 — Unusual Expenses**

The IQR method flagged
**{len(unusual_transactions)} transaction(s)**
for review in the selected period.
"""
)


# ==========================================================
# REFRESH
# ==========================================================

st.divider()

if st.button("Refresh Analytics"):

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
    Advanced Financial Analytics
    <br>
    Powered by Python, PostgreSQL, Pandas and Plotly
</div>
""", unsafe_allow_html=True)
