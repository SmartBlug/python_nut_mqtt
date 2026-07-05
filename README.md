# python_nut_mqtt

Publishes UPS status (via NUT) to an MQTT topic on a fixed interval.

## Setup

Create a `.env` file next to `docker-compose.yml` (it is git-ignored) with:

```env
# NUT UPS identifier, format: <ups_name>@<nut_server_host>[:port]
UPS_NAME=ups@nut-server-host

# MQTT broker connection
MQTT_HOST=mqtt-broker-host
MQTT_PORT=1883
MQTT_USER=
MQTT_PASSWORD=

# Topic to publish status to
MQTT_TOPIC=infra/ups/status

# Seconds between each publish
PUBLISH_INTERVAL=10
```

Notes:
- `UPS_NAME` must match a UPS name exposed by a reachable NUT server (`upsd`). If that server restricts which clients may query it, the host running this container needs to be allowed there.
- `MQTT_USER`/`MQTT_PASSWORD` can be left empty if the broker allows anonymous connections.

## Run

```bash
docker compose up -d --build
```

## Logs

```bash
docker compose logs -f
```
