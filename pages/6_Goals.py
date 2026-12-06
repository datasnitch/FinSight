
import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import date
from database import get_connection


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="FinSight | Savings Goals",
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

def initialize_tables():

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS financial_goals (
                    goal_id SERIAL PRIMARY KEY,
                    goal_name VARCHAR(150) NOT NULL,
                    target_amount NUMERIC(12, 2) NOT NULL
                        CHECK (target_amount > 0),
                    target_date DATE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS goal_contributions (
                    contribution_id SERIAL PRIMARY KEY,
                    goal_id INTEGER NOT NULL
                        REFERENCES financial_goals(goal_id)
                        ON DELETE CASCADE,
                    amount NUMERIC(12, 2) NOT NULL
                        CHECK (amount > 0),
                    contribution_date DATE NOT NULL,
                    note VARCHAR(255),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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
# LOAD GOALS
# ==========================================================

def load_goals():

    connection = None

    try:
        connection = get_connection()

        query = """
            SELECT
                g.goal_id,
                g.goal_name,
                g.target_amount,
                g.target_date,
                COALESCE(SUM(c.amount), 0) AS saved_amount,
                COUNT(c.contribution_id) AS contribution_count
            FROM financial_goals g
            LEFT JOIN goal_contributions c
                ON g.goal_id = c.goal_id
            GROUP BY
                g.goal_id,
                g.goal_name,
                g.target_amount,
                g.target_date
            ORDER BY g.target_date;
        """

        df = pd.read_sql_query(query, connection)

        if not df.empty:

            df["target_amount"] = pd.to_numeric(
                df["target_amount"]
            )

            df["saved_amount"] = pd.to_numeric(
                df["saved_amount"]
            )

            df["target_date"] = pd.to_datetime(
                df["target_date"]
            ).dt.date

        return df

    except Exception as error:

        st.error(f"Unable to load goals: {error}")

        return pd.DataFrame()

    finally:

        if connection:
            connection.close()


# ==========================================================
# CREATE GOAL
# ==========================================================

def create_goal(
    goal_name,
    target_amount,
    target_date,
    initial_amount
):

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                INSERT INTO financial_goals (
                    goal_name,
                    target_amount,
                    target_date
                )
                VALUES (%s, %s, %s)
                RETURNING goal_id;
            """, (
                goal_name,
                target_amount,
                target_date
            ))

            goal_id = cursor.fetchone()[0]

            if initial_amount > 0:

                cursor.execute("""
                    INSERT INTO goal_contributions (
                        goal_id,
                        amount,
                        contribution_date,
                        note
                    )
                    VALUES (%s, %s, %s, %s);
                """, (
                    goal_id,
                    initial_amount,
                    date.today(),
                    "Initial savings"
                ))

        connection.commit()
        return True

    except Exception as error:

        if connection:
            connection.rollback()

        st.error(f"Unable to create goal: {error}")
        return False

    finally:

        if connection:
            connection.close()


# ==========================================================
# ADD CONTRIBUTION
# ==========================================================

def add_contribution(
    goal_id,
    amount,
    contribution_date,
    note
):

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                INSERT INTO goal_contributions (
                    goal_id,
                    amount,
                    contribution_date,
                    note
                )
                VALUES (%s, %s, %s, %s);
            """, (
                goal_id,
                amount,
                contribution_date,
                note
            ))

        connection.commit()
        return True

    except Exception as error:

        if connection:
            connection.rollback()

        st.error(f"Unable to add contribution: {error}")
        return False

    finally:

        if connection:
            connection.close()


# ==========================================================
# UPDATE GOAL
# ==========================================================

def update_goal(
    goal_id,
    goal_name,
    target_amount,
    target_date
):

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                UPDATE financial_goals
                SET
                    goal_name = %s,
                    target_amount = %s,
                    target_date = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE goal_id = %s;
            """, (
                goal_name,
                target_amount,
                target_date,
                goal_id
            ))

        connection.commit()
        return True

    except Exception as error:

        if connection:
            connection.rollback()

        st.error(f"Unable to update goal: {error}")
        return False

    finally:

        if connection:
            connection.close()


# ==========================================================
# DELETE GOAL
# ==========================================================

def delete_goal(goal_id):

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                DELETE FROM financial_goals
                WHERE goal_id = %s;
            """, (goal_id,))

        connection.commit()
        return True

    except Exception as error:

        if connection:
            connection.rollback()

        st.error(f"Unable to delete goal: {error}")
        return False

    finally:

        if connection:
            connection.close()


