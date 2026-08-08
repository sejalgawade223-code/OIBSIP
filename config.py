import os
from dotenv import load_dotenv

load_dotenv()


API_KEY = os.getenv("OPENWEATHERMAP_API_KEY")

BASE_URL = "https://api.openweathermap.org/data/2.5"
GEO_URL = "https://api.openweathermap.org/geo/1.0"
IPINFO_URL = "https://ipinfo.io/json"

REQUEST_TIMEOUT = 10



APP_TITLE = "WeatherNow"

WINDOW_WIDTH = 1150
WINDOW_HEIGHT = 820

DEFAULT_UNITS = "metric"



BG_COLOR = "#eef5f7"
CARD_COLOR = "#ffffff"

TEXT_COLOR = "#17212b"
MUTED_COLOR = "#60717d"

ACCENT_COLOR = "#168aad"
ACCENT_DARK = "#126782"

ERROR_COLOR = "#b42318"