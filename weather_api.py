# ============================================================
# WeatherNow - Weather API
# ============================================================

import requests

from config import (
    API_KEY,
    BASE_URL,
    REQUEST_TIMEOUT
)


# ============================================================
# Current Weather
# ============================================================

def get_current_weather(lat, lon, units="metric"):

    url = f"{BASE_URL}/weather"

    params = {
        "lat": lat,
        "lon": lon,
        "appid": API_KEY,
        "units": units
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=REQUEST_TIMEOUT
        )

        if response.status_code == 401:
            raise Exception(
                "Invalid or inactive OpenWeatherMap API key."
            )

        if response.status_code == 429:
            raise Exception(
                "API rate limit reached. Please try again later."
            )

        if response.status_code == 404:
            raise Exception(
                "Weather information not found."
            )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.Timeout:

        raise Exception(
            "Weather service timed out. Please try again."
        )

    except requests.exceptions.ConnectionError:

        raise Exception(
            "No internet connection. Please check your network."
        )

    except requests.exceptions.RequestException as error:

        raise Exception(
            f"Weather API error: {error}"
        )


# ============================================================
# 5-Day Forecast
# ============================================================

def get_forecast(lat, lon, units="metric"):

    url = f"{BASE_URL}/forecast"

    params = {
        "lat": lat,
        "lon": lon,
        "appid": API_KEY,
        "units": units
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=REQUEST_TIMEOUT
        )

        if response.status_code == 401:
            raise Exception(
                "Invalid or inactive OpenWeatherMap API key."
            )

        if response.status_code == 429:
            raise Exception(
                "API rate limit reached. Please try again later."
            )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.Timeout:

        raise Exception(
            "Forecast service timed out."
        )

    except requests.exceptions.ConnectionError:

        raise Exception(
            "No internet connection."
        )

    except requests.exceptions.RequestException as error:

        raise Exception(
            f"Forecast API error: {error}"
        )