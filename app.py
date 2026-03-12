from flask import Flask, render_template, request, redirect, url_for, session, flash
import json, os, requests
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "your_secret_key_here"

USERS_FILE = "users.json"

# ----------------- ADMIN -----------------
ADMIN_USER = "rishi"
ADMIN_PASS = "1234"

# ----------------- CITY DATA -----------------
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

# ----------------- WEATHER FUNCTION -----------------
def get_weather(city_name):
    city_key = city_name.lower().strip()
    for k in city_coords:
        if city_key.replace(" ", "") == k.replace(" ", ""):
            city_key = k
            break
    if city_key not in city_coords:
        return None

    lat, lon = city_coords[city_key]
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
    try:
        resp = requests.get(url, timeout=10)
        data = resp.json()
        return data.get("current_weather")
    except:
        return None

# ----------------- USER STORAGE -----------------
def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)

# ----------------- ROUTES -----------------
@app.route("/")
def index():
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        users = load_users()

        # Admin login
        if username == ADMIN_USER and password == ADMIN_PASS:
            session["username"] = username
            session["is_admin"] = True
            return redirect(url_for("dashboard"))

        # Normal users
        if username in users and check_password_hash(users[username]["hash"], password):
            session["username"] = username
            session["is_admin"] = False
            return redirect(url_for("dashboard"))

        if username not in users:
            flash("User does not exist. Please register.")
            return redirect(url_for("register"))

        flash("Invalid username or password")
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        users = load_users()
        if username in users or username == ADMIN_USER:
            flash("Username already exists")
        else:
            users[username] = {"hash": generate_password_hash(password)}
            save_users(users)
            flash("Registration successful! You can log in now.")
            return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "username" not in session:
        return redirect(url_for("login"))

    username = session["username"]
    is_admin = session.get("is_admin", False)

    if is_admin:
        greeting = f"Hi Admin {username}, welcome!"
        return render_template("dashboard.html", greeting=greeting, weather=None, city=None, username=username)

    weather = None
    city = None
    if request.method == "POST":
        city = request.form["city"]
        weather = get_weather(city)
        if not weather:
            flash("City not found or weather unavailable")
    greeting = f"Welcome {username}!"
    return render_template("dashboard.html", greeting=greeting, weather=weather, city=city, username=username)

@app.route("/logout")
def logout():
    session.pop("username", None)
    session.pop("is_admin", None)
    flash("Logged out successfully")
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
