import requests

def get_weather(city_name):
    # Open-Meteo uses latitude and longitude
    # For simplicity, we’ll use a small predefined dictionary of coordinates
    city_coords = {
        "boston": (42.3601, -71.0589),
        "new york": (40.7128, -74.0060),
        "london": (51.5074, -0.1278),
        "paris": (48.8566, 2.3522)
    }

    city_key = city_name.lower()
    if city_key not in city_coords:
        print("City not found in local list. Try another city.")
        return

    lat, lon = city_coords[city_key]
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"

    response = requests.get(url)
    data = response.json()
    weather = data['current_weather']

    print(f"\nWeather in {city_name.title()}:")
    print(f"Temperature: {weather['temperature']}°C")
    print(f"Wind Speed: {weather['windspeed']} km/h")
    print(f"Weather Code: {weather['weathercode']}")

# Main
city_input = input("Enter city name: ").strip()
get_weather(city_input)
