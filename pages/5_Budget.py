
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date

from database import get_connection


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="FinSight | Budget Management",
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
# DATABASE SETUP
# ==========================================================

def initialize_budget_table():

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS budgets (
                    budget_id SERIAL PRIMARY KEY,
                    budget_month DATE NOT NULL,
                    category VARCHAR(100) NOT NULL,
                    budget_amount NUMERIC(12, 2) NOT NULL
                        CHECK (budget_amount > 0),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    CONSTRAINT unique_month_category
                        UNIQUE (budget_month, category)
                );
            """)

        connection.commit()
        return True

    except Exception as error:

        if connection:
            connection.rollback()

        st.error(f"Database setup error: {error}")
        return False

    finally:

        if connection:
            connection.close()


# ==========================================================
# LOAD CATEGORIES
# ==========================================================

def load_categories():

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT DISTINCT LOWER(TRIM(category))
                FROM transactions
                WHERE category IS NOT NULL
                  AND TRIM(category) <> ''
                ORDER BY 1;
            """)

            # Keep lowercase values internally.
            # The dropdown displays them in Title Case.
            return [
                row[0].strip().lower()
                for row in cursor.fetchall()
            ]

    except Exception as error:

        st.error(f"Unable to load categories: {error}")
        return []

    finally:

        if connection:
            connection.close()


# ==========================================================
# LOAD MONTHLY BUDGETS
# ==========================================================

def load_budgets(month_start):

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    budget_id,
                    category,
                    budget_amount
                FROM budgets
                WHERE budget_month = %s
                ORDER BY category;
            """, (month_start,))

            rows = cursor.fetchall()

        return pd.DataFrame(
            rows,
            columns=[
                "budget_id",
                "category",
                "budget_amount"
            ]
        )

    except Exception as error:

        st.error(f"Unable to load budgets: {error}")
        return pd.DataFrame(
            columns=[
                "budget_id",
                "category",
                "budget_amount"
            ]
        )

    finally:

        if connection:
            connection.close()


# ==========================================================
# LOAD MONTHLY ACTUAL EXPENSES
# ==========================================================

def load_monthly_expenses(month_start, month_end):

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    LOWER(TRIM(category)) AS category,
                    SUM(amount) AS actual_expense
                FROM transactions
                WHERE date >= %s
                  AND date < %s
                GROUP BY LOWER(TRIM(category))
                ORDER BY category;
            """, (month_start, month_end))

            rows = cursor.fetchall()

        return pd.DataFrame(
            rows,
            columns=[
                "category",
                "actual_expense"
            ]
        )

    except Exception as error:

        st.error(f"Unable to load expenses: {error}")
        return pd.DataFrame(
            columns=[
                "category",
                "actual_expense"
            ]
        )

    finally:

        if connection:
            connection.close()


# ==========================================================
# SAVE OR UPDATE BUDGET
# ==========================================================

def save_budget(month_start, category, amount):

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                INSERT INTO budgets (
                    budget_month,
                    category,
                    budget_amount
                )
                VALUES (%s, %s, %s)

                ON CONFLICT (
                    budget_month,
                    category
                )

                DO UPDATE SET
                    budget_amount = EXCLUDED.budget_amount,
                    updated_at = CURRENT_TIMESTAMP;
            """, (
                month_start,
                category,
                amount
            ))

        connection.commit()
        return True

    except Exception as error:

        if connection:
            connection.rollback()

        st.error(f"Unable to save budget: {error}")
        return False

    finally:

        if connection:
            connection.close()


# ==========================================================
# DELETE BUDGET
# ==========================================================

def delete_budget(budget_id):

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                DELETE FROM budgets
                WHERE budget_id = %s;
            """, (budget_id,))

        connection.commit()
        return True

    except Exception as error:

        if connection:
            connection.rollback()

        st.error(f"Unable to delete budget: {error}")
        return False

    finally:

        if connection:
            connection.close()


# ==========================================================
# INITIALIZE APPLICATION
# ==========================================================

if not initialize_budget_table():
    st.stop()


# ==========================================================
# HEADER
# ==========================================================

st.title("Budget Management")

st.markdown("""
<p style="
    color: #94A3B8;
    font-size: 14px;
    letter-spacing: 1.5px;
    font-weight: 600;
">
    PERSONAL FINANCIAL PLANNING
</p>
""", unsafe_allow_html=True)

st.write(
    "Plan monthly budgets, monitor category-wise expenses "
    "and identify overspending."
)

st.divider()


# ==========================================================
# MONTH SELECTION
# ==========================================================

st.subheader("Select Budget Month")

selected_month = st.date_input(
    "Budget month",
    value=date.today().replace(day=1),
    format="YYYY/MM/DD"
)

month_start = selected_month.replace(day=1)

