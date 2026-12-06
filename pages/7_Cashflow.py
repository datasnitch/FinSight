
import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import date
from database import get_connection


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="FinSight | Cash Flow Management",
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
# DATABASE INITIALIZATION
# ==========================================================

def initialize_income_table():

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS income_records (
                    income_id SERIAL PRIMARY KEY,
                    income_date DATE NOT NULL,
                    amount NUMERIC(12, 2) NOT NULL
                        CHECK (amount > 0),
                    source VARCHAR(100) NOT NULL,
                    description VARCHAR(255),
                    payment_method VARCHAR(50) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

        connection.commit()
        return True

    except Exception as error:

        if connection:
            connection.rollback()

        st.error(f"Database initialization error: {error}")
        return False

    finally:

        if connection:
            connection.close()


# ==========================================================
# LOAD INCOME RECORDS
# ==========================================================

def load_income_records():

    connection = None

    try:
        connection = get_connection()

        query = """
            SELECT
                income_id,
                income_date,
                amount,
                source,
                description,
                payment_method
            FROM income_records
            ORDER BY income_date DESC, income_id DESC;
        """

        df = pd.read_sql_query(query, connection)

        if not df.empty:

            df["income_date"] = pd.to_datetime(
                df["income_date"]
            )

            df["amount"] = pd.to_numeric(
                df["amount"]
            )

        return df

    except Exception as error:

        st.error(f"Unable to load income records: {error}")
        return pd.DataFrame()

    finally:

        if connection:
            connection.close()


# ==========================================================
# ADD INCOME
# ==========================================================

def add_income(
    income_date,
    amount,
    source,
    description,
    payment_method
):

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                INSERT INTO income_records (
                    income_date,
                    amount,
                    source,
                    description,
                    payment_method
                )
                VALUES (%s, %s, %s, %s, %s);
            """, (
                income_date,
                amount,
                source,
                description,
                payment_method
            ))

        connection.commit()
        return True

    except Exception as error:

        if connection:
            connection.rollback()

        st.error(f"Unable to add income: {error}")
        return False

    finally:

        if connection:
            connection.close()


# ==========================================================
# UPDATE INCOME
# ==========================================================

def update_income(
    income_id,
    income_date,
    amount,
    source,
    description,
    payment_method
):

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                UPDATE income_records
                SET
                    income_date = %s,
                    amount = %s,
                    source = %s,
                    description = %s,
                    payment_method = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE income_id = %s;
            """, (
                income_date,
                amount,
                source,
                description,
                payment_method,
                income_id
            ))

        connection.commit()
        return True

    except Exception as error:

        if connection:
            connection.rollback()

        st.error(f"Unable to update income: {error}")
        return False

    finally:

        if connection:
            connection.close()


# ==========================================================
# DELETE INCOME
# ==========================================================

def delete_income(income_id):

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                DELETE FROM income_records
                WHERE income_id = %s;
            """, (income_id,))

        connection.commit()
        return True

    except Exception as error:

        if connection:
            connection.rollback()

        st.error(f"Unable to delete income: {error}")
        return False

    finally:

        if connection:
            connection.close()


# ==========================================================
# LOAD EXPENSES
# ==========================================================

def load_expenses():

    connection = None

    try:
        connection = get_connection()

        query = """
            SELECT
                date,
                SUM(amount) AS total_expense
            FROM transactions
            GROUP BY date
            ORDER BY date;
        """

        df = pd.read_sql_query(query, connection)

        if not df.empty:

            df["date"] = pd.to_datetime(df["date"])

            df["total_expense"] = pd.to_numeric(
                df["total_expense"]
            )

        return df

    except Exception as error:

        st.error(f"Unable to load expense records: {error}")
        return pd.DataFrame()

    finally:

        if connection:
            connection.close()


# ==========================================================
# INITIALIZE APPLICATION
# ==========================================================

if not initialize_income_table():
    st.stop()


# ==========================================================
# PAGE HEADER
# ==========================================================

st.title("Income & Cash Flow Management")

st.markdown("""
<p style="
    color: #94A3B8;
    font-size: 14px;
    letter-spacing: 1.5px;
    font-weight: 600;
">
    PERSONAL FINANCIAL MANAGEMENT