# ==========================================================
# LOAD CONTRIBUTION HISTORY
# ==========================================================

def load_contributions(goal_id):

    connection = None

    try:
        connection = get_connection()

        query = """
            SELECT
                contribution_date,
                amount,
                note
            FROM goal_contributions
            WHERE goal_id = %s
            ORDER BY contribution_date DESC,
                     contribution_id DESC;
        """

        df = pd.read_sql_query(
            query,
            connection,
            params=(goal_id,)
        )

        return df

    except Exception as error:

        st.error(f"Unable to load contribution history: {error}")
        return pd.DataFrame()

    finally:

        if connection:
            connection.close()


# ==========================================================
# INITIALIZE APPLICATION
# ==========================================================

if not initialize_tables():
    st.stop()


# ==========================================================
# PAGE HEADER
# ==========================================================

st.title("Financial Goals & Savings")

st.markdown("""
<p style="
    color: #94A3B8;
    font-size: 14px;
    letter-spacing: 1.5px;
    font-weight: 600;
">
    FINANCIAL GOAL PLANNING
</p>
""", unsafe_allow_html=True)

st.write(
    "Create savings goals, record contributions and "
    "track your progress toward financial milestones."
)

st.divider()


# ==========================================================
# CREATE NEW GOAL
# ==========================================================

st.subheader("Create a New Financial Goal")

with st.form("create_goal_form"):

    goal_name = st.text_input(
        "Goal Name",
        placeholder="Example: Emergency Fund"
    )

    col1, col2 = st.columns(2)

    with col1:

        target_amount = st.number_input(
            "Target Amount (₹)",
            min_value=1.0,
            max_value=100000000.0,
            value=50000.0,
            step=1000.0
        )

    with col2:

        target_date = st.date_input(
            "Target Completion Date",
            value=date.today().replace(
                year=date.today().year + 1
            ),
            min_value=date.today(),
            format="YYYY/MM/DD"
        )

    initial_amount = st.number_input(
        "Already Saved (₹)",
        min_value=0.0,
        max_value=100000000.0,
        value=0.0,
        step=500.0
    )

    create_clicked = st.form_submit_button(
        "Create Financial Goal",
        use_container_width=True
    )

    if create_clicked:

        if not goal_name.strip():

            st.error("Please enter a goal name.")

        elif initial_amount > target_amount:

            st.error(
                "Initial savings cannot exceed the target amount."
            )

        elif create_goal(
            goal_name.strip(),
            target_amount,
            target_date,
            initial_amount
        ):

            st.success(
                f"Financial goal '{goal_name.strip()}' created successfully."
            )

            st.rerun()


st.divider()


# ==========================================================
# LOAD GOAL DATA
# ==========================================================

goals_df = load_goals()

st.subheader("Savings Overview")

if goals_df.empty:

    st.info(
        "No financial goals found. Create your first goal above "
        "to start tracking your savings."
    )

    st.stop()


# ==========================================================
# CALCULATE OVERALL METRICS
# ==========================================================

total_targets = float(
    goals_df["target_amount"].sum()
)

total_saved = float(
    goals_df["saved_amount"].sum()
)

total_remaining = max(
    total_targets - total_saved,
    0
)

overall_progress = (
    total_saved / total_targets * 100
    if total_targets > 0
    else 0
)

completed_goals = int(
    (goals_df["saved_amount"] >= goals_df["target_amount"]).sum()
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Goal Amount",
    f"₹{total_targets:,.2f}"
)

col2.metric(
    "Total Saved",
    f"₹{total_saved:,.2f}"
)

col3.metric(
    "Amount Remaining",
    f"₹{total_remaining:,.2f}"
)

