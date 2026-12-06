
import streamlit as st
import pandas as pd
from datetime import date
from database import get_connection


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="FinSight | Transaction Management",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================================
# PROFESSIONAL THEME
# ==========================================================

st.markdown("""
<style>

/* Main application */

.stApp {
    background-color: #0F172A;
    color: #E2E8F0;
}

.block-container {
    padding-top: 2.5rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

/* Typography */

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

/* Hide heading anchor links */

a.anchor-link {
    display: none !important;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background-color: #111C30;
    border-right: 1px solid #26364D;
}

[data-testid="stSidebar"] * {
    color: #E2E8F0;
}

/* Metric cards */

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

/* Buttons */

.stButton > button,
.stFormSubmitButton > button {
    background-color: #2DD4BF;
    color: #0F172A !important;
    border: 1px solid #2DD4BF;
    border-radius: 8px;
    font-weight: 600;
    transition: 0.2s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background-color: #14B8A6;
    border-color: #14B8A6;
    color: #0F172A !important;
}

/* Input fields */

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    background-color: #1E293B !important;
    color: #FFFFFF !important;
    border: 1px solid #475569 !important;
    border-radius: 8px !important;
}

/* Select boxes */

.stSelectbox div[data-baseweb="select"] > div,
.stMultiSelect div[data-baseweb="select"] > div {
    background-color: #1E293B !important;
    color: #FFFFFF !important;
    border: 1px solid #475569 !important;
    border-radius: 8px !important;
}

/* Dropdown menu */

[data-baseweb="popover"],
[data-baseweb="menu"] {
    background-color: #1E293B !important;
}

[data-baseweb="menu"] * {
    color: #FFFFFF !important;
}

/* Forms */

[data-testid="stForm"] {
    background-color: #172438;
    border: 1px solid #334155;
    padding: 22px;
    border-radius: 12px;
}

/* Data tables */

[data-testid="stDataFrame"],
[data-testid="stTable"] {
    border: 1px solid #334155;
    border-radius: 10px;
}

/* Dividers */

hr {
    border-color: #334155 !important;
}

/* Alerts */

[data-testid="stAlert"] {
    border-radius: 10px;
}

/* Tabs */

.stTabs [aria-selected="true"] {
    color: #2DD4BF !important;
    border-bottom-color: #2DD4BF !important;
}

/* Hide Streamlit footer and menu */

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ==========================================================
# DATABASE FUNCTIONS
# ==========================================================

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
                df["amount"], errors="coerce"
            )

            df["date"] = pd.to_datetime(
                df["date"], errors="coerce"
            ).dt.date

        return df

    except Exception as error:
        st.error(f"Database error: {error}")
        return pd.DataFrame()

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


def add_transaction(
    transaction_date,
    amount,
    category,
    description,
    payment_method
):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO transactions
            (
                date,
                amount,
                category,
                description,
                payment_method
            )
            VALUES (%s, %s, %s, %s, %s)
            RETURNING transaction_id;
        """, (
            transaction_date,
            amount,
            category,
            description,
            payment_method
        ))

        transaction_id = cursor.fetchone()[0]
        connection.commit()

        return transaction_id

    except Exception:
        if connection is not None:
            connection.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


def update_transaction(
    transaction_id,
    transaction_date,
    amount,
    category,
    description,
    payment_method
):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE transactions
            SET
                date = %s,
                amount = %s,
                category = %s,
                description = %s,
                payment_method = %s
            WHERE transaction_id = %s;
        """, (
            transaction_date,
            amount,
            category,
            description,
            payment_method,
            transaction_id
        ))

        updated = cursor.rowcount
        connection.commit()

        return updated

    except Exception:
        if connection is not None:
            connection.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


def delete_transaction(transaction_id):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM transactions
            WHERE transaction_id = %s
            RETURNING transaction_id;
        """, (transaction_id,))

        deleted = cursor.fetchone()
        connection.commit()

        return deleted is not None

    except Exception:
        if connection is not None:
            connection.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================================
# APPLICATION HEADER
# ==========================================================

st.title("Transaction Management")

