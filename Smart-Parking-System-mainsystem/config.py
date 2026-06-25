import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "supersecretkey")
    DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
    if DATABASE_URL and (DATABASE_URL.startswith("sqlite:") or "smart_parking_user" not in DATABASE_URL):
        SQLALCHEMY_DATABASE_URI = DATABASE_URL
    else:
        SQLALCHEMY_DATABASE_URI = "sqlite:///smart_parking.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # IBM Watson IoT Platform
    IOT_ORG = os.environ.get("IOT_ORG", "your-org-id")
    IOT_TYPE = os.environ.get("IOT_TYPE", "ParkingSensor")
    IOT_ID = os.environ.get("IOT_ID", "SmartParkingBackend")
    IOT_AUTH_METHOD = os.environ.get("IOT_AUTH_METHOD", "token")
    IOT_AUTH_TOKEN = os.environ.get("IOT_AUTH_TOKEN", "your-auth-token")
    IOT_TOPIC = os.environ.get("IOT_TOPIC", "iot-2/evt/status/fmt/json")
    MQTT_HOST = os.environ.get("MQTT_HOST", "localhost")
    MQTT_PORT = int(os.environ.get("MQTT_PORT", 1883))
    MQTT_TOPIC = os.environ.get("MQTT_TOPIC", "parking/status")
