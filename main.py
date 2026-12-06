
from datetime import date
import pandas as pd
import matplotlib.pyplot as plt

from database import get_connection


# ==========================================
# FINSIGHT - PERSONAL FINANCE INTELLIGENCE
# ==========================================

def show_header():
    print("\n================================")
    print("          FINSIGHT")
    print(" Personal Finance Intelligence")
    print("================================")


def normalize_category(value):
    """Standardize category names."""
    return value.strip().title()


def normalize_payment_method(value):
    """Standardize payment method names."""
    value = value.strip()

    mapping = {
        "upi": "UPI",
        "cash": "Cash",
        "debit card": "Debit Card",
        "credit card": "Credit Card",
        "net banking": "Net Banking",
    }

    return mapping.get(value.lower(), value.title())


def get_dataframe():
    """Load transactions from PostgreSQL."""

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT transaction_id, date, amount, category,
                   description, payment_method
            FROM transactions
            ORDER BY transaction_id;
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

        if df.empty:
            print("\nNo expense data available.")
            return None

        df["category"] = (
            df["category"].astype(str).str.strip().str.title()
        )

        df["payment_method"] = (
            df["payment_method"].astype(str).str.strip()
        )

        df["payment_method"] = (
            df["payment_method"].apply(normalize_payment_method)
        )

        return df

    except Exception as error:
        print("Database error:", error)
        return None

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================
# 1. ADD EXPENSE
# ==========================================

