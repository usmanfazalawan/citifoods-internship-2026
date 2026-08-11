import customtkinter as ctk
import requests
# ----------------------------
# CONFIG
# ----------------------------
API_KEY = "ac5d602f32fc6e91e3c1019ef6cd1dd8" 
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


def get_weather():
    """Fetch weather data for the city typed in the entry box and update the UI."""
    city = city_entry.get().strip()

    if not city:
        result_label.configure(text="Please enter a city name.", text_color="orange")
        return

    # Show a temporary "loading" state so the UI doesn't feel frozen
    result_label.configure(text="Fetching weather...", text_color="white")
    app.update_idletasks()

    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric"  # Celsius. Change to "imperial" for Fahrenheit.
    }

    try:
        response = requests.get(BASE_URL, params=params, timeout=10)
    except requests.exceptions.ConnectionError:
        result_label.configure(
            text="No internet connection. Please check your network.",
            text_color="red"
        )
        return
    except requests.exceptions.Timeout:
        result_label.configure(
            text="Request timed out. Try again.",
            text_color="red"
        )
        return

    # ----------------------------
    # Handle response by status code
    # ----------------------------
    if response.status_code == 200:
        data = response.json()

        name = data["name"]
        country = data["sys"]["country"]
        temp = data["main"]["temp"]
        feels_like = data["main"]["feels_like"]
        description = data["weather"][0]["description"].title()
        humidity = data["main"]["humidity"]
        wind_speed = data["wind"]["speed"]

        result_text = (
            f"{name}, {country}\n\n"
            f"Temperature: {temp}°C\n"
            f"Feels like: {feels_like}°C\n"
            f"Condition: {description}\n"
            f"Humidity: {humidity}%\n"
            f"Wind speed: {wind_speed} m/s"
        )
        result_label.configure(text=result_text, text_color="white")

    elif response.status_code == 404:
        # This is the key case for "works for all cities" -
        # a typo or nonexistent city name returns 404, not a crash.
        result_label.configure(
            text=f'City "{city}" not found. Check the spelling and try again.',
            text_color="red"
        )

    elif response.status_code == 401:
        result_label.configure(
            text="Invalid API key. Check your API_KEY value.",
            text_color="red"
        )

    else:
        result_label.configure(
            text=f"Error {response.status_code}: Something went wrong.",
            text_color="red"
        )


def on_enter_key(event):
    """Allow pressing Enter in the input box to trigger the search."""
    get_weather()


# ----------------------------
# GUI LAYOUT
# ----------------------------
app = ctk.CTk()
app.title("Weather App")
app.geometry("400x420")
app.resizable(False, False)

title_label = ctk.CTkLabel(app, text="Weather App", font=("Arial", 24, "bold"))
title_label.pack(pady=(25, 15))

city_entry = ctk.CTkEntry(app, placeholder_text="Enter city name (e.g. Lahore)", width=280, height=40)
city_entry.pack(pady=10)
city_entry.bind("<Return>", on_enter_key)  # Enter key also triggers search

search_button = ctk.CTkButton(app, text="Get Weather", command=get_weather, width=200, height=40)
search_button.pack(pady=10)

result_label = ctk.CTkLabel(app, text="", font=("Arial", 14), justify="left")
result_label.pack(pady=25)

app.mainloop()