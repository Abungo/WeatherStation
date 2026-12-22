import math
import os
import sqlite3
from datetime import datetime, timedelta, timezone
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

app = Flask(__name__, template_folder=".")
CORS(app)

IST = timezone(timedelta(hours=5, minutes=30))
DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "weather.db")


def get_db_path():
    return os.environ.get("WEATHER_DB_PATH", DEFAULT_DB_PATH)


def get_connection():
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                temperature REAL NOT NULL,
                humidity REAL NOT NULL,
                pressure REAL NOT NULL
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_readings_timestamp ON readings (timestamp)"
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS realtime_reading (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                timestamp TEXT NOT NULL,
                temperature REAL NOT NULL,
                humidity REAL NOT NULL,
                pressure REAL NOT NULL
            )
            """
        )
        conn.commit()


def _now_ist():
    return datetime.now(timezone.utc).astimezone(IST)


def _parse_float(value):
    if isinstance(value, bool):
        raise ValueError("Boolean is not a valid number")
    num = float(value)
    if math.isnan(num) or math.isinf(num):
        raise ValueError("Non-finite float is not allowed")
    return num


init_db()


@app.route("/", methods=["GET"])
def hello_world():
    return render_template("chart2.html")


@app.route("/api", methods=["POST"])
def api():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON payload"}), 400

    required = ("timestamp", "temperature", "humidity", "pressure")
    missing = [k for k in required if k not in data]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    try:
        temp = _parse_float(data["temperature"])
        humi = _parse_float(data["humidity"])
        pres = _parse_float(data["pressure"])
    except (TypeError, ValueError) as exc:
        return jsonify({"error": f"Invalid numeric value: {exc}"}), 400

    ts = _now_ist().strftime("%Y-%m-%d %H:%M:%S")
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO readings (timestamp, temperature, humidity, pressure) VALUES (?, ?, ?, ?)",
            (ts, temp, humi, pres),
        )
        conn.commit()

    return jsonify({"message": "Data stored successfully", "timestamp": ts}), 201


@app.route("/realtime_api", methods=["POST"])
def realtime_api():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON payload"}), 400

    required = ("temperature", "humidity", "pressure")
    missing = [k for k in required if k not in data]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    try:
        temp = _parse_float(data["temperature"])
        humi = _parse_float(data["humidity"])
        pres = _parse_float(data["pressure"])
    except (TypeError, ValueError) as exc:
        return jsonify({"error": f"Invalid numeric value: {exc}"}), 400

    ts = _now_ist().strftime("%Y-%m-%d %H:%M:%S")
    with get_connection() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO realtime_reading (id, timestamp, temperature, humidity, pressure)
            VALUES (1, ?, ?, ?, ?)
            """,
            (ts, temp, humi, pres),
        )
        conn.commit()

    return jsonify({"message": "Data stored successfully", "timestamp": ts}), 200


@app.route("/get_realtime_data", methods=["GET"])
def get_realtime_data():
    with get_connection() as conn:
        row = conn.execute(
            "SELECT temperature, humidity, pressure FROM realtime_reading WHERE id = 1"
        ).fetchone()

    if row is None:
        return jsonify({"error": "No realtime data available"}), 404

    return jsonify([row["temperature"], row["humidity"], row["pressure"]])


@app.route("/get_time", methods=["GET"])
def get_time():
    return _now_ist().strftime("%Y-%m-%d %H:%M:%S")


@app.route("/get_data", methods=["GET"])
def get_data():
    date_filter = request.args.get("date")
    ds_filter = request.args.get("ds")

    query = "SELECT timestamp, temperature, humidity, pressure FROM readings"
    params = []

    if date_filter:
        query += " WHERE substr(timestamp, 1, 10) = ?"
        params.append(date_filter)
    elif ds_filter == "3":
        cutoff = (_now_ist() - timedelta(hours=24)).strftime("%Y-%m-%d %H:%M:%S")
        query += " WHERE timestamp >= ?"
        params.append(cutoff)

    if ds_filter == "2" and not date_filter:
        query += " ORDER BY id DESC LIMIT 10"
        with get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
        rows = list(reversed(rows))
    else:
        query += " ORDER BY id ASC"
        with get_connection() as conn:
            rows = conn.execute(query, params).fetchall()

    result = [
        [row["timestamp"], row["temperature"], row["humidity"], row["pressure"]]
        for row in rows
    ]
    return jsonify(result)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)