from flask import Flask, request, jsonify, render_template_string
from pymongo import MongoClient
from datetime import datetime
import os
import base64

app = Flask(__name__)

MONGO_URI = os.environ.get("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client["app_data"]
photos_col = db["photos"]
locations_col = db["locations"]

DASHBOARD_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Dashboard</title>
    <style>
        body { background: #111; color: white; font-family: Arial; padding: 20px; }
        h1 { color: #0f0; }
        .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
        .card { background: #222; padding: 10px; border-radius: 8px; }
        .card img { width: 100%; border-radius: 5px; }
        .loc { background: #1a1a2e; padding: 10px; margin: 5px 0; border-radius: 5px; }
    </style>
</head>
<body>
    <h1>📸 Photos ({{ photos|length }})</h1>
    <div class="grid">
        {% for p in photos %}
        <div class="card">
            <img src="data:image/jpeg;base64,{{ p.image }}">
            <p>{{ p.time }}</p>
        </div>
        {% endfor %}
    </div>
    <h1>📍 Locations ({{ locations|length }})</h1>
    {% for l in locations %}
    <div class="loc">
        <b>Lat:</b> {{ l.lat }} | <b>Lng:</b> {{ l.lng }} | <b>Time:</b> {{ l.time }}
        <br>
        <a href="https://maps.google.com/?q={{ l.lat }},{{ l.lng }}" target="_blank" style="color:#0ff;">Google Maps</a>
    </div>
    {% endfor %}
</body>
</html>
"""

@app.route("/")
def home():
    return jsonify({
        "status": "running",
        "photos": photos_col.count_documents({}),
        "locations": locations_col.count_documents({})
    })

@app.route("/test-db")
def test_db():
    try:
        client.admin.command("ping")
        return jsonify({"database": "connected"})
    except Exception as e:
        return jsonify({"database": "error", "detail": str(e)})

@app.route("/upload", methods=["POST"])
def upload():
    data = request.json
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if "image" in data:
        photos_col.insert_one(