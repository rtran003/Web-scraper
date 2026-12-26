# Takes the raw JSON list returned by extract.py and turns it into a clean pandas DataFrame ready to be loaded int SQL

import pandas as pd
from datetime import datetime, timezone
import logging

logger = logging.getLogger(__name__)

# Open-Meteo weather codes -> human readable conditions

WEATHER_CODE_MAP = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Rain showers",
    95: "Thunderstorm",
}


def transform(raw_records: list [dict]) -> pd.DataFrame:
    """ Flatten each city's raw JSON payload into one row of a Dataframe"""

    rows = []
    pulled_at = datetime.now(timezone.utc).isoformat()

    for record in raw_records:
        current = record.get("current", {})
        weather_code = current.get("weather_code")

        rows.append(
            {
                "city": record.get("city_name"),
                "temperature_f": current.get("temperature_2m"),
                "humidity_pct": current.get("relative_humidity_2m"),
                "wind_speed_mph": current.get("wind_speed_10m"),
                "condition": WEATHER_CODE_MAP.get(weather_code, "Unknown"),
                "observered_at": current.get("time"),
                "pulled_at_utc": pulled_at,

            }
        )


    df = pd.DataFrame(rows)

    if df.empty:
        logger.warning("Transform produced an empty DataFrame")
        return df

    #Cleanup
    df["temperature_f"] = pd.to_numeric(df["temperature_f"], errors="coerce")
    df["humidity_pct"] = pd.to_numeric(df["humidity_pct"], errors="coerce")
    df["wind_speed_mph"] = pd.to_numeric(df["wind_speed_mph"], errors="coerce")
    df["observed_at"] = pd.to_numeric(df["observed_at"], errors="coerce")

    #Error Handling (Drop rows that fails to parse)
    before = len(df)
    df = df.dropna(subset=["temperature_f"])
    dropped = before - len(df)
    if dropped:
        logger.info(f"Dropped {dropped} rows with missing temperature data")

    df["feels_hot"] = df["temperature_f"] >= 85

    return df.reset_index(drop=True)

if __name__ == "__main__":
    fake_raw = [
        {
            "city_name": "Denver",
            "current": {
                "temperature_2m": 72.5,
                "relative_humidity_2m": 30,
                "wind_speed_10m": 8.2,
                "weather_code": 1,
                "time": "2026-09-26T15:00",
            },
        }
    ]
    print(transform(fake_raw))
