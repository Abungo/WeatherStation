# This file is executed on every boot (including wake-boot from deepsleep)
import esp
import network
import utime

esp.osdebug(None)

try:
    import config
except ImportError:
    import config_example as config  # fallback if config.py is not yet created


def do_connect():
    sta_if = network.WLAN(network.STA_IF)
    if not sta_if.isconnected():
        print("Connecting to network...")
        sta_if.active(True)
        sta_if.connect(config.WIFI_SSID, config.WIFI_PASSWORD)
        start = utime.ticks_ms()
        timeout_ms = getattr(config, "WIFI_TIMEOUT_MS", 15000)
        while not sta_if.isconnected():
            if utime.ticks_diff(utime.ticks_ms(), start) > timeout_ms:
                print("Wi-Fi connection timed out.")
                return False
            utime.sleep_ms(200)
    print("Network config:", sta_if.ifconfig(), "RSSI:", sta_if.status("rssi"))
    return True


if do_connect():
    if getattr(config, "ENABLE_UFTPD", False):
        import uftpd
        uftpd.restart()
    if getattr(config, "ENABLE_WEBREPL", False):
        import webrepl
        webrepl.start()