import requests
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

BASE_URL = "https://api.open-meteo.com/v1/forecast"

# Cities to track

CITIES = {

     "Denver": {"lat": 39.7392, "lon": -104.9903},
    "New York": {"lat": 40.7128, "lon": -74.0060},
    "Chicago": {"lat": 41.8781, "lon": -87.6298},
    "Los Angeles": {"lat": 34.0522, "lon": -118.2437},
    "Miami": {"lat": 25.7617, "lon": -80.1918},

}

def extract_city_weather(city_name: str, lat: float, lon: float) -> dict:
    """Call the API for a single city and return the raw JSON response."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
        "hourly": "temperature_2m",
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "forecast_days": 1,
    }

    logger.info(f"Fetching weather for {city_name}...")
    response = requests.get(BASE_URL, params=params, timeout=10)
    response.raise_for_status()  # raises if the API returns an error status

    data = response.json()
    data["city_name"] = city_name  # tag the response with which city it belongs to
    return data


def extract_all() -> list[dict]:
    """Call the API for every city in CITIES. Returns a list of raw JSON dicts."""
    results = []
    for city_name, coords in CITIES.items():
        try:
            raw = extract_city_weather(city_name, coords["lat"], coords["lon"])
            results.append(raw)
        except requests.RequestException as e:
            logger.error(f"Failed to fetch {city_name}: {e}")
    return results


if __name__ == "__main__":
    # Quick manual test: python extract.py
    raw_data = extract_all()
    print(f"Pulled data for {len(raw_data)} cities")
    if raw_data:
        print(raw_data[0])