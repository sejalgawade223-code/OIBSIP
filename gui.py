import threading
import tkinter as tk
from datetime import datetime

from config import (
    APP_TITLE,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    BG_COLOR,
    CARD_COLOR,
    TEXT_COLOR,
    MUTED_COLOR,
    ACCENT_COLOR,
    ACCENT_DARK,
    ERROR_COLOR,
    DEFAULT_UNITS
)

from weather_api import (
    get_current_weather,
    get_forecast
)

from location import (
    geocode_location,
    get_ip_location
)

from forecast import (
    get_hourly_forecast,
    get_daily_forecast
)

from utils import (
    format_temperature,
    format_wind_speed,
    load_weather_icon,
    format_location_name,
    format_description
)




class WeatherApp:

    def __init__(self, root):

        self.root = root

        self.root.title(
            APP_TITLE
        )

        self.root.geometry(
            f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}"
        )

        self.root.minsize(
            900,
            700
        )

        self.root.configure(
            bg=BG_COLOR
        )

        self.units = DEFAULT_UNITS

        self.last_query = ""

        # Keep references to downloaded images
        self.icon_references = []

        self.create_ui()


    def create_ui(self):

       

        header = tk.Frame(
            self.root,
            bg=BG_COLOR
        )

        header.pack(
            fill="x",
            padx=30,
            pady=(25, 5)
        )

        tk.Label(
            header,
            text="WeatherNow",
            bg=BG_COLOR,
            fg=TEXT_COLOR,
            font=(
                "Segoe UI",
                28,
                "bold"
            )
        ).pack(
            anchor="w"
        )

        tk.Label(
            header,
            text=(
                "Real-time weather, "
                "hourly outlook and 5-day forecast"
            ),
            bg=BG_COLOR,
            fg=MUTED_COLOR,
            font=(
                "Segoe UI",
                10
            )
        ).pack(
            anchor="w"
        )

      

        search_frame = tk.Frame(
            self.root,
            bg=BG_COLOR
        )

        search_frame.pack(
            fill="x",
            padx=30,
            pady=15
        )

        self.city_entry = tk.Entry(
            search_frame,
            font=(
                "Segoe UI",
                12
            ),
            bg="white",
            fg=TEXT_COLOR,
            relief="flat"
        )

        self.city_entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=11,
            padx=(0, 10)
        )

        self.city_entry.bind(
            "<Return>",
            lambda event: self.get_weather()
        )


        self.get_button = tk.Button(
            search_frame,
            text="Get Weather",
            command=self.get_weather,
            bg=ACCENT_COLOR,
            fg="white",
            activebackground=ACCENT_DARK,
            activeforeground="white",
            relief="flat",
            font=(
                "Segoe UI",
                10,
                "bold"
            ),
            cursor="hand2",
            padx=20,
            pady=10
        )

        self.get_button.pack(
            side="left",
            padx=5
        )

        
   

        self.location_button = tk.Button(
            search_frame,
            text="Use My Location",
            command=self.use_my_location,
            bg="#34495e",
            fg="white",
            activebackground="#253746",
            activeforeground="white",
            relief="flat",
            font=(
                "Segoe UI",
                10,
                "bold"
            ),
            cursor="hand2",
            padx=15,
            pady=10
        )

        self.location_button.pack(
            side="left"
        )

        

        unit_frame = tk.Frame(
            self.root,
            bg=BG_COLOR
        )

        unit_frame.pack(
            fill="x",
            padx=30
        )

        tk.Label(
            unit_frame,
            text="Temperature:",
            bg=BG_COLOR,
            fg=MUTED_COLOR,
            font=(
                "Segoe UI",
                10
            )
        ).pack(
            side="left"
        )

        self.unit_button = tk.Button(
            unit_frame,
            text="°C",
            command=self.toggle_units,
            bg="white",
            fg=ACCENT_COLOR,
            relief="flat",
            font=(
                "Segoe UI",
                10,
                "bold"
            ),
            cursor="hand2",
            padx=15,
            pady=5
        )

        self.unit_button.pack(
            side="left",
            padx=8
        )


        self.status_label = tk.Label(
            self.root,
            text="Enter a city name or ZIP code.",
            bg=BG_COLOR,
            fg=MUTED_COLOR,
            font=(
                "Segoe UI",
                9
            ),
            anchor="w"
        )

        self.status_label.pack(
            fill="x",
            padx=30,
            pady=(8, 5)
        )

      

        self.content_container = tk.Frame(
            self.root,
            bg=BG_COLOR
        )

        self.content_container.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(5, 25)
        )

    

        self.canvas = tk.Canvas(
            self.content_container,
            bg=BG_COLOR,
            highlightthickness=0,
            borderwidth=0
        )

        self.canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        

        self.scrollbar = tk.Scrollbar(
            self.content_container,
            orient="vertical",
            command=self.canvas.yview
        )

        self.scrollbar.pack(
            side="right",
            fill="y"
        )

        # Connect scrollbar with canvas
        self.canvas.configure(
            yscrollcommand=self.scrollbar.set
        )

       

        self.content_frame = tk.Frame(
            self.canvas,
            bg=BG_COLOR
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.content_frame,
            anchor="nw"
        )

        
       

        self.content_frame.bind(
            "<Configure>",
            self.update_scroll_region
        )

        

        self.canvas.bind(
            "<Configure>",
            self.resize_canvas_content
        )

    

        self.canvas.bind_all(
            "<MouseWheel>",
            self.on_mousewheel
        )

        # Linux mouse wheel support
        self.canvas.bind_all(
            "<Button-4>",
            self.on_mousewheel_linux_up
        )

        self.canvas.bind_all(
            "<Button-5>",
            self.on_mousewheel_linux_down
        )

       

        self.show_welcome()

   

    def update_scroll_region(self, event=None):

        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )

    

    def resize_canvas_content(self, event):

        self.canvas.itemconfig(
            self.canvas_window,
            width=event.width
        )

   
    def on_mousewheel(self, event):

        self.canvas.yview_scroll(
            int(-1 * (event.delta / 120)),
            "units"
        )

    

    def on_mousewheel_linux_up(self, event):

        self.canvas.yview_scroll(
            -1,
            "units"
        )

    

    def on_mousewheel_linux_down(self, event):

        self.canvas.yview_scroll(
            1,
            "units"
        )

   

    def clear_content(self):

        for widget in self.content_frame.winfo_children():

            widget.destroy()

        self.icon_references.clear()

        # Move scrollbar to top
        self.canvas.yview_moveto(0)

        # Update scroll area
        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )

    def show_welcome(self):

        self.clear_content()

        card = tk.Frame(
            self.content_frame,
            bg=CARD_COLOR,
            highlightthickness=1,
            highlightbackground="#dbe5e8"
        )

        card.pack(
            fill="both",
            expand=True
        )

        tk.Label(
            card,
            text="☁",
            bg=CARD_COLOR,
            fg=ACCENT_COLOR,
            font=(
                "Segoe UI",
                50
            )
        ).pack(
            pady=(120, 5)
        )

        tk.Label(
            card,
            text="Search for a location",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=(
                "Segoe UI",
                20,
                "bold"
            )
        ).pack()

        tk.Label(
            card,
            text=(
                "Try Mumbai, London, "
                "New York or a ZIP/postal code."
            ),
            bg=CARD_COLOR,
            fg=MUTED_COLOR,
            font=(
                "Segoe UI",
                11
            )
        ).pack(
            pady=8
        )

   

    def show_error(self, message):

        self.clear_content()

        card = tk.Frame(
            self.content_frame,
            bg=CARD_COLOR,
            highlightthickness=1,
            highlightbackground="#dbe5e8"
        )

        card.pack(
            fill="both",
            expand=True
        )

        tk.Label(
            card,
            text="Weather Unavailable",
            bg=CARD_COLOR,
            fg=ERROR_COLOR,
            font=(
                "Segoe UI",
                20,
                "bold"
            )
        ).pack(
            pady=(150, 10)
        )

        tk.Label(
            card,
            text=message,
            bg=CARD_COLOR,
            fg=MUTED_COLOR,
            font=(
                "Segoe UI",
                11
            ),
            wraplength=700
        ).pack()

    

    def get_weather(self):

        city = self.city_entry.get().strip()

        # Validate input
        if not city:

            self.status_label.config(
                text="Please enter a city name or ZIP code.",
                fg=ERROR_COLOR
            )

            self.show_error(
                "Location input cannot be empty."
            )

            return

        self.last_query = city

        self.set_loading(
            True
        )

        threading.Thread(
            target=self.weather_worker,
            args=(city,),
            daemon=True
        ).start()

  

    def weather_worker(self, city):

        try:

            # Find latitude and longitude
            location = geocode_location(
                city
            )

            # Current weather
            current = get_current_weather(
                location["lat"],
                location["lon"],
                self.units
            )

            # Forecast
            forecast = get_forecast(
                location["lat"],
                location["lon"],
                self.units
            )

            data = {
                "location": location,
                "current": current,
                "forecast": forecast
            }

            self.root.after(
                0,
                lambda: self.display_weather(data)
            )

        except Exception as error:

            self.root.after(
                0,
                lambda: self.handle_error(
                    str(error)
                )
            )

  

    def display_weather(self, data):

        self.set_loading(
            False
        )

        self.status_label.config(
            text="Weather updated successfully.",
            fg=MUTED_COLOR
        )

        self.clear_content()

        current = data["current"]

        forecast = data["forecast"]

        location = data["location"]

     

        top_frame = tk.Frame(
            self.content_frame,
            bg=BG_COLOR
        )

        top_frame.pack(
            fill="x"
        )

        

        current_card = self.create_card(
            top_frame
        )

        current_card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 7)
        )

        self.populate_current_card(
            current_card,
            current,
            location
        )

        

        details_card = self.create_card(
            top_frame
        )

        details_card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(7, 0)
        )

        self.populate_details_card(
            details_card,
            current
        )

       

        tk.Label(
            self.content_frame,
            text="Next 6 Forecast Periods",
            bg=BG_COLOR,
            fg=TEXT_COLOR,
            font=(
                "Segoe UI",
                15,
                "bold"
            )
        ).pack(
            anchor="w",
            pady=(18, 8)
        )

      

        hourly_frame = tk.Frame(
            self.content_frame,
            bg=BG_COLOR
        )

        hourly_frame.pack(
            fill="x"
        )

        self.populate_hourly(
            hourly_frame,
            forecast
        )

       
       

        tk.Label(
            self.content_frame,
            text="5-Day Forecast",
            bg=BG_COLOR,
            fg=TEXT_COLOR,
            font=(
                "Segoe UI",
                15,
                "bold"
            )
        ).pack(
            anchor="w",
            pady=(18, 8)
        )

       

        daily_frame = tk.Frame(
            self.content_frame,
            bg=BG_COLOR
        )

        daily_frame.pack(
            fill="x"
        )

        self.populate_daily(
            daily_frame,
            forecast
        )

        # Update scroll area after loading content
        self.root.after(
            100,
            self.update_scroll_region
        )

   

    def create_card(self, parent):

        return tk.Frame(
            parent,
            bg=CARD_COLOR,
            highlightthickness=1,
            highlightbackground="#dbe5e8"
        )

  

    def populate_current_card(
        self,
        card,
        current,
        location
    ):

     

        tk.Label(
            card,
            text=format_location_name(
                location
            ),
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=(
                "Segoe UI",
                18,
                "bold"
            )
        ).pack(
            anchor="w",
            padx=18,
            pady=(18, 0)
        )



        condition = current[
            "weather"
        ][0]

      

        main_frame = tk.Frame(
            card,
            bg=CARD_COLOR
        )

        main_frame.pack(
            fill="x",
            padx=18,
            pady=10
        )

       

        icon = load_weather_icon(
            condition["icon"],
            95
        )

        if icon:

            tk.Label(
                main_frame,
                image=icon,
                bg=CARD_COLOR
            ).pack(
                side="left"
            )

            self.icon_references.append(
                icon
            )

       

        temperature = current[
            "main"
        ]["temp"]

        tk.Label(
            main_frame,
            text=format_temperature(
                temperature,
                self.units
            ),
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=(
                "Segoe UI",
                42,
                "bold"
            )
        ).pack(
            side="left",
            padx=10
        )

       

        tk.Label(
            main_frame,
            text=format_description(
                condition["description"]
            ),
            bg=CARD_COLOR,
            fg=MUTED_COLOR,
            font=(
                "Segoe UI",
                11
            ),
            wraplength=120
        ).pack(
            side="left"
        )

   
    def populate_details_card(
        self,
        card,
        current
    ):

        tk.Label(
            card,
            text="Current Conditions",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=(
                "Segoe UI",
                13,
                "bold"
            )
        ).pack(
            anchor="w",
            padx=18,
            pady=(18, 10)
        )

       

        feels_like = format_temperature(
            current["main"]["feels_like"],
            self.units
        )

       

        humidity = (
            f'{current["main"]["humidity"]}%'
        )

      
        wind = format_wind_speed(
            current["wind"]["speed"],
            self.units
        )

       

        pressure = (
            f'{current["main"]["pressure"]} hPa'
        )

       

        visibility = (
            f'{current.get("visibility", 0) / 1000:.1f} km'
        )

        rows = [
            ("Feels Like", feels_like),
            ("Humidity", humidity),
            ("Wind Speed", wind),
            ("Pressure", pressure),
            ("Visibility", visibility)
        ]

        

        for label_text, value in rows:

            row = tk.Frame(
                card,
                bg=CARD_COLOR
            )

            row.pack(
                fill="x",
                padx=18,
                pady=4
            )

            tk.Label(
                row,
                text=label_text,
                bg=CARD_COLOR,
                fg=MUTED_COLOR,
                font=(
                    "Segoe UI",
                    10
                )
            ).pack(
                side="left"
            )

            tk.Label(
                row,
                text=value,
                bg=CARD_COLOR,
                fg=TEXT_COLOR,
                font=(
                    "Segoe UI",
                    10,
                    "bold"
                )
            ).pack(
                side="right"
            )



    def populate_hourly(
        self,
        parent,
        forecast
    ):

        # OpenWeatherMap free forecast gives
        # forecast points at 3-hour intervals.
        hourly = get_hourly_forecast(
            forecast,
            6
        )

        for item in hourly:

            card = tk.Frame(
                parent,
                bg=CARD_COLOR,
                highlightthickness=1,
                highlightbackground="#dbe5e8"
            )

            card.pack(
                side="left",
                fill="x",
                expand=True,
                padx=4,
                pady=2
            )

           

            dt = datetime.fromtimestamp(
                item["dt"]
            )

            time_text = dt.strftime(
                "%I:%M %p"
            ).lstrip("0")

            tk.Label(
                card,
                text=time_text,
                bg=CARD_COLOR,
                fg=TEXT_COLOR,
                font=(
                    "Segoe UI",
                    10,
                    "bold"
                )
            ).pack(
                pady=(10, 2)
            )

           

            icon = load_weather_icon(
                item["weather"][0]["icon"],
                55
            )

            if icon:

                tk.Label(
                    card,
                    image=icon,
                    bg=CARD_COLOR
                ).pack()

                self.icon_references.append(
                    icon
                )

           

            tk.Label(
                card,
                text=format_temperature(
                    item["main"]["temp"],
                    self.units
                ),
                bg=CARD_COLOR,
                fg=TEXT_COLOR,
                font=(
                    "Segoe UI",
                    14,
                    "bold"
                )
            ).pack()

           

            tk.Label(
                card,
                text=format_description(
                    item["weather"][0]["description"]
                ),
                bg=CARD_COLOR,
                fg=MUTED_COLOR,
                font=(
                    "Segoe UI",
                    8
                ),
                wraplength=100
            ).pack(
                pady=(0, 10)
            )

  

    def populate_daily(
        self,
        parent,
        forecast
    ):

        daily = get_daily_forecast(
            forecast,
            5
        )

        for day_data in daily:

            card = tk.Frame(
                parent,
                bg=CARD_COLOR,
                highlightthickness=1,
                highlightbackground="#dbe5e8"
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=4,
                pady=2
            )

        

            tk.Label(
                card,
                text=day_data["date"],
                bg=CARD_COLOR,
                fg=TEXT_COLOR,
                font=(
                    "Segoe UI",
                    10,
                    "bold"
                )
            ).pack(
                pady=(10, 3)
            )

            representative = (
                day_data["representative"]
            )

          

            icon = load_weather_icon(
                representative["weather"][0]["icon"],
                60
            )

            if icon:

                tk.Label(
                    card,
                    image=icon,
                    bg=CARD_COLOR
                ).pack()

                self.icon_references.append(
                    icon
                )

            

            tk.Label(
                card,
                text=(
                    f'{format_temperature(day_data["high"], self.units)} / '
                    f'{format_temperature(day_data["low"], self.units)}'
                ),
                bg=CARD_COLOR,
                fg=TEXT_COLOR,
                font=(
                    "Segoe UI",
                    12,
                    "bold"
                )
            ).pack()


            tk.Label(
                card,
                text=format_description(
                    representative["weather"][0]["description"]
                ),
                bg=CARD_COLOR,
                fg=MUTED_COLOR,
                font=(
                    "Segoe UI",
                    8
                ),
                wraplength=130
            ).pack(
                pady=(3, 12)
            )


    def toggle_units(self):

        if self.units == "metric":

            self.units = "imperial"

            self.unit_button.config(
                text="°F"
            )

        else:

            self.units = "metric"

            self.unit_button.config(
                text="°C"
            )

        # Reload weather using new unit
        if self.last_query:

            self.get_weather()

   

    def use_my_location(self):

        self.set_loading(
            True
        )

        self.status_label.config(
            text="Detecting your location...",
            fg=MUTED_COLOR
        )

        threading.Thread(
            target=self.location_worker,
            daemon=True
        ).start()

    

    def location_worker(self):

        try:

            city = get_ip_location()

            self.root.after(
                0,
                lambda: self.location_found(
                    city
                )
            )

        except Exception as error:

            self.root.after(
                0,
                lambda: self.handle_error(
                    str(error)
                )
            )


    def location_found(
        self,
        city
    ):

        self.city_entry.config(
            state="normal"
        )

        self.city_entry.delete(
            0,
            tk.END
        )

        self.city_entry.insert(
            0,
            city
        )

        self.set_loading(
            False
        )

        self.get_weather()

   

    def set_loading(
        self,
        loading
    ):

        if loading:

            self.get_button.config(
                state="disabled"
            )

            self.location_button.config(
                state="disabled"
            )

            self.city_entry.config(
                state="disabled"
            )

            self.status_label.config(
                text="Loading weather data...",
                fg=MUTED_COLOR
            )

        else:

            self.get_button.config(
                state="normal"
            )

            self.location_button.config(
                state="normal"
            )

            self.city_entry.config(
                state="normal"
            )

        self.root.update_idletasks()

    

    def handle_error(
        self,
        message
    ):

        self.set_loading(
            False
        )

        self.status_label.config(
            text=message,
            fg=ERROR_COLOR
        )

        self.show_error(
            message
        )