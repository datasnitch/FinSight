
import streamlit as st
import pandas as pd
import plotly.express as px

from database import get_connection


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="FinSight | Financial Health",
    page_icon="F",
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

hr {
    border-color: #334155 !important;
}

#MainMenu, footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ==========================================================
# DATABASE FUNCTIONS
# ==========================================================

@st.cache_data(ttl=60)
def load_financial_data():

    connection = None

    try:
        connection = get_connection()

        transactions = pd.read_sql_query("""
            SELECT
                transaction_id,
                date,
                amount,
                category,
                description,
                payment_method
            FROM transactions
            ORDER BY date;
        """, connection)

        income = pd.read_sql_query("""
            SELECT
                income_id,
                income_date,
                amount,
                source,
                description,
                payment_method
            FROM income_records
            ORDER BY income_date;
        """, connection)

        return transactions, income

    except Exception as error:
        st.error(f"Database error: {error}")
        return pd.DataFrame(), pd.DataFrame()

    finally:
        if connection is not None:
            connection.close()


# ==========================================================
# LOAD DATA
# ==========================================================

transactions, income = load_financial_data()


# ==========================================================
# DATA CLEANING
# ==========================================================

# Transaction data

if not transactions.empty:

    transactions["date"] = pd.to_datetime(
        transactions["date"],
        errors="coerce",
        utc=True
    ).dt.tz_convert(None)

    transactions["amount"] = pd.to_numeric(
        transactions["amount"],
        errors="coerce"
    ).fillna(0)

    transactions["category"] = (
        transactions["category"]
        .fillna("Uncategorized")
        .astype(str)
        .str.strip()
        .str.title()
    )

    transactions["description"] = (
        transactions["description"]
        .fillna("")
        .astype(str)
    )

    transactions["payment_method"] = (
        transactions["payment_method"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
        .str.title()
    )

    transactions = transactions.dropna(
        subset=["date"]
    )

else:

    transactions = pd.DataFrame(columns=[
        "transaction_id",
        "date",
        "amount",
        "category",
        "description",
        "payment_method"
    ])

    transactions["date"] = pd.to_datetime(
        transactions["date"]
    )


# Income data

if not income.empty:

    income["income_date"] = pd.to_datetime(
        income["income_date"],
        errors="coerce",
        utc=True
    ).dt.tz_convert(None)

    income["amount"] = pd.to_numeric(
        income["amount"],
        errors="coerce"
    ).fillna(0)

    income["source"] = (
        income["source"]
        .fillna("Other")
        .astype(str)
        .str.strip()
        .str.title()
    )

    income["description"] = (
        income["description"]
        .fillna("")
        .astype(str)
    )

    income["payment_method"] = (
        income["payment_method"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
        .str.title()
    )

    income = income.dropna(
        subset=["income_date"]
    )

else:

    income = pd.DataFrame(columns=[
        "income_id",
        "income_date",
        "amount",
        "source",
        "description",
        "payment_method"
    ])

    income["income_date"] = pd.to_datetime(
        income["income_date"]
    )


# ==========================================================
# PAGE HEADER
# ==========================================================

st.title("Financial Health Dashboard")

st.markdown("""
<p style="
    color: #94A3B8;
    font-size: 14px;
    letter-spacing: 1.5px;
    font-weight: 600;
">
    PERSONAL FINANCE INTELLIGENCE
</p>
""", unsafe_allow_html=True)

st.write(
    "Understand your financial position through income, "
    "expenses, savings and spending patterns."
)

st.divider()


# ==========================================================
# DATE FILTER
# ==========================================================

all_dates = []

if not transactions.empty:
    all_dates.extend(
        transactions["date"].dropna().tolist()
    )

if not income.empty:
    all_dates.extend(
        income["income_date"].dropna().tolist()
    )

if not all_dates:
    st.warning(
        "No valid financial records are available. "
        "Add income or expense records first."
    )
    st.stop()

minimum_date = min(all_dates).date()
maximum_date = max(all_dates).date()

col1, col2 = st.columns(2)

with col1:
    start_date = st.date_input(
        "Start Date",
        value=minimum_date,
        min_value=minimum_date,
        max_value=maximum_date,
        format="YYYY/MM/DD"
    )

with col2:
    end_date = st.date_input(
        "End Date",
        value=maximum_date,
        min_value=minimum_date,
        max_value=maximum_date,
        format="YYYY/MM/DD"
    )

if start_date > end_date:
    st.error("Start date cannot be after end date.")
    st.stop()


# ==========================================================
# FILTER DATA
# ==========================================================

# Convert selected dates to pandas timestamps.
# This avoids relying on the .dt.date accessor.

start_timestamp = pd.Timestamp(start_date)

end_timestamp = (
    pd.Timestamp(end_date)
    + pd.Timedelta(days=1)
)

filtered_transactions = transactions[
    (transactions["date"] >= start_timestamp)
    & (transactions["date"] < end_timestamp)
].copy()

filtered_income = income[
    (income["income_date"] >= start_timestamp)
    & (income["income_date"] < end_timestamp)
].copy()


# ==========================================================
# FINANCIAL CALCULATIONS
# ==========================================================

total_income = float(
    filtered_income["amount"].sum()
)

total_expenses = float(
    filtered_transactions["amount"].sum()
)

net_savings = total_income - total_expenses

savings_rate = (
    (net_savings / total_income) * 100
    if total_income > 0
    else 0
)

expense_ratio = (
    (total_expenses / total_income) * 100
    if total_income > 0
    else 0
)

income_count = len(filtered_income)
expense_count = len(filtered_transactions)


# ==========================================================
# FINANCIAL OVERVIEW
# ==========================================================

st.subheader("Financial Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Income",
    f"₹{total_income:,.2f}"
)

col2.metric(
    "Total Expenses",
    f"₹{total_expenses:,.2f}"
)

col3.metric(
    "Net Savings",
    f"₹{net_savings:,.2f}",
    delta=(
        "Positive"
        if net_savings >= 0
        else "Negative"
    ),
    delta_color=(
        "normal"
        if net_savings >= 0
        else "inverse"
    )
)

col4.metric(
    "Savings Rate",
    f"{savings_rate:.1f}%"
)

st.caption(
    "Net savings means recorded income minus recorded expenses. "
    "It is not the same as your bank account balance."
)

st.divider()


# ==========================================================
# FINANCIAL HEALTH STATUS
# ==========================================================

st.subheader("Financial Health Assessment")

if total_income <= 0:

    st.warning(
        "Income data is unavailable for this period. "
        "Add income records to calculate your savings rate."
    )

elif net_savings < 0:

    st.error(
        "Expenses exceed income during the selected period. "
        "Review spending and identify areas where costs can be reduced."
    )

elif savings_rate < 10:

    st.warning(
        "Your savings rate is below 10%. "
        "Consider reviewing discretionary expenses."
    )

elif savings_rate < 20:

    st.info(
        "Your financial position is positive. "
        "You may be able to increase your savings rate further."
    )

else:

    st.success(
        "Your recorded savings rate is 20% or higher. "
        "Continue monitoring your spending and savings."
    )

st.caption(
    "These are simple budgeting indicators, not a formal credit score "
    "or professional financial assessment."
)

st.divider()


# ==========================================================
# INCOME VS EXPENSES
# ==========================================================

st.subheader("Income vs Expenses")

comparison_df = pd.DataFrame({
    "Category": ["Income", "Expenses"],
    "Amount": [total_income, total_expenses]
})

fig_comparison = px.bar(
    comparison_df,
    x="Category",
    y="Amount",
    color="Category",
    color_discrete_map={
        "Income": "#2DD4BF",
        "Expenses": "#F59E0B"
    },
    text_auto=".2s",
    title="Income and Expenses Comparison",
    template="plotly_dark"
)

fig_comparison.update_layout(
    paper_bgcolor="#1E293B",
    plot_bgcolor="#1E293B",
    font={"color": "#E2E8F0"},
    showlegend=False
)

st.plotly_chart(
    fig_comparison,
    use_container_width=True
)

st.divider()


# ==========================================================
# EXPENSE CATEGORY ANALYSIS
# ==========================================================

st.subheader("Expense Category Analysis")

if not filtered_transactions.empty:

    category_df = (
        filtered_transactions
        .groupby("category", as_index=False)
        .agg(total_expenses=("amount", "sum"))
        .sort_values(
            "total_expenses",
            ascending=False
        )
    )

    col1, col2 = st.columns(2)

    with col1:

        fig_category = px.pie(
            category_df,
            names="category",
            values="total_expenses",
            hole=0.55,
            title="Expense Distribution",
            template="plotly_dark"
        )

        fig_category.update_layout(
            paper_bgcolor="#1E293B",
            font={"color": "#E2E8F0"}
        )

        st.plotly_chart(
            fig_category,
            use_container_width=True
        )

    with col2:

        fig_category_bar = px.bar(
            category_df,
            x="category",
            y="total_expenses",
            color="total_expenses",
            title="Expenses by Category",
            labels={
                "category": "Category",
                "total_expenses": "Amount (₹)"
            },
            template="plotly_dark"
        )

        fig_category_bar.update_layout(
            paper_bgcolor="#1E293B",
            plot_bgcolor="#1E293B",
            font={"color": "#E2E8F0"},
            showlegend=False
        )

        st.plotly_chart(
            fig_category_bar,
            use_container_width=True
        )

    display_category_df = category_df.rename(
        columns={
            "category": "Category",
            "total_expenses": "Total Expenses"
        }
    )

    st.dataframe(
        display_category_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Total Expenses": st.column_config.NumberColumn(
                "Total Expenses",
                format="₹%.2f"
            )
        }
    )

