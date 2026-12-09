# ERCOT Coastal Forecasting Project

## Overview

This project explores machine learning approaches for predicting ERCOT coastal electricity demand using time-series feature engineering and regression models. A Python ETL pipeline combines historical electricity demand with Houston weather data and stores the cleaned data in a Neon PostgreSQL database for SQL analysis and interactive visualization.

## Data Sources

* ERCOT historical hourly electricity demand
* Open-Meteo historical weather API

## Models Used

* Linear Regression
* Decision Tree Regressor
* Random Forest Regressor
* XGBoost Regressor

## Technologies

* Python
* Pandas
* NumPy
* Scikit-learn
* XGBoost
* Streamlit
* Docker
* SQL
* PostgreSQL
* Neon
* Requests
* Psycopg2

## Model Results

Models were trained on data before 2021 and tested on data from 2021 onward. Each model was evaluated with calendar features alone and with seven additional weather features.

| Model | Calendar RMSE (MW) | Calendar + Weather RMSE (MW) | RMSE Reduction |
| --- | ---: | ---: | ---: |
| Linear Regression | 2,859.53 | 1,795.27 | 37.22% |
| Decision Tree | 1,973.94 | 1,441.33 | 26.98% |
| Random Forest | 1,919.50 | 1,403.03 | 26.91% |
| XGBoost | 2,024.51 | 1,289.59 | 36.30% |

XGBoost achieved the lowest RMSE after weather integration. These results represent retrospective predictions using historical weather, not live forecasts. Houston weather serves as an approximation for the ERCOT Coastal region.

## Demo

[Live Streamlit Dashboard](https://ercot-energy-analytics.streamlit.app/)

The dashboard includes historical demand by year, temperature sensitivity, model comparisons, XGBoost predictions and CSV downloads.

![Demo](screenshots/demo.png)

![Demo](screenshots/demo2.png)

![Demo](screenshots/demo3.png)

## Running Locally

```bash
python -m venv venv
```

```bash
venv\Scripts\activate
```

```bash
pip install -r requirements.txt
```

Create `.streamlit/secrets.toml` with a read-only PostgreSQL connection string for a database containing the ERCOT tables:

```toml
DATABASE_URL = "your_read_only_connection_string"
```

Do not commit this file to GitHub. The schema and example SQL queries are provided in `schema.sql` and `analytics.sql`. The ETL and model evaluation code is in `etl.py` and `model_comparison.py`.

```bash
streamlit run app.py
```

## Docker

Before building, exclude `.streamlit/secrets.toml` in `.dockerignore` to keep credentials out of the image. Run the following commands from the project directory (the run command uses Bash):

```bash
docker build -t ercot-forecast .
```

```bash
docker run -p 8501:8501 -v "$PWD/.streamlit/secrets.toml:/app/.streamlit/secrets.toml:ro" ercot-forecast
```

