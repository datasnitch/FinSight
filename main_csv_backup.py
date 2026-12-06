import csv
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

# ==========================================
# FINSIGHT
# ==========================================

print("================================")
print("          FINSIGHT")
print(" Personal Finance Intelligence")
print("================================")

expenses = []
FILE_NAME = "expenses.csv"


# ==========================================
# SAVE EXPENSES
# ==========================================

def save_expenses():

    with open(FILE_NAME, "w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "transaction_id",
                "date",
                "amount",
                "category",
                "description",
                "payment_method"
            ]
        )

        writer.writeheader()
        writer.writerows(expenses)

    print("Expenses saved successfully!")


# ==========================================
# LOAD EXPENSES
# ==========================================

def load_expenses():

    try:

        with open(FILE_NAME, "r", newline="") as file:

            reader = csv.DictReader(file)

            for row in reader:

                try:

                    expense = {
                        "transaction_id": int(row["transaction_id"]),
                        "date": row["date"],
                        "amount": float(row["amount"]),
                        "category": row["category"],
                        "description": row["description"],
                        "payment_method": row["payment_method"]
                    }

                    expenses.append(expense)

                except (ValueError, TypeError):

                    print("Skipped an invalid row in expenses.csv.")

    except FileNotFoundError:

        pass


# ==========================================
# ADD EXPENSE
# ==========================================

def add_expense():

    try:

        amount = float(input("Enter expense amount: "))

        if amount <= 0:

            print("Amount must be greater than 0.")
            return

        category = input(
            "Enter expense category: "
        ).strip()

        description = input(
            "Enter expense description: "
        ).strip()

        payment_method = input(
            "Enter payment method "
            "(UPI/Cash/Debit Card/Credit Card/Net Banking): "
        ).strip()

        if not category or not description or not payment_method:

            print(
                "Category, description and payment method "
                "cannot be empty."
            )

            return

        # Generate next transaction ID
        if expenses:

            transaction_id = max(
                expense["transaction_id"]
                for expense in expenses
            ) + 1

        else:

            transaction_id = 1

        date = datetime.now().strftime("%Y-%m-%d")

        expense = {

            "transaction_id": transaction_id,

            "date": date,

            "amount": amount,

            "category": category,

            "description": description,

            "payment_method": payment_method
        }

        expenses.append(expense)

        save_expenses()

        print("\nExpense added successfully!")

    except ValueError:

        print("Please enter a valid numeric amount.")


# ==========================================
# VIEW EXPENSES
# ==========================================

def view_expenses():

    print("\n========== ALL EXPENSES ==========")

    if len(expenses) == 0:

        print("No expenses found.")

        return

    for expense in expenses:

        print(
            "ID:", expense["transaction_id"],
            "| Date:", expense["date"],
            "| Amount:", round(expense["amount"], 2),
            "| Category:", expense["category"],
            "| Description:", expense["description"],
            "| Payment:", expense["payment_method"]
        )


# ==========================================
# SEARCH EXPENSE
# ==========================================

def search_expense():

    search_category = input(
        "Enter category to search: "
    ).strip()

    found = False

    for expense in expenses:

        if expense["category"].lower() == search_category.lower():

            print(
                "ID:", expense["transaction_id"],
                "| Date:", expense["date"],
                "| Amount:", round(expense["amount"], 2),
                "| Category:", expense["category"],
                "| Description:", expense["description"],
                "| Payment:", expense["payment_method"]
            )

            found = True

    if not found:

        print("No expenses found in this category.")


# ==========================================
# DELETE EXPENSE
# ==========================================

def delete_expense():

    view_expenses()

    if len(expenses) == 0:

        return

    try:

        choice = int(
            input("\nEnter expense ID to delete: ")
        )

    except ValueError:

        print("Please enter a valid transaction ID.")

        return

    for expense in expenses:

        if expense["transaction_id"] == choice:

            expenses.remove(expense)

            save_expenses()

            print("Expense deleted successfully!")

            return

    print("Invalid transaction ID.")


# ==========================================
# TOTAL EXPENSES
# ==========================================

