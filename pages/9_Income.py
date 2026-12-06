
import streamlit as st
import pandas as pd

from database import get_connection


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="FinSight | Income Management",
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

div.stButton > button {
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)


# ==========================================================
# DATABASE SETUP
# ==========================================================

def initialize_database():

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS income_records (
                    income_id SERIAL PRIMARY KEY,
                    income_date DATE NOT NULL,
                    amount NUMERIC(12, 2) NOT NULL,
                    source VARCHAR(100) NOT NULL,
                    description VARCHAR(255),
                    payment_method VARCHAR(50) NOT NULL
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
                df["income_date"],
                errors="coerce"
            )

            df["amount"] = pd.to_numeric(
                df["amount"],
                errors="coerce"
            ).fillna(0)

            df["source"] = (
                df["source"]
                .fillna("Other")
                .astype(str)
                .str.strip()
                .str.title()
            )

            df["description"] = (
                df["description"]
                .fillna("")
                .astype(str)
            )

            df["payment_method"] = (
                df["payment_method"]
                .fillna("Unknown")
                .astype(str)
                .str.strip()
                .str.title()
            )

            df = df.dropna(subset=["income_date"])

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

def add_income(income_date, amount, source, description, payment_method):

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
                    payment_method = %s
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
# INITIALIZE PAGE
# ==========================================================

if not initialize_database():
    st.stop()

income_df = load_income_records()


# ==========================================================
# PAGE HEADER
# ==========================================================

st.title("Income Management")

st.markdown("""
<p style="
    color: #94A3B8;
    font-size: 14px;
    letter-spacing: 1.5px;
    font-weight: 600;
">
    PERSONAL INCOME TRACKING
</p>
""", unsafe_allow_html=True)

st.write(
    "Record and manage your income sources, "
    "track earnings and monitor your monthly income."
)

st.divider()


# ==========================================================
# INCOME OVERVIEW
# ==========================================================

st.subheader("Income Overview")

total_income = (
    float(income_df["amount"].sum())
    if not income_df.empty
    else 0
)

total_records = len(income_df)

average_income = (
    total_income / total_records
    if total_records > 0
    else 0
)

unique_sources = (
    income_df["source"].nunique()
    if not income_df.empty
    else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Income",
    f"₹{total_income:,.2f}"
)

col2.metric(
    "Income Records",
    total_records
)

col3.metric(
    "Average Income",
    f"₹{average_income:,.2f}"
)

col4.metric(
    "Income Sources",
    unique_sources
)

st.divider()


# ==========================================================
# ADD NEW INCOME
# ==========================================================

st.subheader("Add New Income")

income_sources = [
    "Salary",
    "Freelance",
    "Business",
    "Investment",
    "Rental Income",
    "Interest",
    "Gift",
    "Scholarship",
    "Other"
]

payment_methods = [
    "UPI",
    "Cash",
    "Bank Transfer",
    "Debit Card",
    "Credit Card",
    "Other"
]

with st.form("add_income_form", clear_on_submit=True):

    col1, col2 = st.columns(2)

    with col1:

        new_date = st.date_input(
            "Income Date",
            value=pd.Timestamp.today().date(),
            format="YYYY/MM/DD"
        )

        new_amount = st.number_input(
            "Income Amount (₹)",
            min_value=0.01,
            value=1000.00,
            step=100.00,
            format="%.2f"
        )

        new_source = st.selectbox(
            "Income Source",
            income_sources
        )

    with col2:

        new_payment = st.selectbox(
            "Payment Method",
            payment_methods
        )

        new_description = st.text_input(
            "Description",
            placeholder="Example: Monthly salary"
        )

    submitted = st.form_submit_button(
        "Add Income Record",
        use_container_width=True
    )

    if submitted:

        if new_amount <= 0:

            st.error("Enter a valid income amount.")

        else:

            success = add_income(
                new_date,
                new_amount,
                new_source,
                new_description.strip(),
                new_payment
            )

            if success:

                st.success(
                    "Income record added successfully."
                )

                st.cache_data.clear()
                st.rerun()


st.divider()


# ==========================================================
# SEARCH AND FILTER
# ==========================================================

st.subheader("Search Income Records")

