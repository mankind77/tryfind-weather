# Open-Meteo API
GEOCODING_BASE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_BASE_URL = "https://api.open-meteo.com/v1/forecast"
REQUEST_TIMEOUT = 15
HOURS_PER_PAGE = 24
FORECAST_DAYS = 3
MAX_SEARCH_RESULTS = 8
GEOCODING_LIMIT = 8
TEMP_UNIT = "celsius"
WIND_SPEED_UNIT = "kmh"

HOURLY_PARAMS = [
    "temperature_2m", "relative_humidity_2m", "apparent_temperature",
    "precipitation_probability", "precipitation", "weather_code",
    "wind_speed_10m", "wind_gusts_10m", "wind_direction_10m",
    "pressure_msl", "visibility",
]

DAILY_PARAMS = [
    "weather_code", "temperature_2m_max", "temperature_2m_min",
    "apparent_temperature_max", "apparent_temperature_min",
    "sunrise", "sunset", "precipitation_sum",
    "precipitation_probability_max", "wind_speed_10m_max", "wind_gusts_10m_max",
]

CURRENT_PARAMS = [
    "temperature_2m", "relative_humidity_2m", "apparent_temperature",
    "weather_code", "wind_speed_10m", "wind_direction_10m",
]

WIND_DIRECTION_MAP = {
    (0, 22.5): "北", (22.5, 67.5): "东北", (67.5, 112.5): "东",
    (112.5, 157.5): "东南", (157.5, 202.5): "南", (202.5, 247.5): "西南",
    (247.5, 292.5): "西", (292.5, 337.5): "西北", (337.5, 360): "北",
}

LANG = "zh"
