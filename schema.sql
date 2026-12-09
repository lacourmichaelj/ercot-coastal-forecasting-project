
CREATE SCHEMA IF NOT EXISTS ercot;

CREATE TABLE IF NOT EXISTS ercot.hourly_load (
  timestamp TIMESTAMPTZ PRIMARY KEY,
  coast_mw FLOAT NOT NULL

);

CREATE TABLE IF NOT EXISTS ercot.hourly_weather (
  timestamp TIMESTAMPTZ PRIMARY KEY,
  temperature_2m FLOAT,
  relative_humidity_2m FLOAT,
  dew_point_2m FLOAT,
  apparent_temperature FLOAT,
  precipitation FLOAT,
  cloud_cover FLOAT,
  wind_speed_10m FLOAT
);

CREATE TABLE IF NOT EXISTS ercot.etl_runs (
  run_id SERIAL PRIMARY KEY,
  run_time TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
  source_load_rows INTEGER,
  rejected_load_rows INTEGER,
  load_rows INTEGER,
  weather_rows INTEGER,
  rejected_weather_rows INTEGER,
  matched_rows INTEGER
);

CREATE OR REPLACE VIEW ercot.load_weather AS
SELECT *
FROM ercot.hourly_load
INNER JOIN ercot.hourly_weather
USING (timestamp);
