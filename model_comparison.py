
import os
import pandas as pd
import numpy as np

from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from xgboost import XGBRegressor

from etl import read_query

def prepare_data(database_url):

  query = """
  SELECT *
  FROM ercot.load_weather
  ORDER BY timestamp;
  """

  df = read_query(database_url, query)
  df["timestamp"] = pd.to_datetime(
      df["timestamp"], utc=True
  )

  local = df["timestamp"].dt.tz_convert(
      "America/Chicago"
  )

  df["hour"] = local.dt.hour
  df["dayofweek"] = local.dt.dayofweek
  df["quarter"] = local.dt.quarter
  df["month"] = local.dt.month
  df["year"] = local.dt.year
  df["dayofyear"] = local.dt.dayofyear

  return df.dropna()

from etl import read_query

calendar = [
    "hour",
    "dayofweek",
    "quarter",
    "month",
    "year",
    "dayofyear"
]

weather = [
    "temperature_2m",
    "relative_humidity_2m",
    "dew_point_2m",
    "apparent_temperature",
    "precipitation",
    "cloud_cover",
    "wind_speed_10m"
]

def evaluate(database_url):

    df = prepare_data(database_url)

    train = df[df["year"] < 2021]
    test = df[df["year"] >= 2021]

    models = {
        "Linear Regression": LinearRegression(),
        "Decision Tree": DecisionTreeRegressor(
            max_depth=10, random_state=42
        ),
        "Random Forest": RandomForestRegressor(
            n_estimators=50, max_depth=10,
            random_state=42
        ),
        "XGBoost": XGBRegressor(
            n_estimators=300, max_depth=6,
            random_state=42
        )
    }

    experiments = {
        "Calendar": calendar,
        "Calendar + Weather": calendar + weather
    }

    results = []

    predictions = test[
        ["timestamp", "coast_mw"]
    ].copy()

    for experiment, features in experiments.items():

        for name, model in models.items():

            model.fit(
                train[features],
                train["coast_mw"]
            )

            pred = model.predict(test[features])

            rmse = np.sqrt(np.mean(
                (test["coast_mw"] - pred)**2
            ))

            mae = mean_absolute_error(
                test["coast_mw"], pred
            )

            results.append([
                name, experiment, rmse, mae
            ])

            if name == "XGBoost":
                predictions[experiment] = pred

            print(name, experiment, rmse)

    results = pd.DataFrame(
        results,
        columns=["Model", "Features", "RMSE", "MAE"]
    )

    os.makedirs("results", exist_ok=True)

    results.to_csv(
        "results/model_comparison.csv", index=False
    )

    predictions.to_csv(
        "results/predictions.csv", index=False
    )

    return results


if __name__ == "__main__":
    evaluate(os.environ["DATABASE_URL"])