else:

    st.info(
        "No expense records are available for this period."
    )


st.divider()


# ==========================================================
# MONTHLY FINANCIAL TREND
# ==========================================================

st.subheader("Monthly Financial Trend")


# Monthly income aggregation

if not filtered_income.empty:

    monthly_income = (
        filtered_income
        .assign(
            month=filtered_income["income_date"].dt.to_period("M")
        )
        .groupby("month", as_index=False)
        .agg(income=("amount", "sum"))
    )

else:

    monthly_income = pd.DataFrame(
        columns=["month", "income"]
    )


# Monthly expense aggregation

if not filtered_transactions.empty:

    monthly_expenses = (
        filtered_transactions
        .assign(
            month=filtered_transactions["date"].dt.to_period("M")
        )
        .groupby("month", as_index=False)
        .agg(expenses=("amount", "sum"))
    )

else:

    monthly_expenses = pd.DataFrame(
        columns=["month", "expenses"]
    )


# Merge monthly data

monthly_summary = pd.merge(
    monthly_income,
    monthly_expenses,
    on="month",
    how="outer"
)

if not monthly_summary.empty:

    monthly_summary["income"] = (
        monthly_summary["income"].fillna(0)
    )

    monthly_summary["expenses"] = (
        monthly_summary["expenses"].fillna(0)
    )

    monthly_summary["net_savings"] = (
        monthly_summary["income"]
        - monthly_summary["expenses"]
    )

    monthly_summary = monthly_summary.sort_values(
        "month"
    )

    monthly_summary["month_label"] = (
        monthly_summary["month"].astype(str)
    )

    trend_df = monthly_summary.melt(
        id_vars="month_label",
        value_vars=["income", "expenses"],
        var_name="Type",
        value_name="Amount"
    )

    trend_df["Type"] = trend_df["Type"].map({
        "income": "Income",
        "expenses": "Expenses"
    })

    fig_monthly = px.line(
        trend_df,
        x="month_label",
        y="Amount",
        color="Type",
        markers=True,
        title="Monthly Income and Expense Trend",
        color_discrete_map={
            "Income": "#2DD4BF",
            "Expenses": "#F59E0B"
        },
        template="plotly_dark"
    )

    fig_monthly.update_layout(
        paper_bgcolor="#1E293B",
        plot_bgcolor="#1E293B",
        font={"color": "#E2E8F0"},
        hovermode="x unified",
        xaxis_title="Month",
        yaxis_title="Amount (₹)"
    )

    st.plotly_chart(
        fig_monthly,
        use_container_width=True
    )

    display_monthly = monthly_summary[
        [
            "month_label",
            "income",
            "expenses",
            "net_savings"
        ]
    ].rename(
        columns={
            "month_label": "Month",
            "income": "Income",
            "expenses": "Expenses",
            "net_savings": "Net Savings"
        }
    )

    st.dataframe(
        display_monthly,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Income": st.column_config.NumberColumn(
                "Income",
                format="₹%.2f"
            ),
            "Expenses": st.column_config.NumberColumn(
                "Expenses",
                format="₹%.2f"
            ),
            "Net Savings": st.column_config.NumberColumn(
                "Net Savings",
                format="₹%.2f"
            )
        }
    )

