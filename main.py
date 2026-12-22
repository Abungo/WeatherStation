import machine
import time
import pressure
import bme

try:
    import config
except ImportError:
    config = None

BACKLIGHT_PIN = getattr(config, "BACKLIGHT_PIN", 12)
DISPLAY_INTERVAL_MS = getattr(config, "DISPLAY_INTERVAL_MS", 1000)
UPLOAD_INTERVAL_MS = getattr(config, "UPLOAD_INTERVAL_MS", 300000)

pin = machine.Pin(BACKLIGHT_PIN, machine.Pin.OUT)
pin.on()

_measure_due = True
_upload_due = True


def _on_measure_timer(_timer):
    global _measure_due
    _measure_due = True


def _on_upload_timer(_timer):
    global _upload_due
    _upload_due = True


timer1 = machine.Timer(1)
timer2 = machine.Timer(2)
timer1.init(period=DISPLAY_INTERVAL_MS, mode=machine.Timer.PERIODIC, callback=_on_measure_timer)
timer2.init(period=UPLOAD_INTERVAL_MS, mode=machine.Timer.PERIODIC, callback=_on_upload_timer)

while True:
    if _measure_due:
        _measure_due = False
        pressure.measure()
    if _upload_due:
        _upload_due = False
        bme.run()
    time.sleep_ms(100)