def total_expenses():

    total = 0

    for expense in expenses:

        total = total + expense["amount"]

    print(
        "\nTotal Expenses:",
        round(total, 2)
    )


# ==========================================
# CATEGORY TOTAL
# ==========================================

def category_total():

    category_totals = {}

    for expense in expenses:

        category = expense["category"]

        if category in category_totals:

            category_totals[category] += expense["amount"]

        else:

            category_totals[category] = expense["amount"]

    print("\n========== CATEGORY TOTAL ==========")

    if len(category_totals) == 0:

        print("No expenses found.")

        return

    for category, total in category_totals.items():

        print(
            category,
            ":",
            round(total, 2)
        )


# ==========================================
# PAYMENT METHOD ANALYSIS
# ==========================================

def payment_method_total():

    payment_totals = {}

    for expense in expenses:

        method = expense["payment_method"]

        if method in payment_totals:

            payment_totals[method] += expense["amount"]

        else:

            payment_totals[method] = expense["amount"]

    print("\n========== PAYMENT METHOD TOTAL ==========")

    if len(payment_totals) == 0:

        print("No expenses found.")

        return

    for method, total in payment_totals.items():

        print(
            method,
            ":",
            round(total, 2)
        )


# ==========================================
# PANDAS DATA CLEANING
# ==========================================

def clean_data():

    try:

        df = pd.read_csv(FILE_NAME)

        if df.empty:

            print("\nNo expense data available.")

            return None

        print("\n========== DATA CLEANING ==========")

        print("\nMissing Values:")

        print(df.isnull().sum())

        print("\nDuplicate Rows:")

        print(df.duplicated().sum())

        # Convert amount to numeric
        df["amount"] = pd.to_numeric(
            df["amount"],
            errors="coerce"
        )

        # Convert date to datetime
        df["date"] = pd.to_datetime(
            df["date"],
            errors="coerce"
        )

        # Remove invalid amount/date
        df = df.dropna(
            subset=["amount", "date"]
        )

        # Remove duplicate rows
        df = df.drop_duplicates()

        print("\nCleaned Data:")

        print(df)

        print("\nData cleaning completed.")

        return df

    except FileNotFoundError:

        print("No expense data found.")

        return None


# ==========================================
# ADVANCED ANALYTICS
# ==========================================

