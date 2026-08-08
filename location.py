# ============================================================
# WeatherNow - Location Module
# ============================================================

import requests

from config import (
    API_KEY,
    GEO_URL,
    IPINFO_URL,
    REQUEST_TIMEOUT
)


# ============================================================
# Find Location
# ============================================================

def geocode_location(query):

    query = query.strip()

    if not query:

        raise Exception(
            "Please enter a city name or ZIP code."
        )

    # --------------------------------------------------------
    # ZIP / POSTAL CODE
    # --------------------------------------------------------

    if query.replace("-", "").isdigit():

        return get_zip_location(query)

    # --------------------------------------------------------
    # CITY NAME
    # --------------------------------------------------------

    return get_city_location(query)


# ============================================================
# City Location
# ============================================================

def get_city_location(city):

    url = f"{GEO_URL}/direct"

    params = {
        "q": city,
        "limit": 1,
        "appid": API_KEY
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=REQUEST_TIMEOUT
        )

        if response.status_code == 401:

            raise Exception(
                "Invalid OpenWeatherMap API key."
            )

        response.raise_for_status()

        data = response.json()

        if not data:

            raise Exception(
                f"City '{city}' was not found."
            )

        result = data[0]

        return {
            "name": result.get(
                "name",
                city
            ),
            "state": result.get(
                "state",
                ""
            ),
            "country": result.get(
                "country",
                ""
            ),
            "lat": result["lat"],
            "lon": result["lon"]
        }

    except requests.exceptions.Timeout:

        raise Exception(
            "Location request timed out."
        )

    except requests.exceptions.ConnectionError:

        raise Exception(
            "No internet connection."
        )

    except requests.exceptions.RequestException:

        raise Exception(
            "Unable to connect to location service."
        )


# ============================================================
# ZIP Location
# ============================================================

def get_zip_location(zip_code):

    url = f"{GEO_URL}/zip"

    params = {
        "zip": zip_code,
        "appid": API_KEY
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=REQUEST_TIMEOUT
        )

        if response.status_code == 401:

            raise Exception(
                "Invalid OpenWeatherMap API key."
            )

        if response.status_code == 404:

            raise Exception(
                "ZIP/postal code not found."
            )

        response.raise_for_status()

        data = response.json()

        return {
            "name": data.get(
                "name",
                zip_code
            ),
            "state": "",
            "country": data.get(
                "country",
                ""
            ),
            "lat": data["lat"],
            "lon": data["lon"]
        }

    except requests.exceptions.Timeout:

        raise Exception(
            "ZIP location request timed out."
        )

    except requests.exceptions.ConnectionError:

        raise Exception(
            "No internet connection."
        )

    except requests.exceptions.RequestException:

        raise Exception(
            "Unable to connect to location service."
        )


# ============================================================
# Automatic IP Location
# ============================================================

def get_ip_location():

    try:

        response = requests.get(
            IPINFO_URL,
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        data = response.json()

        city = data.get("city")

        if not city:

            raise Exception(
                "Could not determine your location."
            )

        return city

    except requests.exceptions.Timeout:

        raise Exception(
            "Automatic location request timed out."
        )

    except requests.exceptions.ConnectionError:

        raise Exception(
            "Unable to detect your location."
        )

    except requests.exceptions.RequestException:

        raise Exception(
            "Automatic location service is unavailable."
        )