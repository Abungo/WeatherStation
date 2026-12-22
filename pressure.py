import machine
from machine import Pin, SPI
import bme280_float as bme280
from ili9341 import Display, color565
from xglcd_font import XglcdFont

try:
    import config
except ImportError:
    config = None

I2C_ID = getattr(config, "I2C_ID", 0)
I2C_SDA_PIN = getattr(config, "I2C_SDA_PIN", 21)
I2C_SCL_PIN = getattr(config, "I2C_SCL_PIN", 22)

TFT_SCK_PIN = getattr(config, "TFT_SCK_PIN", 14)
TFT_MOSI_PIN = getattr(config, "TFT_MOSI_PIN", 13)
TFT_DC_PIN = getattr(config, "TFT_DC_PIN", 4)
TFT_CS_PIN = getattr(config, "TFT_CS_PIN", 16)
TFT_RST_PIN = getattr(config, "TFT_RST_PIN", 17)
TFT_WIDTH = getattr(config, "TFT_WIDTH", 320)
TFT_HEIGHT = getattr(config, "TFT_HEIGHT", 280)
TFT_ROTATION = getattr(config, "TFT_ROTATION", 90)

i2c = machine.I2C(I2C_ID, sda=Pin(I2C_SDA_PIN), scl=Pin(I2C_SCL_PIN))
bme = bme280.BME280(i2c=i2c)

espresso_dolce = XglcdFont("fonts/Unispace12x24.c", 12, 24)
print("Font loaded.")

spi = SPI(1, baudrate=40000000, sck=Pin(TFT_SCK_PIN), mosi=Pin(TFT_MOSI_PIN))
display = Display(
    spi,
    dc=Pin(TFT_DC_PIN),
    cs=Pin(TFT_CS_PIN),
    rst=Pin(TFT_RST_PIN),
    width=TFT_WIDTH,
    height=TFT_HEIGHT,
    rotation=TFT_ROTATION,
)

CYAN = color565(0, 255, 255)
WHITE = color565(255, 255, 255)


def measure():
    try:
        temp, hpa, hum = bme.values
        alti = bme.altitude
        dew = bme.dew_point
    except Exception as e:
        print("Error reading sensor for display:", e)
        return

    # Pad lines to overwrite trailing characters from previous readings
    display.draw_text(10, 10, "{:<24}".format(f"Temperature:{temp}"), espresso_dolce, CYAN)
    display.draw_text(10, 36, "{:<24}".format(f"Pressure: {hpa}"), espresso_dolce, CYAN)
    display.draw_text(10, 60, "{:<24}".format(f"Humidity: {hum}"), espresso_dolce, WHITE)
    display.draw_text(10, 86, "{:<24}".format(f"Altitude: {alti}"), espresso_dolce, WHITE)
    display.draw_text(10, 112, "{:<24}".format(f"Dew Point: {dew}"), espresso_dolce, WHITE)