next_month = (
    pd.Timestamp(month_start) + pd.offsets.MonthBegin(1)
).date()


# ==========================================================
# LOAD DATA
# ==========================================================

categories = load_categories()

budget_df = load_budgets(month_start)

expense_df = load_monthly_expenses(
    month_start,
    next_month
)

if not budget_df.empty:

    budget_df["category"] = (
        budget_df["category"].str.strip().str.lower()
    )

    budget_df["budget_amount"] = pd.to_numeric(
        budget_df["budget_amount"],
        errors="coerce"
    ).fillna(0)

if not expense_df.empty:

    expense_df["category"] = (
        expense_df["category"].str.strip().str.lower()
    )

    expense_df["actual_expense"] = pd.to_numeric(
        expense_df["actual_expense"],
        errors="coerce"
    ).fillna(0)


# ==========================================================
# ADD / UPDATE BUDGET
# ==========================================================

st.subheader("Set Monthly Category Budget")

category_options = categories + ["Add New Category"]

with st.form("budget_form"):

    selected_category = st.selectbox(
        "Select Expense Category",
        options=category_options,
        format_func=lambda value: (
            "Add New Category"
            if value == "Add New Category"
            else value.title()
        )
    )

    new_category = ""

    if selected_category == "Add New Category":

        new_category = st.text_input(
            "Enter New Category",
            placeholder="Example: Education"
        )

    existing_amount = 5000.0

    if selected_category != "Add New Category":

        existing = budget_df[
            budget_df["category"]
            == selected_category.strip().lower()
        ]

        if not existing.empty:

            existing_amount = float(
                existing.iloc[0]["budget_amount"]
            )

    budget_amount = st.number_input(
        "Monthly Budget Amount (₹)",
        min_value=1.0,
        max_value=10000000.0,
        value=existing_amount,
        step=500.0
    )

    save_clicked = st.form_submit_button(
        "Save / Update Budget",
        use_container_width=True
    )

    if save_clicked:

        if selected_category == "Add New Category":

            category_to_save = new_category.strip().lower()

        else:

            category_to_save = (
                selected_category.strip().lower()
            )

        if not category_to_save:

            st.error("Please enter a valid category.")

        elif save_budget(
            month_start,
            category_to_save,
            budget_amount
        ):

            st.success(
                f"Budget saved for {category_to_save.title()}."
            )

            st.rerun()


st.caption(
    "Saving a budget for an existing category and month "
    "updates its previous limit."
)

st.divider()


# ==========================================================
# BUDGET SUMMARY
# ==========================================================

st.subheader("Monthly Budget Overview")

if budget_df.empty:

    st.info(
        "No budgets have been created for this month. "
        "Use the form above to set your first budget."
    )

    st.stop()


total_budget = float(
    budget_df["budget_amount"].sum()
)

budget_analysis = budget_df.merge(
    expense_df,
    on="category",
    how="left"
)

budget_analysis["actual_expense"] = (
    budget_analysis["actual_expense"]
    .fillna(0)
)

total_spent = float(
    budget_analysis["actual_expense"].sum()
)

remaining_budget = total_budget - total_spent

overall_usage = (
    (total_spent / total_budget) * 100
    if total_budget > 0
    else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Budget",
    f"₹{total_budget:,.2f}"
)

col2.metric(
    "Total Spent",
    f"₹{total_spent:,.2f}"
)

col3.metric(
    "Remaining Budget",
    f"₹{remaining_budget:,.2f}",
    delta=(
        "Within budget"
        if remaining_budget >= 0
        else "Overspent"
    ),
    delta_color=(
        "normal"
        if remaining_budget >= 0
        else "inverse"
    )
)

col4.metric(
    "Budget Utilization",
    f"{overall_usage:.1f}%"
)


# ==========================================================
# OVERALL BUDGET PROGRESS
# ==========================================================

st.markdown("#### Overall Budget Progress")

st.progress(
    min(max(overall_usage / 100, 0.0), 1.0)
)

st.caption(
    f"₹{total_spent:,.2f} spent out of "
    f"₹{total_budget:,.2f} allocated."
)

if remaining_budget < 0:

    st.error(
        f"Your total spending exceeds the monthly budget "
        f"by ₹{abs(remaining_budget):,.2f}."
    )

elif overall_usage >= 80:

    st.warning(
        "You have used at least 80% of your total monthly budget."
    )

else:

    st.success(
        "Your total spending is currently within the allocated budget."
    )

st.divider()


# ==========================================================
# CATEGORY-WISE BUDGET TRACKING
# ==========================================================

st.subheader("Category-wise Budget Tracking")

budget_analysis["remaining"] = (
    budget_analysis["budget_amount"]
    - budget_analysis["actual_expense"]
)

budget_analysis["utilization"] = (
    budget_analysis["actual_expense"]
    / budget_analysis["budget_amount"]
) * 100