if not income_df.empty:

    col1, col2 = st.columns(2)

    with col1:

        search_query = st.text_input(
            "Search by source or description",
            placeholder="Search income..."
        )

    with col2:

        available_sources = sorted(
            income_df["source"].dropna().unique().tolist()
        )

        selected_source = st.selectbox(
            "Filter by Income Source",
            ["All Sources"] + available_sources
        )

    filtered_income = income_df.copy()

    if search_query.strip():

        search_mask = (
            filtered_income["source"].str.contains(
                search_query,
                case=False,
                na=False
            )
            |
            filtered_income["description"].str.contains(
                search_query,
                case=False,
                na=False
            )
        )

        filtered_income = filtered_income[
            search_mask
        ]

    if selected_source != "All Sources":

        filtered_income = filtered_income[
            filtered_income["source"] == selected_source
        ]

    display_df = filtered_income[
        [
            "income_id",
            "income_date",
            "amount",
            "source",
            "description",
            "payment_method"
        ]
    ].copy()

    display_df["income_date"] = (
        display_df["income_date"].dt.strftime("%d %b %Y")
    )

    display_df = display_df.rename(
        columns={
            "income_id": "ID",
            "income_date": "Date",
            "amount": "Amount",
            "source": "Source",
            "description": "Description",
            "payment_method": "Payment Method"
        }
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Amount": st.column_config.NumberColumn(
                "Amount",
                format="₹%.2f"
            )
        }
    )

    st.caption(
        f"Showing {len(filtered_income)} of {len(income_df)} records."
    )

else:

    filtered_income = pd.DataFrame()

    st.info(
        "No income records found. Add your first income record above."
    )


st.divider()


# ==========================================================
# EDIT AND DELETE INCOME
# ==========================================================

st.subheader("Manage Existing Income")

if not income_df.empty:

    income_options = {
        (
            f"ID {int(row.income_id)} | "
            f"{row.source} | "
            f"₹{float(row.amount):,.2f} | "
            f"{row.income_date.strftime('%d %b %Y')}"
        ): int(row.income_id)
        for row in income_df.itertuples()
    }

    selected_label = st.selectbox(
        "Select an Income Record",
        list(income_options.keys())
    )

    selected_id = income_options[selected_label]

    selected_record = income_df[
        income_df["income_id"] == selected_id
    ].iloc[0]

    tab1, tab2 = st.tabs([
        "Edit Income",
        "Delete Income"
    ])

    # ------------------------------------------------------
    # EDIT TAB
    # ------------------------------------------------------

    with tab1:

        st.write("Update the selected income record.")

        existing_source = selected_record["source"]

        edit_sources = income_sources.copy()

        if existing_source not in edit_sources:
            edit_sources.append(existing_source)

        existing_payment = selected_record["payment_method"]

        edit_payment_methods = payment_methods.copy()

        if existing_payment not in edit_payment_methods:
            edit_payment_methods.append(existing_payment)

        with st.form("edit_income_form"):

            col1, col2 = st.columns(2)

            with col1:

                edit_date = st.date_input(
                    "Income Date",
                    value=selected_record["income_date"].date(),
                    format="YYYY/MM/DD",
                    key="edit_income_date"
                )

                edit_amount = st.number_input(
                    "Income Amount (₹)",
                    min_value=0.01,
                    value=max(
                        float(selected_record["amount"]),
                        0.01
                    ),
                    step=100.00,
                    format="%.2f",
                    key="edit_income_amount"
                )

                edit_source = st.selectbox(
                    "Income Source",
                    edit_sources,
                    index=edit_sources.index(existing_source),
                    key="edit_income_source"
                )

            with col2:

                edit_payment = st.selectbox(
                    "Payment Method",
                    edit_payment_methods,
                    index=edit_payment_methods.index(existing_payment),
                    key="edit_income_payment"
                )

                edit_description = st.text_input(
                    "Description",
                    value=selected_record["description"],
                    key="edit_income_description"
                )

            update_submitted = st.form_submit_button(
                "Update Income Record",
                use_container_width=True
            )

            if update_submitted:

                if edit_amount <= 0:

                    st.error("Enter a valid income amount.")

                else:

                    success = update_income(
                        selected_id,
                        edit_date,
                        edit_amount,
                        edit_source,
                        edit_description.strip(),
                        edit_payment
                    )

                    if success:

                        st.success(
                            "Income record updated successfully."
                        )

                        st.cache_data.clear()
                        st.rerun()


    # ------------------------------------------------------
    # DELETE TAB
    # ------------------------------------------------------

    with tab2:

        st.warning(
            "Deleting an income record permanently removes it "
            "from the database."
        )

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this income record."
        )

        if st.button(
            "Delete Selected Income",
            type="primary",
            disabled=not confirm_delete,
            use_container_width=True
        ):

            success = delete_income(selected_id)

            if success:

                st.success(
                    "Income record deleted successfully."
                )

                st.cache_data.clear()
                st.rerun()

