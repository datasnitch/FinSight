
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score

from database import get_connection


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="FinSight | Expense Prediction",
    page_icon=None,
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
# CHART THEME
# ==========================================================

CHART_LAYOUT = {
    "paper_bgcolor": "#1E293B",
    "plot_bgcolor": "#1E293B",
    "font": {"color": "#E2E8F0"},
    "margin": {"l": 20, "r": 20, "t": 60, "b": 30}
}


# ==========================================================
# HEADER
# ==========================================================

st.title("Expense Prediction")

st.markdown("""
<p style="
    color: #94A3B8;
    font-size: 14px;
    letter-spacing: 1.5px;
    font-weight: 600;
">
    MACHINE LEARNING AND FINANCIAL FORECASTING
</p>
""", unsafe_allow_html=True)

st.write(
    "Forecast future expenses using historical spending data "
    "and machine learning."
)

st.divider()


# ==========================================================
# DATABASE CONNECTION
# ==========================================================

@st.cache_data(ttl=30)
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
            ORDER BY date ASC;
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

            df["date"] = pd.to_datetime(
                df["date"],
                errors="coerce"
            )

            df["amount"] = pd.to_numeric(
                df["amount"],
                errors="coerce"
            )

            df = df.dropna(
                subset=["date", "amount"]
            )

            df = df[df["amount"] > 0].copy()

        return df

    except Exception as error:
        st.error(f"Database error: {error}")
        return pd.DataFrame()

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================================
# LOAD TRANSACTIONS
# ==========================================================

df = load_transactions()

if df.empty:

    st.warning(
        "No transaction data available. Add expenses first."
    )

    st.stop()


# ==========================================================
# EXCLUDE INCOMPLETE CURRENT MONTH
# ==========================================================

current_month = pd.Timestamp.today().to_period("M")

complete_df = df[
    df["date"].dt.to_period("M") < current_month
].copy()

if complete_df.empty:

    st.warning(
        "There is not enough completed monthly data yet. "
        "Add transactions from previous months."
    )

    st.stop()

st.info(
    f"Current month ({current_month.strftime('%B %Y')}) "
    "is excluded because its spending data may be incomplete."
)


# ==========================================================
# MONTHLY EXPENSE DATA
# ==========================================================

st.subheader("Historical Spending Analysis")

complete_df["month"] = (
    complete_df["date"].dt.to_period("M")
)

monthly_totals = (
    complete_df
    .groupby("month")["amount"]
    .sum()
)

# Create a continuous monthly timeline.
# Months without recorded transactions are represented as zero.

all_months = pd.period_range(
    start=monthly_totals.index.min(),
    end=monthly_totals.index.max(),
    freq="M"
)

monthly_totals = monthly_totals.reindex(
    all_months,
    fill_value=0
)

monthly_data = pd.DataFrame({
    "month": all_months,
    "actual_expense": monthly_totals.values
})

monthly_data["month_date"] = (
    monthly_data["month"].dt.to_timestamp()
)

monthly_data["month_number"] = np.arange(
    len(monthly_data)
)

transaction_counts = (
    complete_df
    .groupby("month")["transaction_id"]
    .count()
)

monthly_data["transactions"] = (
    monthly_data["month"]
    .map(transaction_counts)
    .fillna(0)
    .astype(int)
)

st.caption(
    f"Complete historical months available: "
    f"{len(monthly_data)}"
)

st.dataframe(
    monthly_data[
        ["month_date", "actual_expense", "transactions"]
    ],
    use_container_width=True,
    hide_index=True,
    column_config={
        "month_date": st.column_config.DateColumn(
            "Month",
            format="MMM YYYY"
        ),
        "actual_expense": st.column_config.NumberColumn(
            "Actual Expenses",
            format="₹%.2f"
        ),
        "transactions": st.column_config.NumberColumn(
            "Transactions",
            format="%d"
        )
    }
)

st.divider()


# ==========================================================
# HISTORICAL SPENDING CHART
# ==========================================================

st.subheader("Historical Expense Trend")

fig_history = px.line(
    monthly_data,
    x="month_date",
    y="actual_expense",
    markers=True,
    title="Monthly Historical Expenses",
    labels={
        "month_date": "Month",
        "actual_expense": "Expenses (₹)"
    },
    template="plotly_dark"
)

fig_history.update_traces(
    line=dict(
        color="#2DD4BF",
        width=3
    ),
    marker=dict(
        size=9,
        color="#2DD4BF"
    )
)

fig_history.update_layout(**CHART_LAYOUT)

st.plotly_chart(
    fig_history,
    use_container_width=True
)

st.divider()


# ==========================================================
# DATA REQUIREMENT
# ==========================================================

st.subheader("Machine Learning Model")

