# ============================================================
# WeatherNow - Forecast Processing
# ============================================================

from collections import defaultdict
from datetime import datetime


# ============================================================
# Get Next Forecast Items
# ============================================================

def get_hourly_forecast(forecast_data, count=2):

    forecast_list = forecast_data.get(
        "list",
        []
    )

    return forecast_list[:count]


# ============================================================
# Group Forecast By Day
# ============================================================

def group_forecast_by_day(forecast_data):

    grouped = defaultdict(list)

    for item in forecast_data.get(
        "list",
        []
    ):

        date_key = datetime.fromtimestamp(
            item["dt"]
        ).strftime(
            "%Y-%m-%d"
        )

        grouped[date_key].append(item)

    return grouped


# ============================================================
# Get 5-Day Forecast
# ============================================================

def get_daily_forecast(
    forecast_data,
    days=5
):

    grouped = group_forecast_by_day(
        forecast_data
    )

    dates = list(
        grouped.keys()
    )[:days]

    result = []

    for date_key in dates:

        items = grouped[date_key]

        temperatures = [
            item["main"]["temp"]
            for item in items
        ]

        # Select forecast closest to noon
        representative = min(
            items,
            key=lambda item:
            abs(
                datetime.fromtimestamp(
                    item["dt"]
                ).hour - 12
            )
        )

        result.append(
            {
                "date": date_key,
                "items": items,
                "high": max(temperatures),
                "low": min(temperatures),
                "representative": representative
            }
        )

    return result


# ============================================================
# Get Forecast Date
# ============================================================

def format_forecast_date(date_string):

    date_object = datetime.strptime(
        date_string,
        "%Y-%m-%d"
    )

    day = date_object.strftime(
        "%A"
    )

    date_text = date_object.strftime(
        "%d %b"
    )

    return f"{day[:3]}  {date_text}"