else:

    st.info(
        "Add an income record before using edit or delete."
    )


st.divider()


# ==========================================================
# MONTHLY INCOME ANALYSIS
# ==========================================================

st.subheader("Monthly Income Analysis")

if not income_df.empty:

    monthly_income = (
        income_df
        .assign(
            month=income_df["income_date"].dt.to_period("M")
        )
        .groupby("month", as_index=False)
        .agg(total_income=("amount", "sum"))
        .sort_values("month")
    )

    monthly_income["month_label"] = (
        monthly_income["month"].astype(str)
    )

    import plotly.express as px

    fig_monthly = px.line(
        monthly_income,
        x="month_label",
        y="total_income",
        markers=True,
        title="Monthly Income Trend",
        labels={
            "month_label": "Month",
            "total_income": "Income (₹)"
        },
        template="plotly_dark"
    )

    fig_monthly.update_traces(
        line=dict(color="#2DD4BF", width=3),
        marker=dict(size=8)
    )

    fig_monthly.update_layout(
        paper_bgcolor="#1E293B",
        plot_bgcolor="#1E293B",
        font={"color": "#E2E8F0"},
        hovermode="x unified"
    )

    st.plotly_chart(
        fig_monthly,
        use_container_width=True
    )

else:

    st.info(
        "Monthly income analysis will appear after you add records."
    )


st.divider()


# ==========================================================
# INCOME SOURCE ANALYSIS
# ==========================================================

st.subheader("Income Source Analysis")

if not income_df.empty:

    source_df = (
        income_df
        .groupby("source", as_index=False)
        .agg(total_income=("amount", "sum"))
        .sort_values(
            "total_income",
            ascending=False
        )
    )

    col1, col2 = st.columns(2)

    with col1:

        fig_source = px.pie(
            source_df,
            names="source",
            values="total_income",
            hole=0.55,
            title="Income Distribution by Source",
            template="plotly_dark"
        )

        fig_source.update_layout(
            paper_bgcolor="#1E293B",
            font={"color": "#E2E8F0"}
        )

        st.plotly_chart(
            fig_source,
            use_container_width=True
        )

    with col2:

        fig_source_bar = px.bar(
            source_df,
            x="source",
            y="total_income",
            title="Income by Source",
            labels={
                "source": "Income Source",
                "total_income": "Income (₹)"
            },
            template="plotly_dark"
        )

        fig_source_bar.update_traces(
            marker_color="#2DD4BF"
        )

        fig_source_bar.update_layout(
            paper_bgcolor="#1E293B",
            plot_bgcolor="#1E293B",
            font={"color": "#E2E8F0"}
        )

        st.plotly_chart(
            fig_source_bar,
            use_container_width=True
        )

    st.dataframe(
        source_df.rename(
            columns={
                "source": "Income Source",
                "total_income": "Total Income"
            }
        ),
        use_container_width=True,
        hide_index=True,
        column_config={
            "Total Income": st.column_config.NumberColumn(
                "Total Income",
                format="₹%.2f"
            )
        }
    )

else:

    st.info(
        "Income source analysis will appear after adding records."
    )


st.divider()


# ==========================================================
# DOWNLOAD INCOME REPORT
# ==========================================================

st.subheader("Download Income Report")

if not income_df.empty:

    export_df = income_df[
        [
            "income_id",
            "income_date",
            "amount",
            "source",
            "description",
            "payment_method"
        ]
    ].copy()

    export_df["income_date"] = (
        export_df["income_date"].dt.strftime("%Y-%m-%d")
    )

    export_df = export_df.rename(
        columns={
            "income_id": "Income ID",
            "income_date": "Income Date",
            "amount": "Amount",
            "source": "Source",
            "description": "Description",
            "payment_method": "Payment Method"
        }
    )

    st.download_button(
        "Download Income Report",
        data=export_df.to_csv(index=False).encode("utf-8"),
        file_name="finsight_income_report.csv",
        mime="text/csv"
    )

else:

    st.info(
        "Add income records to download an income report."
    )


# ==========================================================
# REFRESH DATA
# ==========================================================

st.divider()

if st.button("Refresh Income Data"):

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
    Income Management Module
    <br>
    Powered by Python, PostgreSQL, Pandas and Plotly
</div>
""", unsafe_allow_html=True)
