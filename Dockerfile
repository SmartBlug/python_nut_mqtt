FROM python:3.12-alpine

RUN apk add --no-cache nut

RUN pip install --no-cache-dir paho-mqtt

WORKDIR /app

CMD ["python", "/app/main.py"]