</p>
""", unsafe_allow_html=True)

st.write(
    "Track income, monitor expenses and understand "
    "your monthly cash flow."
)

st.divider()


# ==========================================================
# ADD INCOME FORM
# ==========================================================

st.subheader("Add Income Record")

income_sources = [
    "Salary",
    "Freelance",
    "Business",
    "Investment",
    "Rental Income",
    "Interest",
    "Other"
]

payment_methods = [
    "UPI",
    "Cash",
    "Bank Transfer",
    "Credit Card",
    "Debit Card",
    "Other"
]

with st.form("add_income_form"):

    col1, col2 = st.columns(2)

    with col1:

        income_date = st.date_input(
            "Income Date",
            value=date.today(),
            max_value=date.today(),
            format="YYYY/MM/DD"
        )

        income_amount = st.number_input(
            "Income Amount (₹)",
            min_value=1.0,
            max_value=100000000.0,
            value=10000.0,
            step=500.0
        )

        income_source = st.selectbox(
            "Income Source",
            income_sources
        )

    with col2:

        payment_method = st.selectbox(
            "Payment Method",
            payment_methods
        )

        description = st.text_input(
            "Description",
            placeholder="Example: November salary"
        )

    add_clicked = st.form_submit_button(
        "Add Income",
        use_container_width=True
    )

    if add_clicked:

        if add_income(
            income_date,
            income_amount,
            income_source,
            description.strip(),
            payment_method
        ):

            st.success("Income record added successfully.")
            st.rerun()


st.divider()


# ==========================================================
# LOAD DATA
# ==========================================================

income_df = load_income_records()
expense_df = load_expenses()

if income_df.empty:

    st.info(
        "No income records found. Add your first income record above "
        "to begin cash flow analysis."
    )

    st.stop()


# ==========================================================
# MONTH FILTER
# ==========================================================

st.subheader("Cash Flow Overview")

available_months = sorted(
    income_df["income_date"].dt.to_period("M").unique(),
    reverse=True
)

selected_period = st.selectbox(
    "Select Month",
    options=available_months,
    format_func=lambda period: period.strftime("%B %Y")
)

month_start = selected_period.start_time
month_end = selected_period.end_time

monthly_income_df = income_df[
    (income_df["income_date"] >= month_start)
    & (income_df["income_date"] <= month_end)
].copy()

if not expense_df.empty:

    monthly_expense_df = expense_df[
        (expense_df["date"] >= month_start)
        & (expense_df["date"] <= month_end)
    ].copy()

else:

    monthly_expense_df = pd.DataFrame(
        columns=["date", "total_expense"]
    )


# ==========================================================
# CALCULATE FINANCIAL METRICS
# ==========================================================

total_income = float(
    monthly_income_df["amount"].sum()
)

total_expenses = float(
    monthly_expense_df["total_expense"].sum()
)

net_cash_flow = total_income - total_expenses

savings_rate = (
    net_cash_flow / total_income * 100
    if total_income > 0
    else 0
)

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
    "Net Cash Flow",
    f"₹{net_cash_flow:,.2f}",
    delta=(
        "Positive cash flow"
        if net_cash_flow >= 0
        else "Negative cash flow"
    ),
    delta_color=(
        "normal"
        if net_cash_flow >= 0
        else "inverse"
    )
)

col4.metric(
    "Savings Rate",
    f"{savings_rate:.1f}%"
)


# ==========================================================
# CASH FLOW STATUS
# ==========================================================

if net_cash_flow > 0:

    st.success(
        f"You have a positive cash flow of "
        f"₹{net_cash_flow:,.2f} for this month."
    )

elif net_cash_flow < 0:

    st.error(
        f"Your expenses exceed your recorded income by "
        f"₹{abs(net_cash_flow):,.2f}."
    )

else:

    st.info(
        "Your recorded income and expenses are equal."
    )


st.caption(
    "Savings rate is calculated as "
    "(Income − Expenses) ÷ Income × 100. "
    "It is based only on records entered in FinSight."
)

st.divider()


# ==========================================================
# INCOME SOURCE ANALYSIS
# ==========================================================

st.subheader("Income Source Analysis")

source_analysis = (
    monthly_income_df
    .groupby("source", as_index=False)
    .agg(total_income=("amount", "sum"))
    .sort_values("total_income", ascending=False)
)

col1, col2 = st.columns(2)

with col1:

    fig_source = px.pie(
        source_analysis,
        names="source",
        values="total_income",
        hole=0.55,
        title="Income Distribution by Source",
        template="plotly_dark",
        color_discrete_sequence=[
            "#2DD4BF",
            "#60A5FA",
            "#F59E0B",
            "#A78BFA",
            "#F472B6",
            "#94A3B8"
        ]
    )

    fig_source.update_layout(
        paper_bgcolor="#1E293B",
        plot_bgcolor="#1E293B",
        font={"color": "#E2E8F0"}
    )

    st.plotly_chart(
        fig_source,
        use_container_width=True
    )

with col2:

    fig_bar = px.bar(
        source_analysis,
        x="source",
        y="total_income",
        title="Income by Source",
        labels={
            "source": "Income Source",
            "total_income": "Income (₹)"
        },
        color="source",
        template="plotly_dark"
    )

    fig_bar.update_layout(
        paper_bgcolor="#1E293B",
        plot_bgcolor="#1E293B",
        font={"color": "#E2E8F0"},
        showlegend=False
    )

    st.plotly_chart(
        fig_bar,
        use_container_width=True
    )


# ==========================================================
# MONTHLY CASH FLOW TREND
# ==========================================================

st.divider()

st.subheader("Monthly Cash Flow Trend")

income_trend = (
    income_df
    .assign(
        month=income_df["income_date"].dt.to_period("M")
    )
    .groupby("month", as_index=False)
    .agg(total_income=("amount", "sum"))
)

if not expense_df.empty:

    expense_trend = (
        expense_df
        .assign(
            month=expense_df["date"].dt.to_period("M")
        )
        .groupby("month", as_index=False)
        .agg(total_expenses=("total_expense", "sum"))
    )

else:

    expense_trend = pd.DataFrame(
        columns=["month", "total_expenses"]
    )

cashflow_trend = pd.merge(
    income_trend,
    expense_trend,
    on="month",
    how="outer"
).fillna(0)

cashflow_trend["net_cash_flow"] = (
    cashflow_trend["total_income"]
    - cashflow_trend["total_expenses"]
)

cashflow_trend = cashflow_trend.sort_values("month")

cashflow_trend["month_label"] = (
    cashflow_trend["month"].astype(str)
)

trend_long = cashflow_trend.melt(
    id_vars="month_label",
    value_vars=[
        "total_income",
        "total_expenses",
        "net_cash_flow"
    ],
    var_name="Type",
    value_name="Amount"
)

trend_long["Type"] = trend_long["Type"].map({
    "total_income": "Income",
    "total_expenses": "Expenses",
    "net_cash_flow": "Net Cash Flow"
})

fig_trend = px.line(
    trend_long,
    x="month_label",
    y="Amount",
    color="Type",
    markers=True,
    title="Monthly Income, Expenses and Net Cash Flow",
    labels={
        "month_label": "Month",
        "Amount": "Amount (₹)"
    },
    color_discrete_map={
        "Income": "#2DD4BF",
        "Expenses": "#F59E0B",
        "Net Cash Flow": "#60A5FA"
    },
    template="plotly_dark"
)

fig_trend.update_layout(
    paper_bgcolor="#1E293B",
    plot_bgcolor="#1E293B",
    font={"color": "#E2E8F0"},
    hovermode="x unified"
)

st.plotly_chart(
    fig_trend,
    use_container_width=True
)


# ==========================================================
# MONTHLY CASH FLOW TABLE
# ==========================================================

st.subheader("Monthly Financial Summary")

summary_df = cashflow_trend[
    [
        "month_label",
        "total_income",
        "total_expenses",
        "net_cash_flow"
    ]
].copy()

summary_df = summary_df.rename(
    columns={
        "month_label": "Month",
        "total_income": "Income",
        "total_expenses": "Expenses",
        "net_cash_flow": "Net Cash Flow"
    }
)

st.dataframe(
    summary_df,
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
        "Net Cash Flow": st.column_config.NumberColumn(
            "Net Cash Flow",
            format="₹%.2f"
        )
    }
)


# ==========================================================
# INCOME RECORDS
# ==========================================================

st.divider()

st.subheader("Income Records")

st.caption(
    f"Showing {len(monthly_income_df)} income records "
    f"for {selected_period.strftime('%B %Y')}."
)

display_income = monthly_income_df[
    [
        "income_id",
        "income_date",
        "source",
        "description",
        "payment_method",
        "amount"
    ]
].copy()

display_income = display_income.rename(
    columns={
        "income_id": "ID",
        "income_date": "Date",
        "source": "Source",
        "description": "Description",
        "payment_method": "Payment Method",
        "amount": "Amount"
    }
)

st.dataframe(
    display_income,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Date": st.column_config.DateColumn(
            "Date",
            format="DD MMM YYYY"
        ),
        "Amount": st.column_config.NumberColumn(
            "Amount",
            format="₹%.2f"
        )
    }
)


# ==========================================================
# UPDATE INCOME RECORD
# ==========================================================

st.divider()

st.subheader("Edit Income Record")

income_ids = monthly_income_df["income_id"].astype(int).tolist()

selected_income_id = st.selectbox(
    "Select Income Record",
    options=income_ids,
    format_func=lambda income_id: (
        f"#{income_id} - "
        f"{monthly_income_df.loc[
            monthly_income_df['income_id'] == income_id,
            'source'
        ].iloc[0].title()}"
    )
)

selected_record = monthly_income_df[
    monthly_income_df["income_id"] == selected_income_id
].iloc[0]

with st.form("edit_income_form"):

    edit_date = st.date_input(
        "Income Date",
        value=selected_record["income_date"].date(),
        format="YYYY/MM/DD",
        key="edit_income_date"
    )

    edit_amount = st.number_input(
        "Income Amount (₹)",
        min_value=1.0,
        max_value=100000000.0,
        value=float(selected_record["amount"]),
        step=500.0,
        key="edit_income_amount"
    )

    edit_source = st.selectbox(
        "Income Source",
        income_sources,
        index=(
            income_sources.index(selected_record["source"])
            if selected_record["source"] in income_sources
            else income_sources.index("Other")
        ),
        key="edit_income_source"
    )

    edit_description = st.text_input(
        "Description",
        value=selected_record["description"] or "",
        key="edit_income_description"
    )

    edit_payment_method = st.selectbox(
        "Payment Method",
        payment_methods,
        index=(
            payment_methods.index(selected_record["payment_method"])
            if selected_record["payment_method"] in payment_methods
            else payment_methods.index("Other")
        ),
        key="edit_income_payment"
    )

    update_clicked = st.form_submit_button(
        "Update Income Record",
        use_container_width=True
    )

    if update_clicked:

        if update_income(
            selected_income_id,
            edit_date,
            edit_amount,
            edit_source,
            edit_description.strip(),
            edit_payment_method
        ):

            st.success("Income record updated successfully.")
            st.rerun()


# ==========================================================
# DELETE INCOME RECORD
# ==========================================================

st.subheader("Delete Income Record")

confirm_delete = st.checkbox(
    "I confirm that I want to delete the selected income record."
)

if st.button(
    "Delete Selected Income",
    disabled=not confirm_delete
):

    if delete_income(selected_income_id):

        st.success("Income record deleted successfully.")
        st.rerun()


# ==========================================================
# DOWNLOAD REPORT
# ==========================================================

st.divider()

st.subheader("Export Cash Flow Report")

export_df = cashflow_trend[
    [
        "month_label",
        "total_income",
        "total_expenses",
        "net_cash_flow"
    ]
].copy()

export_df = export_df.rename(
    columns={
        "month_label": "Month",
        "total_income": "Income",
        "total_expenses": "Expenses",
        "net_cash_flow": "Net Cash Flow"
    }
)

st.download_button(
    label="Download Cash Flow Report",
    data=export_df.to_csv(
        index=False
    ).encode("utf-8"),
    file_name="finsight_cashflow_report.csv",
    mime="text/csv"
)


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
    Income Management & Cash Flow Analysis
    <br>
    Powered by Python, PostgreSQL, Pandas and Streamlit
</div>
""", unsafe_allow_html=True)