col4.metric(
    "Completed Goals",
    f"{completed_goals}/{len(goals_df)}"
)


# ==========================================================
# OVERALL SAVINGS PROGRESS
# ==========================================================

st.markdown("#### Overall Savings Progress")

st.progress(
    min(max(overall_progress / 100, 0.0), 1.0)
)

st.caption(
    f"Overall progress: {overall_progress:.1f}%"
)

st.divider()


# ==========================================================
# INDIVIDUAL GOAL TRACKING
# ==========================================================

st.subheader("Your Financial Goals")

today = date.today()

for _, goal in goals_df.iterrows():

    goal_id = int(goal["goal_id"])
    name = goal["goal_name"]

    target = float(goal["target_amount"])
    saved = float(goal["saved_amount"])

    remaining = max(target - saved, 0)

    target_day = goal["target_date"]

    progress = (
        saved / target * 100
        if target > 0
        else 0
    )

    is_completed = saved >= target
    is_overdue = target_day < today and not is_completed

    with st.container(border=True):

        st.markdown(f"### {name}")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Target",
            f"₹{target:,.2f}"
        )

        col2.metric(
            "Saved",
            f"₹{saved:,.2f}"
        )

        col3.metric(
            "Remaining",
            f"₹{remaining:,.2f}"
        )

        st.progress(
            min(max(progress / 100, 0.0), 1.0)
        )

        st.caption(
            f"Completion: {progress:.1f}%"
        )

        if is_completed:

            st.success("Savings goal completed!")

        elif is_overdue:

            st.error(
                f"Target date passed: {target_day.strftime('%d %b %Y')}"
            )

        else:

            days_left = (target_day - today).days

            st.info(
                f"Target date: {target_day.strftime('%d %b %Y')} "
                f"({days_left} days remaining)"
            )

        st.caption(
            f"Total contributions: {int(goal['contribution_count'])}"
        )


# ==========================================================
# ADD SAVINGS CONTRIBUTION
# ==========================================================

st.divider()

st.subheader("Record a Savings Contribution")

goal_options = {
    int(row["goal_id"]): row["goal_name"]
    for _, row in goals_df.iterrows()
}

with st.form("contribution_form"):

    selected_goal_id = st.selectbox(
        "Select Financial Goal",
        options=list(goal_options.keys()),
        format_func=lambda goal_id: goal_options[goal_id]
    )

    contribution_amount = st.number_input(
        "Contribution Amount (₹)",
        min_value=1.0,
        max_value=10000000.0,
        value=500.0,
        step=100.0
    )

    contribution_date = st.date_input(
        "Contribution Date",
        value=today,
        max_value=today,
        format="YYYY/MM/DD"
    )

    contribution_note = st.text_input(
        "Note (Optional)",
        placeholder="Example: Monthly savings"
    )

    contribution_clicked = st.form_submit_button(
        "Add Contribution",
        use_container_width=True
    )

    if contribution_clicked:

        if add_contribution(
            selected_goal_id,
            contribution_amount,
            contribution_date,
            contribution_note.strip()
        ):

            st.success(
                f"₹{contribution_amount:,.2f} added successfully."
            )

            st.rerun()


# ==========================================================
# SAVINGS PROGRESS CHART
# ==========================================================

st.divider()

st.subheader("Goal-wise Savings Comparison")

chart_df = goals_df[
    [
        "goal_name",
        "target_amount",
        "saved_amount"
    ]
].copy()

chart_df = chart_df.rename(
    columns={
        "goal_name": "Goal",
        "target_amount": "Target Amount",
        "saved_amount": "Saved Amount"
    }
)

chart_long = chart_df.melt(
    id_vars="Goal",
    value_vars=[
        "Target Amount",
        "Saved Amount"
    ],
    var_name="Type",
    value_name="Amount"
)

fig = px.bar(
    chart_long,
    x="Goal",
    y="Amount",
    color="Type",
    barmode="group",
    title="Savings Target vs Current Savings",
    color_discrete_map={
        "Target Amount": "#2DD4BF",
        "Saved Amount": "#F59E0B"
    },
    template="plotly_dark"
)