else:

    st.info(
        "Add income or expense records to view monthly trends."
    )


st.divider()


# ==========================================================
# FINANCIAL ACTIVITY
# ==========================================================

st.subheader("Financial Activity")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Income Transactions",
    income_count
)

col2.metric(
    "Expense Transactions",
    expense_count
)

col3.metric(
    "Total Records",
    income_count + expense_count
)


# ==========================================================
# DOWNLOAD FINANCIAL REPORT
# ==========================================================

st.divider()

st.subheader("Download Financial Report")

report_df = pd.DataFrame({
    "Metric": [
        "Start Date",
        "End Date",
        "Total Income",
        "Total Expenses",
        "Net Savings",
        "Savings Rate (%)",
        "Expense Ratio (%)",
        "Income Transactions",
        "Expense Transactions"
    ],
    "Value": [
        str(start_date),
        str(end_date),
        total_income,
        total_expenses,
        net_savings,
        round(savings_rate, 2),
        round(expense_ratio, 2),
        income_count,
        expense_count
    ]
})

st.download_button(
    "Download Financial Health Report",
    data=report_df.to_csv(index=False).encode("utf-8"),
    file_name="finsight_financial_health.csv",
    mime="text/csv"
)


# ==========================================================
# REFRESH DATA
# ==========================================================

st.divider()

if st.button(
    "Refresh Financial Data",
    use_container_width=False
):

    load_financial_data.clear()
    st.rerun()


# ==========================================================
# FOOTER
# ==========================================================

st.divider()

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
