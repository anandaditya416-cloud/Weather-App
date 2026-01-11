import os
import sys
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from datetime import datetime

# ----------------------------------
# CONFIG
# ----------------------------------
API_KEY = "81df66b014efb05ab192b6418f1969b8"
BASE_CURRENT = "https://api.openweathermap.org/data/2.5/weather"
BASE_FORECAST = "https://api.openweathermap.org/data/2.5/forecast"

app = Flask(__name__)
CORS(app)

# ----------------------------------
# Helper functions
# ----------------------------------
def fmt_time(ts):
    return datetime.fromtimestamp(ts).strftime("%I:%M %p")

def fmt_day(ts):
    return datetime.fromtimestamp(ts).strftime("%A")

def fmt_date(ts):
    return datetime.fromtimestamp(ts).strftime("%d %b %Y")

def calc_day_length(sunrise, sunset):
    seconds = sunset - sunrise
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    return f"{hours}h {minutes}m"

def intelligence(temp, rain, wind):
    if rain > 60:
        return "Carry an umbrella ☔"
    elif temp > 35:
        return "Very hot weather, stay hydrated"
    elif wind > 20:
        return "Windy conditions today"
    else:
        return "Weather looks good today"

def estimate_uv_index(temp, clouds, dt):
    """
    Estimate UV Index based on temperature, cloud cover, and time of day.
    - Base UV = temp / 5
    - Reduce for cloud cover
    - Adjust for time of day (peak around noon)
    - Clamp between 0 and 11
    """
    # Base UV from temperature
    base_uv = temp / 5.0

    # Reduce for cloud cover (clouds.all is percentage)
    cloud_factor = 1 - (clouds / 100.0) * 0.5  # Reduce up to 50% for full clouds
    uv = base_uv * cloud_factor

    # Time of day adjustment (peak UV around 12 PM)
    hour = datetime.fromtimestamp(dt).hour
    time_factor = 1 - abs(hour - 12) / 12.0  # Peak at noon, 0 at midnight
    uv *= max(0.1, time_factor)  # Minimum 0.1

    # Clamp between 0 and 11
    uv = max(0, min(11, uv))

    return round(uv, 1)

# ----------------------------------
# Health check
# ----------------------------------
@app.route("/")
def home():
    return jsonify({"status": "Flask weather backend running"})

# ----------------------------------
# Weather endpoint by city
# ----------------------------------
@app.route("/weather")
def weather():
    city = request.args.get("city")
    if not city:
        return jsonify({"error": "city parameter is required"}), 400

    try:
        # -----------------------------
        # Current weather (FREE)
        # -----------------------------
        current_res = requests.get(
            BASE_CURRENT,
            params={
                "q": city,
                "appid": API_KEY,
                "units": "metric"
            }
        )
        current_res.raise_for_status()
        cur = current_res.json()

        # -----------------------------
        # Forecast (FREE – 5 day / 3 hour)
        # -----------------------------
        forecast_res = requests.get(
            BASE_FORECAST,
            params={
                "q": city,
                "appid": API_KEY,
                "units": "metric"
            }
        )
        forecast_res.raise_for_status()
        forecast = forecast_res.json()

        # -----------------------------
        # Build hourly forecast (next 8)
        # -----------------------------
        hourly = []
        for item in forecast["list"][:8]:
            hourly.append({
                "time": datetime.fromtimestamp(item["dt"]).strftime("%I %p"),
                "temp": round(item["main"]["temp"]),
                "icon": item["weather"][0]["icon"]
            })

        # -----------------------------
        # Build daily forecast (simple)
        # -----------------------------
        daily_map = {}
        for item in forecast["list"]:
            day = fmt_day(item["dt"])
            temp = item["main"]["temp"]
            if day not in daily_map:
                daily_map[day] = {
                    "high": temp,
                    "low": temp,
                    "icon": item["weather"][0]["icon"]
                }
            else:
                daily_map[day]["high"] = max(daily_map[day]["high"], temp)
                daily_map[day]["low"] = min(daily_map[day]["low"], temp)

        daily = []
        for d, v in list(daily_map.items())[:7]:
            daily.append({
                "day": d,
                "high": round(v["high"]),
                "low": round(v["low"]),
                "icon": v["icon"]
            })

        # -----------------------------
        # Rain chance (best effort)
        # -----------------------------
        rain_chance = 0
        if "pop" in forecast["list"][0]:
            rain_chance = int(forecast["list"][0]["pop"] * 100)

        # -----------------------------
        # Final response
        # -----------------------------
        response = {
            "location": {
                "city": cur["name"],
                "country": cur["sys"]["country"]
            },
            "datetime": {
                "day": fmt_day(cur["dt"]),
                "date": fmt_date(cur["dt"]),
                "local_time": fmt_time(cur["dt"])
            },
            "current": {
                "temperature": round(cur["main"]["temp"]),
                "feels_like": round(cur["main"]["feels_like"]),
                "condition": cur["weather"][0]["main"],
                "icon": cur["weather"][0]["icon"],
                "high": round(cur["main"]["temp_max"]),
                "low": round(cur["main"]["temp_min"])
            },
            "highlights": {
                "rain_chance": rain_chance,
                "uv_index": estimate_uv_index(cur["main"]["temp"], cur["clouds"]["all"], cur["dt"]),
                "wind_speed": round(cur["wind"]["speed"] * 3.6, 1),  # m/s → km/h
                "humidity": cur["main"]["humidity"]
            },
            "sun": {
                "sunrise": fmt_time(cur["sys"]["sunrise"]),
                "sunset": fmt_time(cur["sys"]["sunset"]),
                "day_length": calc_day_length(
                    cur["sys"]["sunrise"], cur["sys"]["sunset"]
                )
            },
            "hourly": hourly,
            "daily": daily,
            "advice": intelligence(
                cur["main"]["temp"],
                rain_chance,
                cur["wind"]["speed"] * 3.6
            )
        }

        return jsonify(response)

    except requests.exceptions.HTTPError as e:
        return jsonify({"error": "Failed to fetch weather data", "details": str(e)}), 500
    except Exception as e:
        return jsonify({"error": "Unexpected error", "details": str(e)}), 500


