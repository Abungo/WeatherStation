import machine
import utime
import urequests
import bme280_float as bme280

try:
    import config
except ImportError:
    config = None

API_URL = getattr(config, "API_URL", "https://abungo.pythonanywhere.com/api")
TIMEZONE_OFFSET_SEC = getattr(config, "TIMEZONE_OFFSET_SEC", 19800)
I2C_ID = getattr(config, "I2C_ID", 0)
I2C_SDA_PIN = getattr(config, "I2C_SDA_PIN", 21)
I2C_SCL_PIN = getattr(config, "I2C_SCL_PIN", 22)

_i2c = None
_sensor = None


def _get_sensor():
    global _i2c, _sensor
    if _sensor is None:
        _i2c = machine.I2C(I2C_ID, sda=machine.Pin(I2C_SDA_PIN), scl=machine.Pin(I2C_SCL_PIN))
        _sensor = bme280.BME280(i2c=_i2c)
    return _sensor


def read_bme_sensor():
    try:
        sensor = _get_sensor()
        temperature_celsius, pressure_pa, humidity_percentage = sensor.read_compensated_data()
        return temperature_celsius, humidity_percentage, pressure_pa
    except Exception as e:
        print("Error reading BME sensor:", e)
        return None, None, None


def post_data_to_api(temperature, humidity, pressure):
    timestamp = utime.time()
    dt = utime.localtime(timestamp + TIMEZONE_OFFSET_SEC)
    str_time = "{:04d}-{:02d}-{:02d} {:02d}:{:02d}:{:02d}".format(
        dt[0], dt[1], dt[2], dt[3], dt[4], dt[5]
    )

    data = {
        "timestamp": str_time,
        "temperature": round(temperature, 2),
        "humidity": round(humidity, 2),
        "pressure": round(pressure / 100, 2),
    }

    response = None
    try:
        response = urequests.post(API_URL, json=data)
        print("API Response:", response.status_code, response.text)
    except Exception as e:
        print("Error posting data to API:", e)
    finally:
        if response is not None:
            response.close()


def run():
    temperature, humidity, pressure = read_bme_sensor()
    if temperature is None:
        temperature, humidity, pressure = read_bme_sensor()
    if temperature is not None and humidity is not None and pressure is not None:
        post_data_to_api(temperature, humidity, pressure)