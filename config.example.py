# Copy this file to config.py and fill in your local credentials/settings.

WIFI_SSID = "YOUR_WIFI_SSID"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"
WIFI_TIMEOUT_MS = 15000

API_URL = "https://abungo.pythonanywhere.com/api"
TIMEZONE_OFFSET_SEC = 19800  # UTC+5:30 (IST)

# I2C (BME280)
I2C_ID = 0
I2C_SDA_PIN = 21
I2C_SCL_PIN = 22

# SPI TFT Display (ILI9341)
BACKLIGHT_PIN = 12
TFT_SCK_PIN = 14
TFT_MOSI_PIN = 13
TFT_DC_PIN = 4
TFT_CS_PIN = 16
TFT_RST_PIN = 17
TFT_WIDTH = 320
TFT_HEIGHT = 280
TFT_ROTATION = 90

# Intervals
DISPLAY_INTERVAL_MS = 1000
UPLOAD_INTERVAL_MS = 300000  # 5 minutes

# Remote debug services (enable only when needed)
ENABLE_UFTPD = False
ENABLE_WEBREPL = False