def add_expense():

    connection = None
    cursor = None

    try:
        amount = float(input("Enter expense amount: "))

        if amount <= 0:
            print("Amount must be greater than 0.")
            return

        category = normalize_category(
            input("Enter expense category: ")
        )

        description = input(
            "Enter expense description: "
        ).strip()

        payment_method = normalize_payment_method(
            input(
                "Enter payment method "
                "(UPI/Cash/Debit Card/Credit Card/Net Banking): "
            )
        )

        if not category or not description or not payment_method:
            print("Category, description and payment method cannot be empty.")
            return

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO transactions
                (date, amount, category, description, payment_method)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING transaction_id;
        """, (
            date.today(),
            amount,
            category,
            description,
            payment_method
        ))

        transaction_id = cursor.fetchone()[0]

        connection.commit()

        print("\nExpense added successfully!")
        print("Transaction ID:", transaction_id)

    except ValueError:
        print("Please enter a valid positive numeric amount.")

    except Exception as error:
        if connection is not None:
            connection.rollback()

        print("Database error:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================
# 2. VIEW EXPENSES
# ==========================================

def view_expenses():

    df = get_dataframe()

    if df is None:
        return

    print("\n========== ALL EXPENSES ==========")
    print(df.to_string(index=False))


# ==========================================
# 3. SEARCH EXPENSE
# ==========================================

def search_expense():

    search_category = input(
        "Enter category to search: "
    ).strip()

    if not search_category:
        print("Category cannot be empty.")
        return

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT transaction_id, date, amount, category,
                   description, payment_method
            FROM transactions
            WHERE LOWER(TRIM(category)) = LOWER(%s)
            ORDER BY transaction_id;
        """, (search_category,))

        rows = cursor.fetchall()

        if not rows:
            print("No expenses found in this category.")
            return

        columns = [
            "transaction_id",
            "date",
            "amount",
            "category",
            "description",
            "payment_method"
        ]

        print("\n========== SEARCH RESULTS ==========")

        print(
            pd.DataFrame(
                rows,
                columns=columns
            ).to_string(index=False)
        )

    except Exception as error:
        print("Database error:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================
# 4. DELETE EXPENSE
# ==========================================

def delete_expense():

    view_expenses()

    try:
        transaction_id = int(
            input("\nEnter transaction ID to delete: ")
        )

        if transaction_id <= 0:
            raise ValueError

    except ValueError:
        print("Please enter a valid positive transaction ID.")
        return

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

        if deleted is None:
            connection.rollback()
            print("Transaction ID not found.")

        else:
            connection.commit()
            print("Expense deleted successfully!")

    except Exception as error:
        if connection is not None:
            connection.rollback()

        print("Database error:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================
# 5. EDIT EXPENSE
# ==========================================

def edit_expense():

    print("\n========== EDIT EXPENSE ==========")

    try:
        transaction_id = int(
            input("Enter transaction ID to edit: ")
        )

        if transaction_id <= 0:
            raise ValueError

    except ValueError:
        print("Please enter a valid positive transaction ID.")
        return

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT date, amount, category,
                   description, payment_method
            FROM transactions
            WHERE transaction_id = %s;
        """, (transaction_id,))

        current = cursor.fetchone()

        if current is None:
            print("Transaction not found.")
            return

        (
            old_date,
            old_amount,
            old_category,
            old_description,
            old_method
        ) = current

        print("\nCurrent Expense:")
        print("Date:", old_date)
        print("Amount:", old_amount)
        print("Category:", old_category)
        print("Description:", old_description)
        print("Payment Method:", old_method)

        print("\nPress Enter to keep the current value.")

        date_text = input(
            f"Date [{old_date}] (YYYY-MM-DD): "
        ).strip()

        amount_text = input(
            f"Amount [{old_amount}]: "
        ).strip()

        category_text = input(
            f"Category [{old_category}]: "
        ).strip()

        description_text = input(
            f"Description [{old_description}]: "
        ).strip()

        method_text = input(
            f"Payment Method [{old_method}]: "
        ).strip()

        new_date = (
            old_date
            if not date_text
            else date.fromisoformat(date_text)
        )

        new_amount = (
            float(old_amount)
            if not amount_text
            else float(amount_text)
        )

        new_category = (
            old_category
            if not category_text
            else normalize_category(category_text)
        )

        new_description = (
            old_description
            if not description_text
            else description_text
        )

        new_method = (
            old_method
            if not method_text
            else normalize_payment_method(method_text)
        )

        if new_amount <= 0:
            print("Amount must be greater than 0.")
            return

        cursor.execute("""
            UPDATE transactions
            SET date = %s,
                amount = %s,
                category = %s,
                description = %s,
                payment_method = %s
            WHERE transaction_id = %s;
        """, (
            new_date,
            new_amount,
            new_category,
            new_description,
            new_method,
            transaction_id
        ))

        connection.commit()

        print("\nExpense updated successfully!")

    except ValueError:
        if connection is not None:
            connection.rollback()

        print(
            "Invalid input. Check the date and amount. "
            "Expense not updated."
        )

    except Exception as error:
        if connection is not None:
            connection.rollback()

        print("Database error:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================
# 6. TOTAL EXPENSES
# ==========================================

def total_expenses():

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM transactions;
        """)

        total = cursor.fetchone()[0]

        print(f"\nTotal Expenses: ₹{float(total):,.2f}")

    except Exception as error:
        print("Database error:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================
# 7. CATEGORY TOTAL
# ==========================================

def category_total():

    df = get_dataframe()

    if df is None:
        return

    print("\n========== CATEGORY TOTAL ==========")

    totals = (
        df.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    for category, total in totals.items():
        print(f"{category}: ₹{float(total):,.2f}")


# ==========================================
# 8. PAYMENT METHOD ANALYSIS
# ==========================================

def payment_method_total():

    df = get_dataframe()

    if df is None:
        return

    print("\n========== PAYMENT METHOD ANALYSIS ==========")

    totals = (
        df.groupby("payment_method")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    for method, total in totals.items():
        print(f"{method}: ₹{float(total):,.2f}")


# ==========================================
# DATA CLEANING
# ==========================================

def clean_data(show_report=True):

    df = get_dataframe()

    if df is None or df.empty:
        return None

    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    )

    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )

    if show_report:

        print("\n========== DATA CLEANING ==========")

        print("\nMissing values:")
        print(df.isnull().sum())

        print("\nDuplicate rows:")
        print(df.duplicated().sum())

    df = df.dropna(
        subset=["amount", "date"]
    )

    df = df.drop_duplicates()

    if show_report:

        print("\nCleaned data:")
        print(df.to_string(index=False))

        print("\nData cleaning completed.")

    return df


# ==========================================
# 9. ADVANCED ANALYTICS
# ==========================================

def advanced_analytics():

    df = clean_data()

    if df is None or df.empty:
        return

    print("\n========== ADVANCED ANALYTICS ==========")

    print(
        f"\nTotal Spending: ₹{df['amount'].sum():,.2f}"
    )

    print(
        f"Average Transaction: ₹{df['amount'].mean():,.2f}"
    )

    print(
        f"Highest Transaction: ₹{df['amount'].max():,.2f}"
    )

    print(
        "Number of Transactions:",
        len(df)
    )

    print("\nSpending by Category:")

    print(
        df.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    print("\nSpending by Payment Method:")

    print(
        df.groupby("payment_method")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    df["month"] = df["date"].dt.to_period("M")

    print("\nMonthly Spending:")

    print(
        df.groupby("month")["amount"]
        .sum()
        .sort_index()
    )

    category_totals = (
        df.groupby("category")["amount"]
        .sum()
    )

    if not category_totals.empty:

        print(
            "\nHighest Spending Category:",
            category_totals.idxmax()
        )


# ==========================================
# 10. ANOMALY DETECTION - IQR METHOD
# ==========================================

def anomaly_detection():

    df = clean_data(show_report=False)

    if df is None or df.empty:
        return

    print("\n========== ANOMALY DETECTION ==========")

    q1 = df["amount"].quantile(0.25)
    q3 = df["amount"].quantile(0.75)

    iqr = q3 - q1

    lower_limit = q1 - (1.5 * iqr)
    upper_limit = q3 + (1.5 * iqr)

    print("Lower Limit:", round(lower_limit, 2))
    print("Upper Limit:", round(upper_limit, 2))

    anomalies = df[
        (df["amount"] < lower_limit) |
        (df["amount"] > upper_limit)
    ]

    if anomalies.empty:

        print("\nNo unusual expenses detected.")

    else:

        print("\nPotential unusual expenses:")

        print(anomalies.to_string(index=False))


# ==========================================
# 11. RECURRING EXPENSE DETECTION
# ==========================================

def recurring_expenses():

    df = clean_data(show_report=False)

    if df is None or df.empty:
        return

    print("\n========== RECURRING EXPENSES ==========")

    recurring = (
        df.groupby(["category", "amount"])
        .size()
        .reset_index(name="count")
    )

    recurring = recurring[
        recurring["count"] >= 2
    ]

    if recurring.empty:

        print("\nNo repeated expenses detected.")
        return

    print(
        "\nPotential repeated expenses "
        "(same category and amount):"
    )

    print(recurring.to_string(index=False))


# ==========================================
# 12. SPENDING PATTERN ANALYSIS
# ==========================================

def spending_patterns():

    df = clean_data(show_report=False)

    if df is None or df.empty:
        return

    print("\n========== SPENDING PATTERNS ==========")

    category_count = (
        df["category"].value_counts()
    )

    print("\nNumber of Transactions by Category:")

    print(category_count)

    if not category_count.empty:

        print(
            "\nMost Frequent Spending Category:",
            category_count.idxmax()
        )


# ==========================================
# 13. MACHINE LEARNING - EXPENSE PREDICTION
# ==========================================

def expense_prediction():

    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import mean_absolute_error, r2_score

    df = clean_data(show_report=False)

    if df is None or df.empty:
        return

    print("\n========== EXPENSE PREDICTION ==========")

    df["month"] = df["date"].dt.to_period("M")

    monthly_data = (
        df.groupby("month")["amount"]
        .sum()
        .reset_index()
        .sort_values("month")
        .reset_index(drop=True)
    )

    if len(monthly_data) < 3:

        print(
            "\nAt least 3 months of "
            "transaction history are required."
        )

        return

    first_month = monthly_data["month"].iloc[0]

    monthly_data["month_number"] = (
        monthly_data["month"].map(
            lambda value:
            value.ordinal - first_month.ordinal + 1
        )
    )

    X = monthly_data[["month_number"]]
    y = monthly_data["amount"]

    if len(monthly_data) >= 5:

        X_train = X.iloc[:-2]
        y_train = y.iloc[:-2]

        X_test = X.iloc[-2:]
        y_test = y.iloc[-2:]

        evaluation_model = LinearRegression()

        evaluation_model.fit(
            X_train,
            y_train
        )

        test_predictions = evaluation_model.predict(
            X_test
        )

        mae = mean_absolute_error(
            y_test,
            test_predictions
        )

        print(
            "\nHoldout Mean Absolute Error:",
            round(mae, 2)
        )

        print(
            "Holdout R2 Score:",
            round(r2_score(y_test, test_predictions), 2)
        )

    else:

        print(
            "\nNot enough months for "
            "a reliable holdout evaluation."
        )

    model = LinearRegression()

    model.fit(X, y)

    next_month_number = (
        int(X["month_number"].max()) + 1
    )

    next_month = pd.DataFrame({
        "month_number": [next_month_number]
    })

    prediction = model.predict(next_month)

    predicted_amount = max(
        0,
        float(prediction[0])
    )

    print("\nHistorical Monthly Spending:")

    print(
        monthly_data[
            ["month", "amount"]
        ].to_string(index=False)
    )

    print(
        "\nPredicted spending for the next calendar month: "
        f"₹{predicted_amount:,.2f}"
    )

    print(
        "\nNote: This is an experimental baseline prediction, "
        "not a guaranteed expense."
    )


# ==========================================
# 14. VISUAL DASHBOARD
# ==========================================

def visualize_expenses():

    df = clean_data(show_report=False)

    if df is None or df.empty:
        return

    print("\nOpening FinSight visual dashboard...")

    df["month"] = (
        df["date"].dt.to_period("M").astype(str)
    )

    category_data = (
        df.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    monthly_data = (
        df.groupby("month")["amount"]
        .sum()
        .sort_index()
    )

    payment_data = (
        df.groupby("payment_method")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    top_expenses = (
        df.nlargest(5, "amount").copy()
    )

    transaction_count = (
        df["category"].value_counts()
    )

    fig, axes = plt.subplots(
        3, 2,
        figsize=(15, 13)
    )

    fig.suptitle(
        "FinSight - Financial Analytics Dashboard",
        fontsize=17,
        fontweight="bold"
    )

    # 1. Spending by Category
    category_data.plot(
        kind="bar",
        ax=axes[0, 0],
        title="Spending by Category"
    )

    axes[0, 0].set_ylabel("Amount (₹)")
    axes[0, 0].tick_params(axis="x", rotation=25)

    # 2. Monthly Spending
    monthly_data.plot(
        kind="line",
        marker="o",
        ax=axes[0, 1],
        title="Monthly Spending"
    )

    axes[0, 1].set_ylabel("Amount (₹)")
    axes[0, 1].tick_params(axis="x", rotation=25)

    # 3. Payment Method
    payment_data.plot(
        kind="pie",
        autopct="%1.1f%%",
        ax=axes[1, 0],
        title="Spending by Payment Method"
    )

    axes[1, 0].set_ylabel("")

    # 4. Top 5 Expenses
    labels = (
        top_expenses["description"].astype(str)
        + " (#"
        + top_expenses["transaction_id"].astype(str)
        + ")"
    )

    axes[1, 1].bar(
        labels,
        top_expenses["amount"]
    )

    axes[1, 1].set_title("Top 5 Expenses")
    axes[1, 1].set_ylabel("Amount (₹)")
    axes[1, 1].tick_params(axis="x", rotation=25)

    # 5. Transaction Count by Category
    transaction_count.plot(
        kind="bar",
        ax=axes[2, 0],
        title="Number of Transactions by Category"
    )

    axes[2, 0].set_ylabel("Transactions")
    axes[2, 0].tick_params(axis="x", rotation=25)

    axes[2, 1].axis("off")

    fig.tight_layout(
        rect=[0, 0, 1, 0.96]
    )

    plt.show()


# ==========================================
# MAIN MENU
# ==========================================

def main():

    while True:

        show_header()

        print("1. Add Expense")
        print("2. View Expenses")
        print("3. Search Expense")
        print("4. Delete Expense")
        print("5. Total Expenses")
        print("6. Category Total")
        print("7. Payment Method Analysis")
        print("8. Advanced Analytics")
        print("9. Anomaly Detection")
        print("10. Recurring Expenses")
        print("11. Spending Patterns")
        print("12. Expense Prediction")
        print("13. Visual Dashboard")
        print("14. Edit Expense")
        print("15. Exit")

        choice = input(
            "\nEnter your choice: "
        ).strip()

        if choice == "1":
            add_expense()

        elif choice == "2":
            view_expenses()

        elif choice == "3":
            search_expense()

        elif choice == "4":
            delete_expense()

        elif choice == "5":
            total_expenses()

        elif choice == "6":
            category_total()

        elif choice == "7":
            payment_method_total()

        elif choice == "8":
            advanced_analytics()

        elif choice == "9":
            anomaly_detection()

        elif choice == "10":
            recurring_expenses()

        elif choice == "11":
            spending_patterns()

        elif choice == "12":
            expense_prediction()

        elif choice == "13":
            visualize_expenses()

        elif choice == "14":
            edit_expense()

        elif choice == "15":
            print("\nThank you for using FinSight!")
            break

        else:
            print(
                "\nInvalid choice. "
                "Please enter a number from 1 to 15."
            )


# ==========================================
# PROGRAM START
# ==========================================

if __name__ == "__main__":
    main()
