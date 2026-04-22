from flask import Flask, request, jsonify
from pymongo import MongoClient
from datetime import datetime
import os

app = Flask(__name__)

MONGO_URI = os.environ.get("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client["app_data"]
photos_col = db["photos"]
locations_col = db["locations"]


@app.route("/")
def home():
    return jsonify({"status": "server running"})


@app.route("/test-db")
def test_db():
    try:
        client.admin.command("ping")
        return jsonify({"database": "connected"})
    except Exception as e:
        return jsonify({"database": "not connected", "error": str(e)})


@app.route("/upload", methods=["POST"])
def upload():
    data = request.json
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if "image" in data:
        photos_col.insert_one({"image": data["image"], "time": now})

    if "lat" in data and "lng" in data:
        locations_col.insert_one({"lat": data["lat"], "lng": data["lng"], "time": now})

    return jsonify({"status": "ok", "time": now})


@app.route("/dashboard")
def dashboard():
    photos = list(photos_col.find({}, {"_id": 0}))
    locations = list(locations_col.find({}, {"_id": 0}))

    html = "<html><head><title>Dashboard</title></head>"
    html += "<body style='background:#111;color:white;font-family:Arial;padding:20px;'>"
    html += "<h1>Photos (" + str(len(photos)) + ")</h1>"
    html += "<div style='display:flex;flex-wrap:wrap;gap:10px;'>"

    for p in photos:
        img = p.get("image", "")
        html += "<img src='data:image/jpeg;base64," + img + "' width='200' style='border-radius:8px;'>"

    html += "</div>"
    html += "<h1>Locations (" + str(len(locations)) + ")</h1><ul>"

    for loc in locations:
        html += "<li>Lat: " + str(loc.get("lat", ""))
        html += " | Lng: " + str(loc.get("lng", ""))
        html += " | Time: " + str(loc.get("time", "")) + "</li>"

    html += "</ul></body></html>"
    return html


if __name__ == "__main__":
    app.run(debug=True)