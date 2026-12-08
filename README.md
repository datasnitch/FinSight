# FinSight – Personal Finance Intelligence Platform

<p align="center">
  <strong>Track. Analyze. Predict. Improve.</strong>
</p>

<p align="center">
  A data-driven personal finance management platform built using Python, Streamlit, PostgreSQL, and Machine Learning.
</p>

---

## Overview

**FinSight** is a Personal Finance Intelligence Platform designed to help individuals manage their income, expenses, budgets, savings goals, and financial activities through an interactive dashboard.

The platform combines financial data management, exploratory data analysis, interactive visualizations, and machine learning-based expense forecasting to provide meaningful insights into personal financial behavior.

FinSight transforms raw financial transactions into actionable insights, helping users understand spending patterns, monitor financial health, and make informed financial decisions.

## Key Features

### 1. Transaction Management
- Add, view, update, and delete transactions.
- Manage expense categories and payment methods.
- Search and filter transactions.
- View transaction summaries.

### 2. Financial Dashboard
- Monitor total expenses and transaction activity.
- Visualize category-wise spending.
- Analyze payment method distribution.
- Explore financial summaries through interactive charts.

### 3. Spending Analytics
- Analyze daily and monthly spending patterns.
- Identify high-spending categories.
- Detect unusual expenses using the Interquartile Range (IQR) method.
- Identify repeated transaction patterns.
- Generate automatic financial insights.

### 4. Expense Prediction
- Forecast future monthly expenses using Machine Learning.
- Compare multiple forecasting approaches:
  - Linear Regression
  - 3-Month Moving Average
  - Last-Month Baseline
- Evaluate models using Mean Absolute Error (MAE).
- Compare actual and predicted expenses.
- Generate future expense forecasts for different time horizons.

### 5. Budget Management
- Create monthly category-wise budgets.
- Update and delete budgets.
- Monitor spending against allocated budgets.
- Identify budget overruns.
- Visualize budget utilization.

### 6. Savings Goals
- Create financial savings goals.
- Set target amounts and target dates.
- Record savings contributions.
- Monitor goal completion percentage.
- Track contribution history.

### 7. Cash Flow Analysis
- Record and manage income.
- Compare monthly income and expenses.
- Calculate net cash flow.
- Analyze savings rate.
- Visualize monthly cash flow trends.

### 8. Financial Health Analysis
- Evaluate income and expense patterns.
- Monitor net savings.
- Analyze spending distribution.
- Review monthly financial performance.
- Generate a financial activity report.

### 9. Income Management
- Add, update, and delete income records.
- Track income from different sources.
- Search and filter income records.
- Analyze monthly income trends.
- Export income reports.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend / UI | Streamlit |
| Database | PostgreSQL |
| Data Processing | Pandas, NumPy |
| Data Visualization | Plotly, Matplotlib |
| Machine Learning | Scikit-learn |
| Development Environment | VS Code |
| Version Control | Git, GitHub |

## Project Architecture

```text
                  FinSight
                     |
              Streamlit Interface
                     |
        +------------+------------+
        |            |            |
   Transactions  Dashboard    Analytics
        |            |            |
        +------------+------------+
                     |
              Business Logic
                     |
        +------------+------------+
        |            |            |
    Pandas       Scikit-learn   Plotly
        |            |            |
        +------------+------------+
                     |
                PostgreSQL
                     |
        +------------+------------+
        |            |            |
    Transactions  Income Records  Budgets
        |            |            |
        +------------+------------+
                     |
             Financial Insights
```

## Machine Learning Approach

FinSight incorporates machine learning techniques to forecast future monthly expenses.

**Models implemented:**

1. **Linear Regression:** Learns the relationship between time and monthly expenses.
2. **Moving Average:** Uses recent monthly spending values to estimate future expenses.
3. **Last-Month Baseline:** Uses the most recent completed month's spending as the prediction.

**Evaluation metrics:**
- Mean Absolute Error (MAE)
- R² Score, where sufficient validation observations are available.

The models are compared using historical validation data, and the best-performing model is selected for forecasting.

*Note: Forecast reliability depends on the availability and quality of historical transaction data.*

## Project Structure

```text
FinSight/
│
├── App.py
├── database.py
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── .streamlit/
│   └── config.toml
│
└── pages/
    ├── 1_Transactions.py
    ├── 2_Dashboard.py
    ├── 3_Analytics.py
    ├── 4_Predictions.py
    ├── 5_Budget.py
    ├── 6_Goals.py
    ├── 7_Cashflow.py
    ├── 8_Financial_Health.py
    └── 9_Income.py
```

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- PostgreSQL
- Git
- VS Code or another Python IDE

### 1. Clone the Repository

```bash
git clone https://github.com/datasnitch/FinSight.git
cd FinSight
```

### 2. Create a Virtual Environment

```bash
python3 -m venv .venv
```

Activate it on macOS/Linux:

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure PostgreSQL

Create a PostgreSQL database named:

```sql
CREATE DATABASE finsight;
```

Update the connection settings in `database.py` according to your PostgreSQL username and authentication configuration.

Example:

```python
import psycopg

def get_connection():
    return psycopg.connect(
        "dbname=finsight user=YOUR_POSTGRES_USERNAME"
    )
```

### 5. Run the Application

```bash
streamlit run App.py
```

The application will open in your browser, usually at:

```text
http://localhost:8501
```

## Future Enhancements

- AI-powered financial assistant.
- Automated financial recommendations.
- Advanced time-series forecasting.
- Bank statement import and automated transaction categorization.
- Interactive financial reports.
- Improved anomaly detection.
- Cloud database integration.
- User authentication and multi-user support.

## Learning Outcomes

Through this project, the following concepts are demonstrated:

- Python application development.
- Relational database design and PostgreSQL integration.
- CRUD operations and SQL queries.
- Exploratory Data Analysis (EDA).
- Data visualization and dashboard development.
- Machine Learning model development and evaluation.
- Financial data analysis.
- Application development using Streamlit.
- Git and GitHub version control.

## Author

**Akash Jadhav**

M.Sc. Data Science & Big Data Analytics

MIT World Peace University, Pune

**GitHub:** [@datasnitch](https://github.com/datasnitch)

**Project Repository:** [FinSight](https://github.com/datasnitch/FinSight)

---

<p align="center">
  <strong>FinSight – Making Personal Finance Smarter Through Data.</strong>
</p>