# ----------------------------------
# Weather endpoint by coordinates
# ----------------------------------
@app.route("/weather/coords")
def weather_coords():
    lat = request.args.get("lat")
    lon = request.args.get("lon")
    if not lat or not lon:
        return jsonify({"error": "lat and lon parameters are required"}), 400

    try:
        # -----------------------------
        # Current weather (FREE)
        # -----------------------------
        current_res = requests.get(
            BASE_CURRENT,
            params={
                "lat": lat,
                "lon": lon,
                "appid": API_KEY,
                "units": "metric"
            }
        )
        current_res.raise_for_status()
        cur = current_res.json()

        # -----------------------------
        # Forecast (FREE – 5 day / 3 hour)
        # -----------------------------
        forecast_res = requests.get(
            BASE_FORECAST,
            params={
                "lat": lat,
                "lon": lon,
                "appid": API_KEY,
                "units": "metric"
            }
        )
        forecast_res.raise_for_status()
        forecast = forecast_res.json()

        # -----------------------------
        # Build hourly forecast (next 8)
        # -----------------------------
        hourly = []
        for item in forecast["list"][:8]:
            hourly.append({
                "time": datetime.fromtimestamp(item["dt"]).strftime("%I %p"),
                "temp": round(item["main"]["temp"]),
                "icon": item["weather"][0]["icon"]
            })

        # -----------------------------
        # Build daily forecast (simple)
        # -----------------------------
        daily_map = {}
        for item in forecast["list"]:
            day = fmt_day(item["dt"])
            temp = item["main"]["temp"]
            if day not in daily_map:
                daily_map[day] = {
                    "high": temp,
                    "low": temp,
                    "icon": item["weather"][0]["icon"]
                }
            else:
                daily_map[day]["high"] = max(daily_map[day]["high"], temp)
                daily_map[day]["low"] = min(daily_map[day]["low"], temp)

        daily = []
        for d, v in list(daily_map.items())[:7]:
            daily.append({
                "day": d,
                "high": round(v["high"]),
                "low": round(v["low"]),
                "icon": v["icon"]
            })

        # -----------------------------
        # Rain chance (best effort)
        # -----------------------------
        rain_chance = 0
        if "pop" in forecast["list"][0]:
            rain_chance = int(forecast["list"][0]["pop"] * 100)

        # -----------------------------
        # Final response
        # -----------------------------
        response = {
            "location": {
                "city": cur["name"],
                "country": cur["sys"]["country"]
            },
            "datetime": {
                "day": fmt_day(cur["dt"]),
                "date": fmt_date(cur["dt"]),
                "local_time": fmt_time(cur["dt"])
            },
            "current": {
                "temperature": round(cur["main"]["temp"]),
                "feels_like": round(cur["main"]["feels_like"]),
                "condition": cur["weather"][0]["main"],
                "icon": cur["weather"][0]["icon"],
                "high": round(cur["main"]["temp_max"]),
                "low": round(cur["main"]["temp_min"])
            },
            "highlights": {
                "rain_chance": rain_chance,
                "uv_index": estimate_uv_index(cur["main"]["temp"], cur["clouds"]["all"], cur["dt"]),
                "wind_speed": round(cur["wind"]["speed"] * 3.6, 1),  # m/s → km/h
                "humidity": cur["main"]["humidity"]
            },
            "sun": {
                "sunrise": fmt_time(cur["sys"]["sunrise"]),
                "sunset": fmt_time(cur["sys"]["sunset"]),
                "day_length": calc_day_length(
                    cur["sys"]["sunrise"], cur["sys"]["sunset"]
                )
            },
            "hourly": hourly,
            "daily": daily,
            "advice": intelligence(
                cur["main"]["temp"],
                rain_chance,
                cur["wind"]["speed"] * 3.6
            )
        }

        return jsonify(response)

    except requests.exceptions.HTTPError as e:
        return jsonify({"error": "Failed to fetch weather data", "details": str(e)}), 500
    except Exception as e:
        return jsonify({"error": "Unexpected error", "details": str(e)}), 500


# ----------------------------------
# Run app
# ----------------------------------
if __name__ == "__main__":
    app.run(debug=True)
