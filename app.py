import streamlit as st
import pandas as pd

from etl import read_query

st.set_page_config(layout="wide")

st.title("ERCOT Energy Analytics Platform")

database_url = st.secrets["DATABASE_URL"]

@st.cache_data
def get_data(query):
    return read_query(database_url, query)

#Historical electricity demand
st.header("Historical Electricity Demand")

query = """
SELECT DATE(timestamp at TIME ZONE 'America/Chicago') AS date,
    AVG(coast_mw) AS average_load
FROM ercot.hourly_load
GROUP BY date
ORDER BY date;
"""

daily = get_data(query)

daily["date"] = pd.to_datetime(daily["date"])
daily["year"] = daily["date"].dt.year

year = st.selectbox(
    "Select Year",
    sorted(daily["year"].unique())
)

selected = daily[daily["year"] == year]

st.line_chart(
    selected.set_index("date")["average_load"],
    x_label="Date",
    y_label="Average Daily Demand (MW)"
)

#Temperature Analysis
st.header("Temperature Sensitivity")

query = """
SELECT ROUND(temperature_2m) AS temperature,
    AVG(coast_mw) AS average_load
FROM ercot.load_weather
GROUP BY temperature
ORDER BY temperature;
"""

temperature = get_data(query)

low, high = st.slider(
    "Temperature Range (°F)",
    int(temperature["temperature"].min()),
    int(temperature["temperature"].max()),
    (11,107)
)

selected = temperature[
    (temperature["temperature"] >= low) &
    (temperature["temperature"] <= high)
]

st.line_chart(selected.set_index("temperature"),
x_label="Temperature (°F)",
y_label="Average Electricity Demand (MW)"
)

#Machine learning performance

st.header("Machine Learning Performance")

results = pd.read_csv("results/model_comparison.csv")

comparison = results.pivot(
    index="Model",
    columns="Features",
    values="RMSE"
)

st.bar_chart(
    comparison,
    x_label="Machine Learning Model",
    y_label="RMSE (MW)",
    stack=False
)

model = st.selectbox(
    "Select Model",
    results["Model"].unique()
)

weather = st.checkbox(
    "Include Weather Features",
    value=True
)

if weather:
    features = "Calendar + Weather"
else:
    features = "Calendar"

rmse = comparison.loc[model, features]

st.metric("RMSE (MW)", round(rmse, 2))

st.header("XGBoost Predictions")

predictions = pd.read_csv("results/predictions.csv")

predictions = predictions.rename(
    columns={"coast_mw": "Actual Demand"}
)

predictions["timestamp"] = pd.to_datetime(
    predictions["timestamp"], utc=True
)

hours = st.selectbox(
    "Number of Recent Hours",
    [24, 168, 720]
)

st.line_chart(
    predictions.tail(hours).set_index("timestamp"),
    x_label="Date and Time",
    y_label="Electricity Demand (MW)"
)

st.caption(
    "Predictions use historical weather data."
)

#Download results

st.download_button(
    "Download Model Results",
    results.to_csv(index=False),
    file_name="model_comparison.csv"
)
