import io

import requests

from PIL import Image, ImageTk

from config import REQUEST_TIMEOUT



def format_temperature(
    temperature,
    units="metric"
):

    if units == "metric":

        return f"{temperature:.0f}°C"

    return f"{temperature:.0f}°F"




def format_wind_speed(
    speed,
    units="metric"
):

    if units == "metric":

        return f"{speed:.1f} m/s"

    return f"{speed:.1f} mph"



def load_weather_icon(
    icon_code,
    size=70
):

    try:

        url = (
            "https://openweathermap.org/img/wn/"
            f"{icon_code}@2x.png"
        )

        response = requests.get(
            url,
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        image = Image.open(
            io.BytesIO(
                response.content
            )
        ).convert("RGBA")

        image.thumbnail(
            (size, size),
            Image.Resampling.LANCZOS
        )

        return ImageTk.PhotoImage(
            image
        )

    except Exception:

        return None




def format_location_name(location):

    parts = [
        location.get("name"),
        location.get("state"),
        location.get("country")
    ]

    return ", ".join(
        part
        for part in parts
        if part
    )



def format_description(
    description
):

    return description.title()