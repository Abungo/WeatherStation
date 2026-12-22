# IoT Weather Monitoring and Visualization System

Minor project for MCA 5th Semester (Dec 2023) — an **ESP32 (MicroPython)** weather station with a **BME280** sensor and **ILI9341** TFT display, paired with a **Flask + SQLite** backend and a **Chart.js** web dashboard.

## Project Structure

- `boot.py`, `main.py`, `bme.py`, `pressure.py` — ESP32 MicroPython firmware
- `config.example.py` — Template for Wi-Fi, API endpoint, pinout, and timer intervals (copy to `config.py`)
- `flask_app.py` — Flask REST API and SQLite persistence (`weather.db`)
- `chart2.html` — Live web dashboard (Chart.js line chart + ProgressBar.js gauges)
- `test_flask_app.py` — Automated pytest suite for the backend API

## Running the Backend Locally

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python flask_app.py
```

Then open `http://127.0.0.1:5000` in your browser.

## Running Tests

```bash
.venv/bin/pytest -v
```

## ESP32 Setup

1. Copy `config.example.py` to `config.py` and set your `WIFI_SSID`, `WIFI_PASSWORD`, and `API_URL`.
2. Flash `config.py`, `boot.py`, `main.py`, `bme.py`, and `pressure.py` (along with the `bme280_float`, `ili9341`, and `xglcd_font` libraries/fonts) to your ESP32.