def advanced_analytics():

    df = clean_data()

    if df is None or df.empty:

        return

    print("\n========== ADVANCED ANALYTICS ==========")

    # Total spending
    total = df["amount"].sum()

    print(
        "\nTotal Spending:",
        round(total, 2)
    )

    # Average transaction
    average = df["amount"].mean()

    print(
        "Average Transaction:",
        round(average, 2)
    )

    # Highest transaction
    highest = df["amount"].max()

    print(
        "Highest Transaction:",
        round(highest, 2)
    )

    # Number of transactions
    count = len(df)

    print(
        "Number of Transactions:",
        count
    )

    # ======================================
    # CATEGORY ANALYSIS
    # ======================================

    print("\nSpending by Category:")

    category_analysis = (
        df.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    print(category_analysis)

    # ======================================
    # PAYMENT METHOD ANALYSIS
    # ======================================

    print("\nSpending by Payment Method:")

    payment_analysis = (
        df.groupby("payment_method")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    print(payment_analysis)

    # ======================================
    # MONTHLY SPENDING
    # ======================================

    df["month"] = df["date"].dt.to_period("M")

    print("\nMonthly Spending:")

    monthly_spending = (
        df.groupby("month")["amount"]
        .sum()
        .sort_index()
    )

    print(monthly_spending)

    # ======================================
    # HIGHEST SPENDING CATEGORY
    # ======================================

    if not category_analysis.empty:

        print(
            "\nHighest Spending Category:",
            category_analysis.index[0]
        )


# ==========================================
# VISUAL DASHBOARD
# ==========================================

def visualize_expenses():

    try:

        df = pd.read_csv(FILE_NAME)

        if df.empty:

            print("\nNo expense data available.")

            return

        # Convert amount
        df["amount"] = pd.to_numeric(
            df["amount"],
            errors="coerce"
        )

        # Convert date
        df["date"] = pd.to_datetime(
            df["date"],
            errors="coerce"
        )

        # Remove invalid rows
        df = df.dropna(
            subset=["amount", "date"]
        )

        if df.empty:

            print(
                "\nNo valid expense data available."
            )

            return

        # ======================================
        # 1. CATEGORY SPENDING
        # ======================================

        category_data = (
            df.groupby("category")["amount"]
            .sum()
            .sort_values(ascending=False)
        )

        category_data.plot(
            kind="bar",
            title="Spending by Category",
            xlabel="Category",
            ylabel="Amount"
        )

        plt.tight_layout()

        plt.show()

        # ======================================
        # 2. MONTHLY SPENDING
        # ======================================

        df["month"] = (
            df["date"]
            .dt.to_period("M")
            .astype(str)
        )

        monthly_data = (
            df.groupby("month")["amount"]
            .sum()
            .sort_index()
        )

        monthly_data.plot(
            kind="line",
            marker="o",
            title="Monthly Spending",
            xlabel="Month",
            ylabel="Amount"
        )

        plt.tight_layout()

        plt.show()

        # ======================================
        # 3. PAYMENT METHOD
        # ======================================

        payment_data = (
            df.groupby("payment_method")["amount"]
            .sum()
            .sort_values(ascending=False)
        )

        payment_data.plot(
            kind="pie",
            autopct="%1.1f%%",
            title="Spending by Payment Method"
        )

        plt.ylabel("")

        plt.tight_layout()

        plt.show()

        # ======================================
        # 4. TOP 5 EXPENSES
        # ======================================

        top_expenses = (
            df.sort_values(
                by="amount",
                ascending=False
            )
            .head(5)
        )

        top_expenses.plot(
            x="description",
            y="amount",
            kind="bar",
            title="Top 5 Expenses",
            xlabel="Expense",
            ylabel="Amount",
            legend=False
        )

        plt.tight_layout()

        plt.show()

        # ======================================
        # 5. TRANSACTIONS BY CATEGORY
        # ======================================

        transaction_count = (
            df["category"]
            .value_counts()
        )

        transaction_count.plot(
            kind="bar",
            title="Number of Transactions by Category",
            xlabel="Category",
            ylabel="Number of Transactions"
        )

        plt.tight_layout()

        plt.show()

    except FileNotFoundError:

        print("\nNo expense data found.")


# ==========================================
# LOAD DATA
# ==========================================

def load_expenses():

    try:

        with open(FILE_NAME, "r", newline="") as file:

            reader = csv.DictReader(file)

            required_columns = [
                "transaction_id",
                "date",
                "amount",
                "category",
                "description",
                "payment_method"
            ]

            # Check CSV structure
            if reader.fieldnames is None:

                print("CSV file is empty or invalid.")
                return

            missing_columns = [
                column
                for column in required_columns
                if column not in reader.fieldnames
            ]

            if missing_columns:

                print("\nOld or incompatible expenses.csv detected.")
                print("Please delete expenses.csv and run the program again.")
                print("Missing columns:", missing_columns)

                return

            for row in reader:

                try:

                    expense = {
                        "transaction_id": int(row["transaction_id"]),
                        "date": row["date"],
                        "amount": float(row["amount"]),
                        "category": row["category"],
                        "description": row["description"],
                        "payment_method": row["payment_method"]
                    }

                    expenses.append(expense)

                except (ValueError, TypeError):

                    print("Skipped an invalid row in expenses.csv.")

    except FileNotFoundError:

        # First run — CSV doesn't exist yet
        pass

# ==========================================
# MAIN MENU
# ==========================================

while True:

    print("\n================================")
    print("          FINSIGHT")
    print("================================")

    print("1. Add Expense")
    print("2. View Expenses")
    print("3. Search Expense")
    print("4. Delete Expense")
    print("5. Total Expenses")
    print("6. Category Total")
    print("7. Payment Method Analysis")
    print("8. Advanced Analytics")
    print("9. Visual Dashboard")
    print("10. Exit")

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

        visualize_expenses()

    elif choice == "10":

        print(
            "\nThank you for using FinSight!"
        )

        break

    else:

        print(
            "\nInvalid choice. Please try again."
        )