st.markdown("""
<p style="
    color: #94A3B8;
    font-size: 14px;
    letter-spacing: 1.5px;
    font-weight: 600;
    margin-top: -10px;
">
    FINANCIAL TRANSACTION CONTROL CENTRE
</p>
""", unsafe_allow_html=True)

st.write(
    "Add, view, search, update and manage your "
    "financial transactions."
)

st.divider()


# ==========================================================
# LOAD TRANSACTIONS
# ==========================================================

df = load_transactions()


# ==========================================================
# FINANCIAL SUMMARY
# ==========================================================

st.subheader("Financial Overview")

if not df.empty:

    total = float(df["amount"].sum())
    transaction_count = len(df)
    average = float(df["amount"].mean())
    highest = float(df["amount"].max())

else:

    total = 0
    transaction_count = 0
    average = 0
    highest = 0


col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Expenses",
        f"₹{total:,.2f}"
    )

with col2:
    st.metric(
        "Total Transactions",
        transaction_count
    )

with col3:
    st.metric(
        "Average Expense",
        f"₹{average:,.2f}"
    )

with col4:
    st.metric(
        "Highest Expense",
        f"₹{highest:,.2f}"
    )


st.divider()


# ==========================================================
# ADD NEW TRANSACTION
# ==========================================================

st.subheader("Add New Transaction")

with st.form("add_transaction_form", clear_on_submit=True):

    col1, col2 = st.columns(2)

    with col1:

        new_date = st.date_input(
            "Transaction Date",
            value=date.today(),
            max_value=date.today()
        )

        new_amount = st.number_input(
            "Amount (₹)",
            min_value=0.01,
            value=500.0,
            step=100.0,
            format="%.2f"
        )

        new_category = st.selectbox(
            "Category",
            [
                "Food",
                "Travel",
                "Shopping",
                "Education",
                "Bills",
                "Entertainment",
                "Healthcare",
                "Rent",
                "Other"
            ]
        )

    with col2:

        new_description = st.text_input(
            "Description",
            placeholder="Enter transaction description"
        )

        new_payment = st.selectbox(
            "Payment Method",
            [
                "UPI",
                "Cash",
                "Debit Card",
                "Credit Card",
                "Net Banking"
            ]
        )

    submitted = st.form_submit_button(
        "Save Transaction",
        use_container_width=True
    )

    if submitted:

        if not new_description.strip():

            st.error("Please enter a transaction description.")

        elif new_date > date.today():

            st.error("Transaction date cannot be in the future.")

        else:

            try:

                transaction_id = add_transaction(
                    new_date,
                    new_amount,
                    new_category,
                    new_description.strip(),
                    new_payment
                )

                st.success(
                    f"Transaction added successfully. ID: {transaction_id}"
                )

                st.rerun()

            except Exception as error:

                st.error(f"Unable to add transaction: {error}")


st.divider()


# ==========================================================
# SEARCH AND FILTER TRANSACTIONS
# ==========================================================

st.subheader("Search and Filter Transactions")

if not df.empty:

    col1, col2 = st.columns(2)

    with col1:

        search_text = st.text_input(
            "Search transactions",
            placeholder="Search category or description"
        )

    with col2:

        categories = ["All"] + sorted(
            df["category"].dropna().astype(str).unique().tolist(),
            key=str.lower
        )

        selected_category = st.selectbox(
            "Filter by Category",
            categories
        )

    filtered_df = df.copy()

    if search_text.strip():

        search = search_text.strip()

        category_match = filtered_df["category"].astype(
            str
        ).str.contains(
            search,
            case=False,
            na=False,
            regex=False
        )

        description_match = filtered_df["description"].astype(
            str
        ).str.contains(
            search,
            case=False,
            na=False,
            regex=False
        )

        filtered_df = filtered_df[
            category_match | description_match
        ]

    if selected_category != "All":

        filtered_df = filtered_df[
            filtered_df["category"] == selected_category
        ]

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "transaction_id": st.column_config.NumberColumn(
                "Transaction ID",
                format="%d"
            ),
            "date": st.column_config.DateColumn(
                "Date",
                format="DD MMM YYYY"
            ),
            "amount": st.column_config.NumberColumn(
                "Amount (₹)",
                format="₹%.2f"
            ),
            "category": "Category",
            "description": "Description",
            "payment_method": "Payment Method"
        }
    )

    st.caption(
        f"Showing {len(filtered_df)} of {len(df)} transactions"
    )

