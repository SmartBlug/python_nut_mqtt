import os
import time
import json
import subprocess
import paho.mqtt.client as mqtt

UPS_NAME = os.getenv("UPS_NAME", "ups@localhost")

MQTT_HOST = os.getenv("MQTT_HOST", "10.10.10.1")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_USER = os.getenv("MQTT_USER", "")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD", "")
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "test/infra/ups/status")
PUBLISH_INTERVAL = int(os.getenv("PUBLISH_INTERVAL", "10"))


def get_ups_data():
    result = subprocess.run(
        ["upsc", UPS_NAME],
        capture_output=True,
        text=True,
        timeout=10
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip())

    data = {}

    for line in result.stdout.splitlines():
        if ": " in line:
            key, value = line.split(": ", 1)
            data[key.strip()] = value.strip()

    return data


def to_int(value):
    try:
        return int(float(value))
    except Exception:
        return None


def to_float(value):
    try:
        return float(value)
    except Exception:
        return None


def main():
    client = mqtt.Client(client_id="synology-ups-mqtt")

    if MQTT_USER:
        client.username_pw_set(MQTT_USER, MQTT_PASSWORD)

    client.connect(MQTT_HOST, MQTT_PORT, 60)
    client.loop_start()

    while True:
        try:
            d = get_ups_data()

            status = d.get("ups.status", "")

            payload = {
                "online": "OL" in status,
                "on_battery": "OB" in status,
                "low_battery": "LB" in status,

                "battery_percent": to_int(d.get("battery.charge")),
                "battery_low_percent": to_int(d.get("battery.charge.low")),
                "runtime_s": to_int(d.get("battery.runtime")),
                "battery_type": d.get("battery.type"),

                "load_percent": to_float(d.get("ups.load")),
                "output_voltage": to_float(d.get("output.voltage")),
                "output_voltage_nominal": to_float(d.get("output.voltage.nominal")),
                "output_frequency_nominal": to_float(d.get("output.frequency.nominal")),

                "manufacturer": d.get("device.mfr") or d.get("ups.mfr"),
                "model": d.get("device.model") or d.get("ups.model"),
                "serial": d.get("device.serial") or d.get("ups.serial"),

                "ups_status": status,
                "timestamp": int(time.time())
            }

            client.publish(
                MQTT_TOPIC,
                json.dumps(payload),
                qos=0,
                retain=True
            )

            print(json.dumps(payload), flush=True)

        except Exception as e:
            payload = {
                "online": False,
                "error": str(e),
                "source": "synology_local_nut",
                "timestamp": int(time.time())
            }

            client.publish(
                MQTT_TOPIC,
                json.dumps(payload),
                qos=0,
                retain=True
            )

            print(json.dumps(payload), flush=True)

        time.sleep(PUBLISH_INTERVAL)


if __name__ == "__main__":
    main()