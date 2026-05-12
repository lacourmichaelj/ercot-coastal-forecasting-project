# ERCOT Coastal Load Forecasting

## Overview

This project explores machine learning approaches for forecasting ERCOT coastal electricity demand using time-series feature engineering and regression models.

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

## Demo

!\[Demo](screenshots/demo.png)

!\[Demo](screenshots/demo2.png)

!\[Demo](screenshots/demo3.png)

\---

## Running Locally

```bash
python -m venv venv
```

```bash
venv\\\\Scripts\\\\activate
```

```bash
pip install -r requirements.txt
```

```bash
streamlit run app.py
```

## Docker

```bash
docker build -t ercot-forecast .
```

```bash
docker run -p 8501:8501 ercot-forecast
```