fig.update_layout(
    paper_bgcolor="#1E293B",
    plot_bgcolor="#1E293B",
    font={"color": "#E2E8F0"},
    margin={
        "l": 20,
        "r": 20,
        "t": 60,
        "b": 30
    },
    yaxis_title="Amount (₹)",
    xaxis_title="Financial Goal"
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# ==========================================================
# CONTRIBUTION HISTORY
# ==========================================================

st.divider()

st.subheader("Contribution History")

history_goal_id = st.selectbox(
    "Select Goal to View Contribution History",
    options=list(goal_options.keys()),
    format_func=lambda goal_id: goal_options[goal_id],
    key="history_goal"
)

history_df = load_contributions(history_goal_id)

if history_df.empty:

    st.info(
        "No contributions have been recorded for this goal yet."
    )

else:

    history_df = history_df.rename(
        columns={
            "contribution_date": "Date",
            "amount": "Amount (₹)",
            "note": "Description"
        }
    )

    st.dataframe(
        history_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Date": st.column_config.DateColumn(
                "Date",
                format="DD MMM YYYY"
            ),
            "Amount (₹)": st.column_config.NumberColumn(
                "Amount (₹)",
                format="₹%.2f"
            )
        }
    )


# ==========================================================
# UPDATE / DELETE GOAL
# ==========================================================

st.divider()

st.subheader("Manage Financial Goals")

manage_goal_id = st.selectbox(
    "Select Goal",
    options=list(goal_options.keys()),
    format_func=lambda goal_id: goal_options[goal_id],
    key="manage_goal"
)

selected_goal = goals_df[
    goals_df["goal_id"] == manage_goal_id
].iloc[0]

with st.form("update_goal_form"):

    updated_name = st.text_input(
        "Goal Name",
        value=selected_goal["goal_name"]
    )

    updated_target = st.number_input(
        "Target Amount (₹)",
        min_value=1.0,
        max_value=100000000.0,
        value=float(selected_goal["target_amount"]),
        step=1000.0
    )

    updated_date = st.date_input(
        "Target Date",
        value=selected_goal["target_date"],
        format="YYYY/MM/DD"
    )

    update_clicked = st.form_submit_button(
        "Update Goal",
        use_container_width=True
    )

    if update_clicked:

        if not updated_name.strip():

            st.error("Goal name cannot be empty.")

        elif update_goal(
            manage_goal_id,
            updated_name.strip(),
            updated_target,
            updated_date
        ):

            st.success("Financial goal updated successfully.")
            st.rerun()


if st.button(
    "Delete Selected Goal",
    key="delete_selected_goal"
):

    if delete_goal(manage_goal_id):

        st.success(
            "Financial goal and its contribution history deleted."
        )

        st.rerun()


# ==========================================================
# DOWNLOAD SAVINGS REPORT
# ==========================================================

st.divider()

st.subheader("Export Financial Goals Report")

report_df = goals_df[
    [
        "goal_name",
        "target_amount",
        "saved_amount",
        "target_date",
        "contribution_count"
    ]
].copy()

report_df["remaining_amount"] = (
    report_df["target_amount"]
    - report_df["saved_amount"]
).clip(lower=0)

report_df["progress_percentage"] = (
    report_df["saved_amount"]
    / report_df["target_amount"]
    * 100
)

report_df = report_df.rename(
    columns={
        "goal_name": "Goal",
        "target_amount": "Target Amount",
        "saved_amount": "Saved Amount",
        "target_date": "Target Date",
        "contribution_count": "Contributions",
        "remaining_amount": "Remaining Amount",
        "progress_percentage": "Progress (%)"
    }
)

st.download_button(
    label="Download Savings Report",
    data=report_df.to_csv(
        index=False
    ).encode("utf-8"),
    file_name="finsight_savings_goals.csv",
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
    Financial Goals & Savings Tracker
    <br>
    Powered by Python, PostgreSQL, Pandas and Streamlit
</div>
""", unsafe_allow_html=True)
