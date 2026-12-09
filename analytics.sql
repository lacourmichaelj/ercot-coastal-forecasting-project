-- ERCOT Energy Analytics Platform
-- Electricity demand and weather analysis

-- 1. Minimum and maximum temperature (Fahrenheit)
SELECT
  MIN(temperature_2m) AS min_temperature,
  MAX(temperature_2m) AS max_temperature
FROM ercot.hourly_weather;

-- 2. Top 20 hourly electricity demand observations (MW)
SELECT timestamp, coast_mw
FROM ercot.hourly_load
ORDER BY coast_mw DESC
LIMIT 20;

-- 3. Count electricity demand records
SELECT COUNT(*)
FROM ercot.hourly_load;

-- 4. Count weather records
SELECT COUNT(*)
FROM ercot.hourly_weather;

-- 5. Minimum, maximum and average electricity demand (MW)
SELECT
  MIN(coast_mw) AS minimum_load,
  MAX(coast_mw) AS maximum_load,
  AVG(coast_mw) AS average_load
FROM ercot.hourly_load;

-- 6. Average and peak electricity demand by year (MW)
SELECT
  EXTRACT(YEAR FROM timestamp) AS year,
  AVG(coast_mw) AS average_load,
  MAX(coast_mw) AS peak_load
FROM ercot.hourly_load
GROUP BY year
ORDER BY year;

-- 7. Average electricity demand (MW) by rounded temperature (Fahrenheit)
SELECT
  ROUND(temperature_2m) AS temperature,
  AVG(coast_mw) AS average_load
FROM ercot.load_weather
GROUP BY temperature
ORDER BY temperature;
