import os
import json
import hashlib
import secrets
import getpass
import requests

USERS_FILE = "users.json"

# ----------------- ADMIN ACCOUNT -----------------
ADMIN_USER = "rishi"
ADMIN_PASS = "1234"

city_coords = {
    "boston": (42.3601, -71.0589),
    "new york": (40.7128, -74.0060),
    "los angeles": (34.0522, -118.2437),
    "chicago": (41.8781, -87.6298),
    "houston": (29.7604, -95.3698),
    "miami": (25.7617, -80.1918),
    "philadelphia": (39.9526, -75.1652),
    "san antonio": (29.4241, -98.4936),
    "san diego": (32.7157, -117.1611),
    "dallas": (32.7767, -96.7970),
    "san jose": (37.3382, -121.8863),
    "austin": (30.2672, -97.7431),
    "jacksonville": (30.3322, -81.6557),
    "fort worth": (32.7555, -97.3308),
    "columbus": (39.9612, -82.9988),
    "san francisco": (37.7749, -122.4194),
    "charlotte": (35.2271, -80.8431),
    "indianapolis": (39.7684, -86.1581),
    "seattle": (47.6062, -122.3321),
    "denver": (39.7392, -104.9903),
    "washington": (38.9072, -77.0369),
    "baltimore": (39.2904, -76.6122),
    "atlanta": (33.7490, -84.3880),
    "detroit": (42.3314, -83.0458),
    "minneapolis": (44.9778, -93.2650),
    "orlando": (28.5383, -81.3792),
    "las vegas": (36.1699, -115.1398),
    "portland": (45.5152, -122.6784),
    "salt lake city": (40.7608, -111.8910),
    "tampa": (27.9506, -82.4570),
    "new orleans": (29.9511, -90.0715),
    "honolulu": (21.3069, -157.8583),
    "kansas city": (39.0997, -94.5786)
}

def get_weather(city_name):
    city_key = city_name.lower().strip()
    for k in city_coords:
        if city_key.replace(" ", "") == k.replace(" ", ""):
            city_key = k
            break
    if city_key not in city_coords:
        print("City not found in local list. Try again.\n")
        return

    lat, lon = city_coords[city_key]
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except Exception as e:
        print("Failed to fetch weather:", e)
        return

    data = response.json()
    weather = data.get('current_weather')
    if not weather:
        print("Weather data not available.\n")
        return

    print(f"\nWeather in {city_key.title()}:")
    print(f"Temperature: {weather['temperature']}°C")
    print(f"Wind Speed: {weather['windspeed']} km/h")
    print(f"Weather Code: {weather['weathercode']}\n")

# ----------------- USER STORAGE & HASHING -----------------
def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)

def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_bytes(16)
    else:
        salt = bytes.fromhex(salt)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return salt.hex(), dk.hex()

def verify_password(stored_salt_hex, stored_hash_hex, password_attempt):
    _, attempt_hash = hash_password(password_attempt, salt=stored_salt_hex)
    return attempt_hash == stored_hash_hex

# ----------------- AUTH FUNCTIONS -----------------
def register(users):
    print("\n=== Register new user ===")
    while True:
        username = input("Choose a username: ").strip()
        if not username:
            print("Username cannot be empty.")
            continue
        if username in users or username == ADMIN_USER:
            print("Username already exists. Pick another.")
            continue
        break

    while True:
        password = getpass.getpass("Choose a password: ")
        password2 = getpass.getpass("Confirm password: ")
        if password != password2:
            print("Passwords do not match, try again.")
            continue
        if len(password) < 6:
            print("Password too short. Use at least 6 characters.")
            continue
        break

    salt_hex, hash_hex = hash_password(password)
    users[username] = {"salt": salt_hex, "hash": hash_hex}
    save_users(users)
    print(f"User '{username}' registered successfully!\n")

def login(users):
    print("=== Login ===")
    attempts = 3
    while attempts > 0:
        username = input("Username: ").strip()
        password = getpass.getpass("Password: ")

        # Check admin first
        if username == ADMIN_USER and password == ADMIN_PASS:
            print("Hi Admin! You are logged in.\n")
            return username

        user = users.get(username)
        if user and verify_password(user["salt"], user["hash"], password):
            print(f"Login successful! Welcome, {username}.\n")
            return username
        else:
            attempts -= 1
            print(f"Invalid credentials. Attempts left: {attempts}\n")
    print("Too many failed attempts.")
    return None

# ----------------- MAIN MENU -----------------
def main():
    users = load_users()

    while True:
        print("1) Login")
        print("2) Register")
        print("3) Exit")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            user = login(users)
            if user:
                if user == ADMIN_USER:
                    # Admin special greeting
                    while True:
                        cmd = input("Admin Menu (type 'logout' to exit): ").strip().lower()
                        if cmd in ("logout", "exit"):
                            print("Logged out.\n")
                            break
                        print("Hi Admin! You can manage the system here.\n")
                else:
                    # Normal user weather loop
                    while True:
                        city_input = input("Enter city name (or 'logout' to sign out): ").strip()
                        if city_input.lower() in ("logout", "exit"):
                            print("Logged out.\n")
                            break
                        get_weather(city_input)
        elif choice == "2":
            register(users)
            users = load_users()
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Choose 1, 2 or 3.\n")

if __name__ == "__main__":
    main()
