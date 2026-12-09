
import os
import io
import requests
import pandas as pd
import numpy as np
import psycopg2

LOAD_SOURCE = "https://raw.githubusercontent.com/lacourmichaelj/ercot-coastal-forecasting-project/main/ercot_hourly_load_data.csv"
WEATHER_URL = "https://archive-api.open-meteo.com/v1/archive"

WEATHER_COLUMNS = [
    "temperature_2m",
    "relative_humidity_2m",
    "dew_point_2m",
    "apparent_temperature",
    "precipitation",
    "cloud_cover",
    "wind_speed_10m"
]

def clean_load(raw):

  load = raw[["Datetime", "COAST"]].copy()

  load["timestamp"] = pd.to_datetime(
      load["Datetime"],
      errors = "coerce"
  )

  load["coast_mw"] = pd.to_numeric(
      load["COAST"],
      errors = "coerce"
  )

  load["timestamp"] = (
      load["timestamp"]
      .dt.tz_localize(
          "America/Chicago",
          ambiguous="NaT",
          nonexistent="NaT"
      )
      .dt.tz_convert("UTC")
      - pd.Timedelta(hours=1)
  )

  invalid = (
        load["timestamp"].isna()
        | ~np.isfinite(load["coast_mw"])
        | (load["coast_mw"] <= 0)
        | load["timestamp"].duplicated(keep=False)
    )

  rejected = load.loc[invalid].copy()

  clean = load.loc[
        ~invalid, ["timestamp", "coast_mw"]
    ].sort_values("timestamp")

  return clean.reset_index(drop=True), rejected

def extract_weather(start, end):

  frames = []

  for year in range(start.year, end.year + 1):

    first = max(start.date(), pd.Timestamp(year, 1, 1).date())
    last = min(end.date(), pd.Timestamp(year, 12, 31).date())

    params = {
        "latitude": 29.76,
        "longitude": -95.37,
        "start_date": str(first),
        "end_date": str(last),
        "hourly": ",".join(WEATHER_COLUMNS),
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "kmh",
        "precipitation_unit": "mm",
        "models": "era5",
        "timezone": "GMT"
    }

    response = requests.get(
        WEATHER_URL,
        params = params,
        timeout = 120
    )

    response.raise_for_status()

    data = response.json()

    if data["utc_offset_seconds"] != 0:
      raise ValueError("Weather timestamps must be UTC")

    frames.append(pd.DataFrame(data["hourly"]))

    print("Extracted weather:", year)

  return pd.concat(frames, ignore_index=True)

def clean_weather(raw):

  weather = raw.rename(
      columns={"time": "timestamp"}
  ).copy()

  weather["timestamp"] = pd.to_datetime(
      weather["timestamp"],
      utc = True,
      errors = "coerce"
  )

  for col in WEATHER_COLUMNS:
    weather[col] = pd.to_numeric(
        weather[col],
        errors = "coerce"
    )

  invalid = (
      weather["timestamp"].isna()
      | weather["timestamp"].duplicated(keep=False)
      | ~np.isfinite(weather[WEATHER_COLUMNS]).all(axis=1)
      | ~weather["relative_humidity_2m"].between(0, 100)
      | ~weather["cloud_cover"].between(0, 100)
      | (weather["precipitation"] < 0)
      | (weather["wind_speed_10m"] < 0)
  )

  clean = weather.loc[
      ~invalid, ["timestamp"] + WEATHER_COLUMNS
  ]

  return clean.sort_values("timestamp").reset_index(drop=True)

from psycopg2.extras import execute_values

def load_database(database_url, load, weather,
                  raw_load_count, raw_weather_count):

    conn = psycopg2.connect(database_url)
    cursor = conn.cursor()

    with open("schema.sql") as file:
        cursor.execute(file.read())

    cursor.execute("TRUNCATE ercot.hourly_load;")
    cursor.execute("TRUNCATE ercot.hourly_weather;")

    
    load_records = list(load.itertuples(
        index=False, name=None
    ))

    execute_values(cursor, """
        INSERT INTO ercot.hourly_load
        VALUES %s
    """, load_records, page_size=5000)

    # Insert weather data
    weather_records = list(weather.itertuples(
        index=False, name=None
    ))

    execute_values(cursor, """
        INSERT INTO ercot.hourly_weather
        VALUES %s
    """, weather_records, page_size=5000)

    
    cursor.execute("""
        SELECT COUNT(*) FROM ercot.load_weather;
    """)

    matched = cursor.fetchone()[0]

    coverage = matched / len(load)

    if coverage < 0.99:
        conn.rollback()
        cursor.close()
        conn.close()
        raise ValueError("Weather coverage below 99%")

    
    cursor.execute("""
        INSERT INTO ercot.etl_runs (
            source_load_rows,
            rejected_load_rows,
            load_rows,
            weather_rows,
            rejected_weather_rows,
            matched_rows
        )
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (
        raw_load_count,
        raw_load_count - len(load),
        len(load),
        len(weather),
        raw_weather_count - len(weather),
        matched
    ))

    conn.commit()
    cursor.close()
    conn.close()

    print("Electricity records:", len(load))
    print("Weather records:", len(weather))
    print("Matched records:", matched)
    print("Database load successful.")

def read_query(database_url, query):

    conn = psycopg2.connect(database_url)

    try:
        with conn.cursor() as cursor:

            cursor.execute(query)

            rows = cursor.fetchall()
            columns = [col[0] for col in cursor.description]

            return pd.DataFrame(rows, columns=columns)

    finally:
        conn.close()

from pathlib import Path

def run_pipeline(database_url):

  source = Path(__file__).with_name(
      "ercot_hourly_load_data.csv"
  )

  if source.exists():
    raw_load = pd.read_csv(source)
  else:
    raw_load = pd.read_csv(LOAD_SOURCE)

  load, rejected = clean_load(raw_load)

  start = load["timestamp"].min()
  end = load["timestamp"].max()

  raw_weather = extract_weather(start, end)
  weather = clean_weather(raw_weather)

  load_database(
      database_url,
      load,
      weather,
      len(raw_load),
      len(raw_weather)
  )
      
if __name__ == "__main__":
  run_pipeline(os.environ["DATABASE_URL"])      