for _, row in budget_analysis.iterrows():

    category_name = row["category"].title()

    budget_value = float(row["budget_amount"])
    spent_value = float(row["actual_expense"])
    remaining_value = float(row["remaining"])
    utilization = float(row["utilization"])

    st.markdown(f"#### {category_name}")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Budget",
        f"₹{budget_value:,.2f}"
    )

    col2.metric(
        "Spent",
        f"₹{spent_value:,.2f}"
    )

    col3.metric(
        "Remaining",
        f"₹{remaining_value:,.2f}"
    )

    st.progress(
        min(max(utilization / 100, 0.0), 1.0)
    )

    st.caption(
        f"Budget used: {utilization:.1f}%"
    )

    if remaining_value < 0:

        st.error(
            f"Overspending by ₹{abs(remaining_value):,.2f}."
        )

    elif utilization >= 80:

        st.warning(
            "You are approaching your budget limit."
        )

    else:

        st.success(
            "Spending is within the category budget."
        )

    st.divider()


# ==========================================================
# BUDGET DETAILS TABLE
# ==========================================================

st.subheader("Budget Details")

display_df = budget_analysis[
    [
        "category",
        "budget_amount",
        "actual_expense",
        "remaining",
        "utilization"
    ]
].copy()

display_df["category"] = (
    display_df["category"].str.title()
)

display_df = display_df.rename(
    columns={
        "category": "Category",
        "budget_amount": "Budget",
        "actual_expense": "Actual Spending",
        "remaining": "Remaining",
        "utilization": "Utilization (%)"
    }
)

st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Budget": st.column_config.NumberColumn(
            "Budget",
            format="₹%.2f"
        ),
        "Actual Spending": st.column_config.NumberColumn(
            "Actual Spending",
            format="₹%.2f"
        ),
        "Remaining": st.column_config.NumberColumn(
            "Remaining",
            format="₹%.2f"
        ),
        "Utilization (%)": st.column_config.NumberColumn(
            "Utilization",
            format="%.1f%%"
        )
    }
)


# ==========================================================
# BUDGET VISUALIZATION
# ==========================================================

st.subheader("Budget vs Actual Spending")

chart_df = budget_analysis[
    ["category", "budget_amount", "actual_expense"]
].copy()

chart_df = chart_df.rename(
    columns={
        "category": "Category",
        "budget_amount": "Budget",
        "actual_expense": "Actual Spending"
    }
)

chart_df["Category"] = (
    chart_df["Category"].str.title()
)

chart_long = chart_df.melt(
    id_vars="Category",
    value_vars=["Budget", "Actual Spending"],
    var_name="Type",
    value_name="Amount"
)

fig = px.bar(
    chart_long,
    x="Category",
    y="Amount",
    color="Type",
    barmode="group",
    title="Monthly Budget vs Actual Expenses",
    labels={
        "Amount": "Amount (₹)",
        "Category": "Expense Category"
    },
    color_discrete_map={
        "Budget": "#2DD4BF",
        "Actual Spending": "#F59E0B"
    },
    template="plotly_dark"
)

fig.update_layout(
    paper_bgcolor="#1E293B",
    plot_bgcolor="#1E293B",
    font={"color": "#E2E8F0"},
    margin={"l": 20, "r": 20, "t": 60, "b": 30}
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()


# ==========================================================
# UPDATE / DELETE EXISTING BUDGETS
# ==========================================================

st.subheader("Manage Existing Budgets")

st.caption(
    "Choose a category below to update or delete its budget."
)

for _, row in budget_df.iterrows():

    budget_id = int(row["budget_id"])
    category = row["category"].title()
    amount = float(row["budget_amount"])

    col1, col2, col3 = st.columns([3, 2, 1])

    col1.write(f"**{category}**")
    col2.write(f"₹{amount:,.2f}")

    if col3.button(
        "Delete",
        key=f"delete_budget_{budget_id}"
    ):

        if delete_budget(budget_id):

            st.success(
                f"{category} budget deleted."
            )

            st.rerun()


# ==========================================================
# DOWNLOAD BUDGET REPORT
# ==========================================================

st.divider()

st.subheader("Export Budget Report")

report = budget_analysis[
    [
        "category",
        "budget_amount",
        "actual_expense",
        "remaining",
        "utilization"
    ]
].copy()

report["month"] = month_start

report = report[
    [
        "month",
        "category",
        "budget_amount",
        "actual_expense",
        "remaining",
        "utilization"
    ]
]

st.download_button(
    label="Download Budget Report",
    data=report.to_csv(
        index=False
    ).encode("utf-8"),
    file_name=f"finsight_budget_{month_start}.csv",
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
    Personal Budget Management
    <br>
    Powered by Python, PostgreSQL, Pandas and Streamlit
</div>
""", unsafe_allow_html=True)
