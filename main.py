# ============================================================
# WeatherNow - Main
# ============================================================

import tkinter as tk

from gui import WeatherApp

from config import (
    APP_TITLE,
    WINDOW_WIDTH,
    WINDOW_HEIGHT
)


def main():

    root = tk.Tk()

    app = WeatherApp(
        root
    )

    root.mainloop()


if __name__ == "__main__":

    main()