import psycopg


def get_connection():
    return psycopg.connect(
        "dbname=finsight user=akashjadhav"
    )


def get_all_transactions():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT transaction_id, date, amount, category, description, payment_method
        FROM transactions
        ORDER BY transaction_id;
    """)

    transactions = cursor.fetchall()

    cursor.close()
    connection.close()

    return transactions

if __name__ == "__main__":
    transactions = get_all_transactions()

    for transaction in transactions:
        print(transaction)