else:

    st.info("No transactions available. Add your first transaction above.")


st.divider()


# ==========================================================
# EDIT TRANSACTION
# ==========================================================

st.subheader("Edit Transaction")

if not df.empty:

    transaction_ids = df["transaction_id"].astype(int).tolist()

    selected_id = st.selectbox(
        "Select Transaction ID to Edit",
        transaction_ids,
        key="edit_transaction_id"
    )

    selected_row = df[
        df["transaction_id"] == selected_id
    ].iloc[0]

    with st.form("edit_transaction_form"):

        col1, col2 = st.columns(2)

        with col1:

            edit_date = st.date_input(
                "Transaction Date",
                value=selected_row["date"],
                max_value=date.today(),
                key=f"edit_date_{selected_id}"
            )

            edit_amount = st.number_input(
                "Amount (₹)",
                min_value=0.01,
                value=float(selected_row["amount"]),
                step=100.0,
                format="%.2f",
                key=f"edit_amount_{selected_id}"
            )

            edit_category = st.text_input(
                "Category",
                value=str(selected_row["category"]),
                key=f"edit_category_{selected_id}"
            )

        with col2:

            edit_description = st.text_input(
                "Description",
                value=str(selected_row["description"] or ""),
                key=f"edit_description_{selected_id}"
            )

            payment_options = [
                "UPI",
                "Cash",
                "Debit Card",
                "Credit Card",
                "Net Banking"
            ]

            current_method = str(selected_row["payment_method"])

            if current_method not in payment_options:
                payment_options.append(current_method)

            edit_payment = st.selectbox(
                "Payment Method",
                payment_options,
                index=payment_options.index(current_method),
                key=f"edit_payment_{selected_id}"
            )

        edit_submitted = st.form_submit_button(
            "Update Transaction",
            use_container_width=True
        )

        if edit_submitted:

            if not edit_category.strip():

                st.error("Category cannot be empty.")

            elif not edit_description.strip():

                st.error("Description cannot be empty.")

            elif edit_date > date.today():

                st.error("Transaction date cannot be in the future.")

            else:

                try:

                    updated = update_transaction(
                        selected_id,
                        edit_date,
                        edit_amount,
                        edit_category.strip().title(),
                        edit_description.strip(),
                        edit_payment
                    )

                    if updated:

                        st.success("Transaction updated successfully!")
                        st.rerun()

                    else:

                        st.warning("Transaction was not found.")

                except Exception as error:

                    st.error(f"Unable to update transaction: {error}")

else:

    st.info("Add a transaction before using the edit feature.")


st.divider()


# ==========================================================
# DELETE TRANSACTION
# ==========================================================

st.subheader("Delete Transaction")

if not df.empty:

    delete_id = st.selectbox(
        "Select Transaction ID to Delete",
        df["transaction_id"].astype(int).tolist(),
        key="delete_transaction_id"
    )

    confirm_delete = st.checkbox(
        f"I confirm that I want to permanently delete transaction {delete_id}."
    )

    if st.button(
        "Delete Selected Transaction",
        type="primary",
        disabled=not confirm_delete,
        use_container_width=True
    ):

        try:

            deleted = delete_transaction(delete_id)

            if deleted:

                st.success("Transaction deleted successfully!")
                st.rerun()

            else:

                st.warning("Transaction was not found.")

        except Exception as error:

            st.error(f"Unable to delete transaction: {error}")

else:

    st.info("No transactions available to delete.")


# ==========================================================
# FOOTER
# ==========================================================

st.divider()

st.markdown("""
<div style="
    text-align: center;
    color: #94A3B8;
    font-size: 13px;
    padding: 15px;
    line-height: 1.8;
">
    <strong style="color: #E2E8F0;">FinSight</strong>
    <br>
    Transaction Management
    <br>
    Powered by Python, PostgreSQL, Pandas and Streamlit
</div>
""", unsafe_allow_html=True)