st.write(
    "The forecasting system compares three approaches "
    "using historical monthly expenses."
)

if len(monthly_data) < 4:

    st.warning(
        "At least 4 complete months of historical data "
        "are required. Add more transactions across "
        "different months."
    )

    st.stop()


# ==========================================================
# UNUSUAL SPENDING DETECTION
# ==========================================================

st.subheader("Unusual Spending Analysis")

q1 = monthly_data["actual_expense"].quantile(0.25)
q3 = monthly_data["actual_expense"].quantile(0.75)

iqr = q3 - q1

lower_bound = max(0, q1 - 1.5 * iqr)
upper_bound = q3 + 1.5 * iqr

monthly_data["unusual"] = (
    (monthly_data["actual_expense"] < lower_bound) |
    (monthly_data["actual_expense"] > upper_bound)
)

unusual_data = monthly_data[
    monthly_data["unusual"]
]

if not unusual_data.empty:

    st.warning(
        f"{len(unusual_data)} month(s) have spending "
        "outside the IQR-based range. These values are "
        "flagged for review, not automatically removed."
    )

    st.dataframe(
        unusual_data[
            ["month_date", "actual_expense"]
        ],
        use_container_width=True,
        hide_index=True,
        column_config={
            "month_date": st.column_config.DateColumn(
                "Month",
                format="MMM YYYY"
            ),
            "actual_expense": st.column_config.NumberColumn(
                "Expenses",
                format="₹%.2f"
            )
        }
    )

else:

    st.success(
        "No unusual monthly spending values were detected "
        "using the IQR method."
    )

st.caption(
    "Unusual spending is identified statistically. "
    "A flagged month is not necessarily an error or fraud."
)

st.divider()


# ==========================================================
# FORECASTING FUNCTIONS
# ==========================================================

def linear_forecast(history, next_index):
    """
    Forecast using Linear Regression.
    """

    X_train = np.arange(
        len(history)
    ).reshape(-1, 1)

    y_train = np.array(history)

    model = LinearRegression()

    model.fit(
        X_train,
        y_train
    )

    prediction = model.predict(
        np.array([[next_index]])
    )[0]

    return max(0, float(prediction))


def moving_average_forecast(history):
    """
    Forecast using the average of the last
    three available months.
    """

    recent_values = history[-3:]

    prediction = np.mean(recent_values)

    return max(0, float(prediction))


def naive_forecast(history):
    """
    Forecast using the latest month's spending.
    """

    return max(0, float(history[-1]))


# ==========================================================
# TIME-SERIES VALIDATION
# ==========================================================

st.subheader("Model Evaluation")

actual_values = monthly_data[
    "actual_expense"
].astype(float).tolist()

model_names = [
    "Linear Regression",
    "3-Month Moving Average",
    "Last-Month Baseline"
]

# Reserve the last 3 months for validation
validation_count = min(
    3,
    len(actual_values) - 3
)

validation_start = (
    len(actual_values) - validation_count
)

validation_results = {
    name: [] for name in model_names
}

validation_actual = []
validation_months = []

for index in range(
    validation_start,
    len(actual_values)
):

    history = actual_values[:index]

    actual = actual_values[index]

    validation_actual.append(actual)

    validation_months.append(
        monthly_data["month_date"].iloc[index]
    )

    # Linear Regression
    prediction_lr = linear_forecast(
        history,
        index
    )

    validation_results[
        "Linear Regression"
    ].append(prediction_lr)

    # Moving Average
    prediction_ma = moving_average_forecast(
        history
    )

    validation_results[
        "3-Month Moving Average"
    ].append(prediction_ma)

    # Last-Month Baseline
    prediction_naive = naive_forecast(
        history
    )

    validation_results[
        "Last-Month Baseline"
    ].append(prediction_naive)


# ==========================================================
# COMPARE MODEL PERFORMANCE
# ==========================================================

model_comparison = []

for model_name in model_names:

    predictions = validation_results[model_name]

    model_mae = mean_absolute_error(
        validation_actual,
        predictions
    )

    model_comparison.append({
        "Model": model_name,
        "MAE": model_mae
    })

comparison_df = pd.DataFrame(
    model_comparison
).sort_values(
    "MAE"
).reset_index(drop=True)

best_model_name = comparison_df.iloc[0]["Model"]

best_predictions = validation_results[
    best_model_name
]

best_mae = mean_absolute_error(
    validation_actual,
    best_predictions
)

if len(validation_actual) >= 2:

    best_r2 = r2_score(
        validation_actual,
        best_predictions
    )

    if not np.isfinite(best_r2):
        best_r2 = None

else:
    best_r2 = None


# ==========================================================
# MODEL PERFORMANCE DISPLAY
# ==========================================================

