"""
Simulasi ESP32 (alternatif jika tidak memakai perangkat/Wokwi).
NIM: 2410010511

- Kirim suhu (simulasi DHT22) tiap 3 detik -> iot/2410010511/sensor/suhu
- Terima relay "ON"/"OFF" (GPIO 26)        <- iot/2410010511/aktuator/relay
- Terima PWM 0-255 (LED GPIO 2)            <- iot/2410010511/aktuator/pwm

Install: pip install paho-mqtt
Jalankan: python simulasi_esp32.py
"""
import random
import time

import paho.mqtt.client as mqtt

BROKER = "broker.hivemq.com"
PORT = 1883
NIM = "2410010511"

TOPIC_SUHU = f"iot/{NIM}/sensor/suhu"
TOPIC_RELAY = f"iot/{NIM}/aktuator/relay"
TOPIC_PWM = f"iot/{NIM}/aktuator/pwm"

INTERVAL = 3  # detik

state = {"relay": "OFF", "pwm": 0}


def on_connect(client, userdata, flags, rc, properties=None):
    print(f"Terhubung ke {BROKER} (rc={rc})")
    client.subscribe([(TOPIC_RELAY, 0), (TOPIC_PWM, 0)])


def on_message(client, userdata, msg):
    payload = msg.payload.decode().strip()
    if msg.topic == TOPIC_RELAY:
        if payload.upper() in ("ON", "OFF"):
            state["relay"] = payload.upper()
            print(f"[GPIO 26] Relay -> {state['relay']}")
    elif msg.topic == TOPIC_PWM:
        try:
            state["pwm"] = max(0, min(255, int(float(payload))))
            persen = round(state["pwm"] / 255 * 100)
            print(f"[GPIO 2] PWM LED -> {state['pwm']} ({persen}%)")
        except ValueError:
            print(f"Nilai PWM tidak valid: {payload}")


try:
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)  # paho-mqtt >= 2.0
except AttributeError:
    client = mqtt.Client()  # paho-mqtt 1.x

client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, PORT, 60)
client.loop_start()

suhu = 28.0
try:
    while True:
        suhu = round(max(20.0, min(40.0, suhu + random.uniform(-0.5, 0.5))), 1)
        client.publish(TOPIC_SUHU, str(suhu))
        print(f"Suhu terkirim: {suhu} C")
        time.sleep(INTERVAL)
except KeyboardInterrupt:
    print("Dihentikan")
    client.loop_stop()
    client.disconnect()