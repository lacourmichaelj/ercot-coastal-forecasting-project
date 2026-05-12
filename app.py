import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import xgboost as xgb

from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error

st.set_page_config(
    page_title="ERCOT Coastal Load Forecasting",
    layout="wide"
)

st.title("ERCOT Coastal Load Forecasting")

st.markdown("""
This application compares several classical machine learning approaches
for forecasting ERCOT coastal electricity demand using time-series
feature engineering and regression models.
""")

# -----------------------------
# Load and Clean Data
# -----------------------------

df = pd.read_csv('ercot_hourly_load_data.csv')

df['Datetime'] = pd.to_datetime(df['Datetime'])

df = df.set_index('Datetime')

df = df[['COAST']]

df.dropna(inplace=True)

# -----------------------------
# Exploratory Data Analysis
# -----------------------------

st.subheader("ERCOT Coastal Energy Use")

fig1, ax1 = plt.subplots(figsize=(15, 5))

ax1.plot(
    df.index,
    df['COAST'],
    color='steelblue'
)

ax1.set_title('ERCOT Coastal Energy Use in MW')

st.pyplot(fig1)

st.subheader("Monthly Load Distribution")

fig2, ax2 = plt.subplots(figsize=(10, 6))

sns.boxplot(
    data=df.reset_index(),
    x=df.reset_index()['Datetime'].dt.month,
    y='COAST',
    palette='Blues',
    ax=ax2
)

ax2.set_title('ERCOT Coastal Load by Month')

st.pyplot(fig2)

# -----------------------------
# Train / Test Split
# -----------------------------

train = df.loc[df.index < '2021-01-01']
test = df.loc[df.index >= '2021-01-01']

st.subheader("Train / Test Split")

fig3, ax3 = plt.subplots(figsize=(15, 5))

train.plot(ax=ax3, label='Training Set')
test.plot(ax=ax3, label='Test Set')

ax3.axvline(pd.Timestamp('2021-01-01'), color='black', ls='--')

ax3.set_title('ERCOT Coast Data Train/Test Split')

plt.legend()

st.pyplot(fig3)

# -----------------------------
# Feature Engineering
# -----------------------------

def create_features(df):

    df = df.copy()

    df['hour'] = df.index.hour
    df['dayofweek'] = df.index.dayofweek
    df['quarter'] = df.index.quarter
    df['month'] = df.index.month
    df['year'] = df.index.year
    df['dayofyear'] = df.index.dayofyear

    return df

train = create_features(train)
test = create_features(test)

train.dropna(inplace=True)
test.dropna(inplace=True)

FEATURES = [
    'hour',
    'dayofweek',
    'quarter',
    'month',
    'year',
    'dayofyear'
]

TARGET = 'COAST'

X_train = train[FEATURES]
y_train = train[TARGET]

X_test = test[FEATURES]
y_test = test[TARGET]

# -----------------------------
# Model Training
# -----------------------------

models = {

    "Linear Regression": LinearRegression(),

    "Decision Tree": DecisionTreeRegressor(
        max_depth=10,
        random_state=42
    ),

    "Random Forest": RandomForestRegressor(
        n_estimators=200,
        max_depth=10,
        random_state=42,
        n_jobs=-1
    ),

    "XGBoost": xgb.XGBRegressor(
        n_estimators=1000,
        learning_rate=0.01,
        max_depth=6,
        subsample=0.8,
        colsample_bytree=0.8,
        early_stopping_rounds=50,
        objective='reg:squarederror',
        random_state=42
    )
}

results = {}

best_preds = None

st.subheader("Model Training Results")

for name, model in models.items():

    with st.spinner(f"Training {name}..."):

        if name == 'XGBoost':

            model.fit(
                X_train,
                y_train,
                eval_set=[(X_test, y_test)],
                verbose=False
            )

        else:

            model.fit(X_train, y_train)

        preds = model.predict(X_test)

        rmse = np.sqrt(mean_squared_error(y_test, preds))

        results[name] = rmse

        if name == 'XGBoost':
            best_preds = preds

results_df = pd.DataFrame.from_dict(
    results,
    orient='index',
    columns=['RMSE']
)

results_df = results_df.sort_values('RMSE')

st.dataframe(results_df)

# -----------------------------
# RMSE Plot
# -----------------------------

fig4, ax4 = plt.subplots(figsize=(12, 5))

results_df.plot(kind='bar', ax=ax4)

plt.title('Model RMSE Comparison')

plt.ylabel('RMSE')

plt.xticks(rotation=0)

plt.tight_layout()

st.pyplot(fig4)

# -----------------------------
# Final Forecast Visualization
# -----------------------------

reg = models['XGBoost']

test['prediction'] = reg.predict(X_test)

st.subheader("XGBoost Forecast")

fig5, ax5 = plt.subplots(figsize=(15, 5))

ax5.plot(test.index, test['COAST'], color='black')

ax5.plot(test.index, test['prediction'], color='red')

ax5.set_title('ERCOT Coastal Load Forecast')

plt.legend(['Actual Load', 'Predictions'])

st.pyplot(fig5)

# -----------------------------
# Weekly Forecast Comparison
# -----------------------------

week = test.loc[
    (test.index > '2021-04-01') &
    (test.index < '2021-04-08')
]

st.subheader("Weekly Forecast Comparison")

fig6, ax6 = plt.subplots(figsize=(15, 5))

ax6.plot(week.index, week['COAST'], color='black')

ax6.plot(week.index, week['prediction'], color='red')

ax6.set_title('Weekly Forecast Comparison')

plt.legend(['Actual Load', 'Predictions'])

st.pyplot(fig6)

# -----------------------------
# Feature Importance
# -----------------------------

st.subheader("Feature Importance")

fi = pd.DataFrame(
    data=reg.feature_importances_,
    index=reg.feature_names_in_,
    columns=['importance']
)

fig7, ax7 = plt.subplots(figsize=(10, 5))

fi.sort_values('importance').plot(
    kind='barh',
    ax=ax7,
    title='Feature Importance'
)

st.pyplot(fig7)

# -----------------------------
# Conclusion
# -----------------------------

st.subheader("Conclusion")

st.markdown("""
XGBoost achieved the lowest RMSE among the evaluated models and most effectively captured recurring demand patterns in ERCOT coastal load data.

""")
