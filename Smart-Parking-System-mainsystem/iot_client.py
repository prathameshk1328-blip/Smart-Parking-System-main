import json
from datetime import datetime

try:
    import ibmiotf.device
    IBM_IOT_AVAILABLE = True
except ImportError:
    IBM_IOT_AVAILABLE = False

try:
    import paho.mqtt.client as mqtt
    PAHO_AVAILABLE = True
except ImportError:
    PAHO_AVAILABLE = False

class IoTClient:
    def __init__(self, config):
        self.config = config
        self.client = None
        self._connect()

    def _connect(self):
        if IBM_IOT_AVAILABLE and self.config.get("IOT_ORG", "your-org-id") != "your-org-id":
            try:
                options = {
                    "org": self.config.get("IOT_ORG"),
                    "type": self.config.get("IOT_TYPE"),
                    "id": self.config.get("IOT_ID"),
                    "auth-method": self.config.get("IOT_AUTH_METHOD"),
                    "auth-token": self.config.get("IOT_AUTH_TOKEN")
                }
                self.client = ibmiotf.device.Client(options)
                self.client.connect()
                return
            except Exception:
                self.client = None

        if PAHO_AVAILABLE:
            try:
                self.client = mqtt.Client()
                self.client.connect(self.config.get("MQTT_HOST", "localhost"), self.config.get("MQTT_PORT", 1883), 60)
            except Exception:
                self.client = None

    def publish_status(self, payload):
        if not self.client:
            return False
        message = json.dumps(payload)
        if IBM_IOT_AVAILABLE and isinstance(self.client, ibmiotf.device.Client):
            try:
                self.client.publishEvent("status", "json", payload)
                return True
            except Exception:
                return False
        if PAHO_AVAILABLE:
            try:
                self.client.publish(self.config.MQTT_TOPIC, message)
                return True
            except Exception:
                return False
        return False

    @staticmethod
    def build_payload(event_type, data):
        return {
            "event_type": event_type,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "data": data
        }
