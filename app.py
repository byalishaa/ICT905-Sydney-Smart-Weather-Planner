from flask import Flask, render_template, request
import requests
from functools import lru_cache

app = Flask(__name__)

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

HEADERS = {
    "User-Agent": "ICT905-Sydney-Smart-Weather-Planner/1.0 (educational student project)"
}

@lru_cache(maxsize=128)
def geocode_location(location):
    """Convert an Australian location name into latitude and longitude."""
    params = {
        "q": location,
        "format": "jsonv2",
        "limit": 1,
        "countrycodes": "au"
    }

    response = requests.get(
        NOMINATIM_URL,
        params=params,
        headers=HEADERS,
        timeout=10
    )
    response.raise_for_status()

    results = response.json()
    if not results:
        return None

    return {
        "display_name": results[0]["display_name"],
        "latitude": float(results[0]["lat"]),
        "longitude": float(results[0]["lon"])
    }


def get_weather(latitude, longitude):
    """Retrieve current conditions and a seven-day forecast."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": ",".join([
            "temperature_2m",
            "apparent_temperature",
            "relative_humidity_2m",
            "precipitation",
            "weather_code",
            "wind_speed_10m"
        ]),
        "daily": ",".join([
            "weather_code",
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_probability_max"
        ]),
        "timezone": "Australia/Sydney",
        "forecast_days": 7
    }

    response = requests.get(WEATHER_URL, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def weather_description(code):
    descriptions = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Slight snow",
        73: "Moderate snow",
        75: "Heavy snow",
        80: "Rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        95: "Thunderstorm"
    }
    return descriptions.get(code, "Weather conditions unavailable")


def suitability(current):
    """Simple transparent rule-based activity recommendation."""
    temperature = current.get("temperature_2m")
    precipitation = current.get("precipitation", 0)
    wind = current.get("wind_speed_10m", 0)

    if temperature is None:
        return "Insufficient data for an activity recommendation."

    if precipitation > 2:
        return "Indoor activities are recommended because rainfall is currently significant."
    if wind > 40:
        return "Outdoor activities may be uncomfortable because winds are strong."
    if 16 <= temperature <= 28 and precipitation <= 0.5 and wind <= 30:
        return "Conditions are generally suitable for outdoor activities."
    if temperature < 12:
        return "Outdoor activities are possible, but warm clothing is recommended."
    if temperature > 32:
        return "Consider limiting strenuous outdoor activity and staying hydrated."

    return "Conditions are mixed; check the forecast before planning a long outdoor activity."


@app.route("/", methods=["GET", "POST"])
def index():
    error = None
    result = None

    if request.method == "POST":
        location = request.form.get("location", "").strip()

        if len(location) < 2 or len(location) > 100:
            error = "Please enter a valid Australian suburb, postcode or place name."
        else:
            try:
                place = geocode_location(location)

                if not place:
                    error = "Location not found. Try a different Australian suburb or postcode."
                else:
                    weather = get_weather(place["latitude"], place["longitude"])
                    current = weather.get("current", {})
                    daily = weather.get("daily", {})

                    forecast = []
                    dates = daily.get("time", [])
                    for i, date in enumerate(dates):
                        forecast.append({
                            "date": date,
                            "description": weather_description(daily.get("weather_code", [None] * len(dates))[i]),
                            "max": daily.get("temperature_2m_max", [None] * len(dates))[i],
                            "min": daily.get("temperature_2m_min", [None] * len(dates))[i],
                            "rain_chance": daily.get("precipitation_probability_max", [None] * len(dates))[i]
                        })

                    result = {
                        "place": place,
                        "current": current,
                        "description": weather_description(current.get("weather_code")),
                        "recommendation": suitability(current),
                        "forecast": forecast
                    }

            except requests.Timeout:
                error = "A data service took too long to respond. Please try again."
            except requests.RequestException as e:
                print("API ERROR:", repr(e), flush=True)
                error = "A third-party data service is temporarily unavailable. Please try again later."
            except (KeyError, TypeError, IndexError):
                error = "The data service returned an unexpected response."

    return render_template("index.html", result=result, error=error)


@app.get("/health")
def health():
    return {"status": "ok"}, 200


if __name__ == "__main__":
    app.run(debug=True)
