import requests
from typing import Optional
import config

class WeatherAPIError(Exception):
    pass

class GeocodingError(WeatherAPIError):
    pass

class ForecastError(WeatherAPIError):
    pass

def search_cities(query: str, limit: int = None) -> list[dict]:
    if not query or not query.strip():
        return []
    limit = limit or config.GEOCODING_LIMIT
    params = {"name": query.strip(), "count": limit, "language": config.LANG, "format": "json"}
    try:
        resp = requests.get(config.GEOCODING_BASE_URL, params=params, timeout=config.REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as e:
        raise GeocodingError(f"城市搜索失败: {e}") from e
    results = data.get("results", [])
    if not results:
        return []
    cities = []
    for r in results:
        cities.append({
            "name": r.get("name", "未知"), "country": r.get("country", ""),
            "admin1": r.get("admin1", ""), "latitude": r["latitude"],
            "longitude": r["longitude"], "timezone": r.get("timezone", "UTC"),
            "country_code": r.get("country_code", ""),
        })
    return cities

def _build_forecast_url(lat: float, lon: float, timezone: str) -> str:
    params = {
        "latitude": lat, "longitude": lon, "timezone": timezone,
        "forecast_days": config.FORECAST_DAYS,
        "hourly": ",".join(config.HOURLY_PARAMS),
        "daily": ",".join(config.DAILY_PARAMS),
        "current_weather": "true",
    }
    query_parts = [f"{k}={v}" for k, v in params.items()]
    return f"{config.FORECAST_BASE_URL}?{'&'.join(query_parts)}"

def fetch_forecast(lat: float, lon: float, timezone: str = "auto") -> dict:
    url = _build_forecast_url(lat, lon, timezone)
    try:
        resp = requests.get(url, timeout=config.REQUEST_TIMEOUT)
        resp.raise_for_status()
        raw = resp.json()
    except requests.RequestException as e:
        raise ForecastError(f"天气预报获取失败: {e}") from e
    return _parse_forecast(raw)

def _parse_forecast(raw: dict) -> dict:
    hourly = raw.get("hourly", {})
    daily = raw.get("daily", {})
    current = raw.get("current_weather", {})
    hourly_data = []
    if hourly.get("time"):
        times = hourly["time"]
        for i, t in enumerate(times):
            hourly_data.append({
                "time": t,
                "temperature": hourly.get("temperature_2m", [None])[i],
                "apparent_temperature": hourly.get("apparent_temperature", [None])[i],
                "humidity": hourly.get("relative_humidity_2m", [None])[i],
                "precipitation_probability": hourly.get("precipitation_probability", [None])[i],
                "precipitation": hourly.get("precipitation", [None])[i],
                "weather_code": hourly.get("weather_code", [None])[i],
                "wind_speed": hourly.get("wind_speed_10m", [None])[i],
                "wind_gusts": hourly.get("wind_gusts_10m", [None])[i],
                "wind_direction": hourly.get("wind_direction_10m", [None])[i],
                "pressure": hourly.get("pressure_msl", [None])[i],
                "visibility": hourly.get("visibility", [None])[i],
            })
    daily_data = []
    if daily.get("time"):
        dates = daily["time"]
        for i, d in enumerate(dates):
            daily_data.append({
                "date": d, "weather_code": daily.get("weather_code", [None])[i],
                "temp_max": daily.get("temperature_2m_max", [None])[i],
                "temp_min": daily.get("temperature_2m_min", [None])[i],
                "apparent_temp_max": daily.get("apparent_temperature_max", [None])[i],
                "apparent_temp_min": daily.get("apparent_temperature_min", [None])[i],
                "sunrise": daily.get("sunrise", [None])[i],
                "sunset": daily.get("sunset", [None])[i],
                "precipitation_sum": daily.get("precipitation_sum", [None])[i],
                "precipitation_probability_max": daily.get("precipitation_probability_max", [None])[i],
                "wind_speed_max": daily.get("wind_speed_10m_max", [None])[i],
                "wind_gusts_max": daily.get("wind_gusts_10m_max", [None])[i],
            })
    # Open-Meteo current_weather 字段: windspeed/winddirection/weathercode（无下划线）
    current_data = {
        "temperature": current.get("temperature"),
        "wind_speed": current.get("windspeed"),
        "wind_direction": current.get("winddirection"),
        "weather_code": current.get("weathercode"),
    }
    return {
        "current": current_data, "hourly": hourly_data, "daily": daily_data,
        "timezone": raw.get("timezone", "UTC"),
        "timezone_abbr": raw.get("timezone_abbreviation", "UTC"),
    }

def get_wind_direction_text(degrees: Optional[float]) -> str:
    if degrees is None:
        return "未知"
    for (lo, hi), label in config.WIND_DIRECTION_MAP.items():
        if lo <= degrees < hi:
            return f"{label}风"
    return "未知"

def group_hourly_by_day(hourly_data: list[dict]) -> list[dict]:
    groups = {}
    for h in hourly_data:
        day_key = h["time"][:10]
        if day_key not in groups:
            groups[day_key] = []
        groups[day_key].append(h)
    result = []
    for date_key in sorted(groups.keys()):
        result.append({"date": date_key, "hours": groups[date_key]})
    return result