st.subheader("Model Performance")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Best Forecasting Model",
    best_model_name
)

col2.metric(
    "Validation MAE",
    f"₹{best_mae:,.2f}"
)

col3.metric(
    "Training Months",
    len(actual_values) - validation_count
)

st.caption(
    "MAE measures the average absolute prediction error "
    "on historical validation months. Lower MAE indicates "
    "better performance."
)

if best_r2 is not None:

    st.metric(
        "Validation R² Score",
        f"{best_r2:.3f}"
    )

    st.caption(
        "A negative R² means the model performed worse "
        "than predicting the validation-set average."
    )

else:

    st.info(
        "R² is not displayed because there are fewer than "
        "two validation observations."
    )


# ==========================================================
# MODEL COMPARISON TABLE
# ==========================================================

st.markdown("#### Model Comparison")

comparison_display = comparison_df.copy()

comparison_display["MAE"] = (
    comparison_display["MAE"].map(
        lambda value: f"₹{value:,.2f}"
    )
)

st.dataframe(
    comparison_display,
    use_container_width=True,
    hide_index=True
)

st.success(
    f"Selected forecasting approach: {best_model_name}"
)


# ==========================================================
# DETAILED MODEL VALIDATION REPORT
# ==========================================================

st.markdown("#### Actual vs Predicted Validation Results")

validation_report = pd.DataFrame({
    "Month": validation_months,
    "Actual Expenses": validation_actual,
    "Predicted Expenses": best_predictions
})

validation_report["Absolute Error"] = (
    validation_report["Actual Expenses"]
    - validation_report["Predicted Expenses"]
).abs()

validation_report["Percentage Error"] = np.where(
    validation_report["Actual Expenses"] != 0,
    (
        validation_report["Absolute Error"]
        / validation_report["Actual Expenses"]
    ) * 100,
    np.nan
)

st.dataframe(
    validation_report,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Month": st.column_config.DateColumn(
            "Validation Month",
            format="MMM YYYY"
        ),
        "Actual Expenses": st.column_config.NumberColumn(
            "Actual Expenses",
            format="₹%.2f"
        ),
        "Predicted Expenses": st.column_config.NumberColumn(
            "Predicted Expenses",
            format="₹%.2f"
        ),
        "Absolute Error": st.column_config.NumberColumn(
            "Absolute Error",
            format="₹%.2f"
        ),
        "Percentage Error": st.column_config.NumberColumn(
            "Percentage Error",
            format="%.2f%%"
        )
    }
)

st.download_button(
    label="Download Validation Report",
    data=validation_report.to_csv(
        index=False
    ).encode("utf-8"),
    file_name="finsight_validation_report.csv",
    mime="text/csv"
)


# ==========================================================
# MODEL COMPARISON CHART
# ==========================================================

st.markdown("#### Forecasting Model Comparison")

fig_models = px.bar(
    comparison_df,
    x="Model",
    y="MAE",
    color="Model",
    title="Model Comparison Based on Mean Absolute Error",
    labels={
        "Model": "Forecasting Model",
        "MAE": "Mean Absolute Error (₹)"
    },
    color_discrete_map={
        "Linear Regression": "#2DD4BF",
        "3-Month Moving Average": "#F59E0B",
        "Last-Month Baseline": "#60A5FA"
    },
    template="plotly_dark"
)

fig_models.update_layout(
    **CHART_LAYOUT,
    showlegend=False
)

st.plotly_chart(
    fig_models,
    use_container_width=True
)

st.caption(
    "A lower MAE indicates smaller average prediction errors. "
    "All models are evaluated on the same validation months."
)

st.divider()


# ==========================================================
# FUTURE EXPENSE FORECAST
# ==========================================================

st.subheader("Future Expense Forecast")

forecast_months = st.selectbox(
    "Select forecast period",
    options=[1, 2, 3, 6],
    index=2,
    format_func=lambda value: f"Next {value} months"
)


# ==========================================================
# GENERATE FUTURE PREDICTIONS
# ==========================================================

forecast_history = actual_values.copy()

predicted_expenses = []

for step in range(forecast_months):

    next_index = len(forecast_history)

    if best_model_name == "Linear Regression":

        prediction = linear_forecast(
            forecast_history,
            next_index
        )

    elif best_model_name == "3-Month Moving Average":

        prediction = moving_average_forecast(
            forecast_history
        )

    else:

        prediction = naive_forecast(
            forecast_history
        )

    predicted_expenses.append(prediction)

    # Add forecast to history for recursive forecasting.
    forecast_history.append(prediction)


# ==========================================================
# FUTURE MONTH DATES
# ==========================================================

future_dates = pd.period_range(
    start=monthly_data["month"].iloc[-1] + 1,
    periods=forecast_months,
    freq="M"
)

forecast_data = pd.DataFrame({
    "month": future_dates,
    "month_date": future_dates.to_timestamp(),
    "predicted_expense": predicted_expenses
})


# ==========================================================
# FORECAST METRICS
# ==========================================================

total_forecast = forecast_data[
    "predicted_expense"
].sum()

average_forecast = forecast_data[
    "predicted_expense"
].mean()

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Forecasted Expenses",
    f"₹{total_forecast:,.2f}"
)

col2.metric(
    "Average Monthly Forecast",
    f"₹{average_forecast:,.2f}"
)

col3.metric(
    "Forecast Period",
    f"{forecast_months} Months"
)

st.divider()


# ==========================================================
# FORECAST TABLE
# ==========================================================

st.subheader("Predicted Monthly Expenses")

forecast_display = forecast_data[
    ["month_date", "predicted_expense"]
].copy()

st.dataframe(
    forecast_display,
    use_container_width=True,
    hide_index=True,
    column_config={
        "month_date": st.column_config.DateColumn(
            "Forecast Month",
            format="MMM YYYY"
        ),
        "predicted_expense": st.column_config.NumberColumn(
            "Predicted Expenses",
            format="₹%.2f"
        )
    }
)

st.download_button(
    label="Download Expense Forecast",
    data=forecast_display.to_csv(
        index=False
    ).encode("utf-8"),
    file_name="finsight_expense_forecast.csv",
    mime="text/csv"
)

st.divider()


# ==========================================================
# ACTUAL VS PREDICTED CHART
# ==========================================================

st.subheader("Actual vs Predicted Expenses")

historical_chart = monthly_data[
    ["month_date", "actual_expense"]
].copy()

historical_chart = historical_chart.rename(
    columns={
        "actual_expense": "Expenses"
    }
)

historical_chart["Type"] = "Actual"

forecast_chart = forecast_data[
    ["month_date", "predicted_expense"]
].copy()

forecast_chart = forecast_chart.rename(
    columns={
        "predicted_expense": "Expenses"
    }
)

forecast_chart["Type"] = "Predicted"

comparison_data = pd.concat(
    [historical_chart, forecast_chart],
    ignore_index=True
)

fig_forecast = px.line(
    comparison_data,
    x="month_date",
    y="Expenses",
    color="Type",
    markers=True,
    title="Historical and Forecasted Expenses",
    labels={
        "month_date": "Month",
        "Expenses": "Amount (₹)"
    },
    color_discrete_map={
        "Actual": "#2DD4BF",
        "Predicted": "#F59E0B"
    },
    template="plotly_dark"
)

fig_forecast.update_layout(**CHART_LAYOUT)

st.plotly_chart(
    fig_forecast,
    use_container_width=True
)

st.divider()


# ==========================================================
# FINANCIAL RECOMMENDATIONS
# ==========================================================

st.subheader("Financial Recommendations")

if best_mae > 0.3 * max(
    np.mean(validation_actual),
    1
):

    st.warning(
        "The selected model has a relatively high prediction "
        "error compared with actual spending. Collect more "
        "historical data before relying on the forecast."
    )

else:

    st.info(
        "The selected model has a comparatively lower "
        "validation error. Continue monitoring actual "
        "expenses against the forecast."
    )


# Compare forecast with latest completed month.

last_expense = actual_values[-1]

first_prediction = predicted_expenses[0]

if last_expense > 0:

    change = (
        (first_prediction - last_expense)
        / last_expense
    ) * 100

    if change > 0:

        st.write(
            f"The first forecast is approximately "
            f"{change:.1f}% higher than the latest "
            "completed month. Review discretionary spending."
        )

    elif change < 0:

        st.write(
            f"The first forecast is approximately "
            f"{abs(change):.1f}% lower than the latest "
            "completed month."
        )

    else:

        st.write(
            "The first forecast is approximately equal "
            "to the latest completed month's expenses."
        )

else:

    st.write(
        "The latest completed month has zero recorded "
        "expenses, so a percentage comparison is unavailable."
    )


st.caption(
    "Forecasts use historical monthly expenses only. "
    "They do not account for seasonality, income, inflation, "
    "upcoming bills or unexpected expenses. Model performance "
    "depends on the amount and quality of historical data."
)

st.divider()


# ==========================================================
# REFRESH
# ==========================================================

if st.button("Refresh Predictions"):

    st.cache_data.clear()
    st.rerun()


# ==========================================================
# FOOTER
# ==========================================================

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
    Machine Learning Expense Prediction
    <br>
    Powered by Python, PostgreSQL, Pandas and Scikit-learn
</div>
""", unsafe_allow_html=True)
