import json
import random
import threading
import time
from datetime import datetime, timedelta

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

# Replace these placeholders with actual IBM Watson IoT Platform credentials if available.
IBM_CREDENTIALS = {
    "org": "your-org-id",
    "type": "ParkingSensor",
    "id": "SmartParkingSim",
    "auth-method": "token",
    "auth-token": "your-auth-token",
    "broker": "ssl://your-org-id.messaging.internetofthings.ibmcloud.com:8883",
    "topic": "iot-2/evt/status/fmt/json"
}

LOCAL_MQTT_BROKER = {"host": "localhost", "port": 1883, "topic": "parking/status"}

PARKING_SLOTS = [f"A{i}" for i in range(1, 21)]

def current_time_iso():
    return datetime.utcnow().isoformat() + "Z"


class ParkingSystem:
    def __init__(self):
        self.slots = {slot: {"status": "Available", "last_updated": current_time_iso()} for slot in PARKING_SLOTS}
        self.vehicles = {}
        self.bookings = {}
        self.log = []
        self.total_entries = 0
        self.total_exits = 0
        self.mqtt_client = None
        self.connect_mqtt()

    def connect_mqtt(self):
        if IBM_IOT_AVAILABLE and IBM_CREDENTIALS["org"] != "your-org-id":
            try:
                options = {
                    "org": IBM_CREDENTIALS["org"],
                    "type": IBM_CREDENTIALS["type"],
                    "id": IBM_CREDENTIALS["id"],
                    "auth-method": IBM_CREDENTIALS["auth-method"],
                    "auth-token": IBM_CREDENTIALS["auth-token"]
                }
                self.mqtt_client = ibmiotf.device.Client(options)
                self.mqtt_client.connect()
                self.log_action("Connected to IBM Watson IoT Platform")
                return
            except Exception as error:
                self.log_action(f"IBM IoT connect failed: {error}")

        if PAHO_AVAILABLE:
            try:
                self.mqtt_client = mqtt.Client()
                self.mqtt_client.connect(LOCAL_MQTT_BROKER["host"], LOCAL_MQTT_BROKER["port"], 60)
                self.log_action("Connected to local MQTT broker")
            except Exception as error:
                self.log_action(f"Local MQTT connect failed: {error}")

    def log_action(self, action):
        entry = {"action": action, "timestamp": current_time_iso()}
        self.log.append(entry)
        print(f"[LOG] {entry['timestamp']} - {action}")

    def publish_event(self, payload):
        message = json.dumps(payload)
        if isinstance(self.mqtt_client, ibmiotf.device.Client):
            try:
                self.mqtt_client.publishEvent("status", "json", payload)
                return True
            except Exception as error:
                self.log_action(f"IBM event publish failed: {error}")
                return False
        elif PAHO_AVAILABLE and self.mqtt_client is not None:
            try:
                self.mqtt_client.publish(LOCAL_MQTT_BROKER["topic"], message)
                return True
            except Exception as error:
                self.log_action(f"MQTT publish failed: {error}")
                return False
        self.log_action("No MQTT client available for publish")
        return False

    def simulate_slot_status(self):
        for slot, data in self.slots.items():
            if data["status"] == "Reserved":
                continue
            new_status = random.choices(["Available", "Occupied"], weights=[0.45, 0.55])[0]
            if new_status != data["status"]:
                data["status"] = new_status
                data["last_updated"] = current_time_iso()

    def publish_snapshot(self):
        payload = {
            "timestamp": current_time_iso(),
            "slots": [{"slot": slot, "status": info["status"], "last_updated": info["last_updated"]}
                      for slot, info in self.slots.items()],
            "summary": self.get_summary()
        }
        self.publish_event(payload)

    def get_summary(self):
        counts = {"Available": 0, "Occupied": 0, "Reserved": 0}
        for status in (slot_info["status"] for slot_info in self.slots.values()):
            counts[status] += 1
        return {
            "total_slots": len(self.slots),
            "available": counts["Available"],
            "occupied": counts["Occupied"],
            "reserved": counts["Reserved"],
            "entry_count": self.total_entries,
            "exit_count": self.total_exits,
            "current_vehicles": self.total_entries - self.total_exits
        }

    def choose_available_slot(self):
        for slot, data in self.slots.items():
            if data["status"] == "Available":
                return slot
        return None

    def vehicle_entry(self, vehicle_number, preferred_slot=None):
        if vehicle_number in self.vehicles and self.vehicles[vehicle_number]["exit_time"] is None:
            return False, "Vehicle already inside."

        slot = preferred_slot if preferred_slot and self.slots.get(preferred_slot, {}).get("status") == "Available" else self.choose_available_slot()
        if slot is None:
            return False, "Parking Full"

        self.slots[slot]["status"] = "Occupied"
        self.slots[slot]["last_updated"] = current_time_iso()
        self.total_entries += 1
        self.vehicles[vehicle_number] = {
            "vehicle_number": vehicle_number,
            "entry_time": datetime.utcnow(),
            "exit_time": None,
            "slot_number": slot,
            "fee": None
        }
        self.log_action(f"Vehicle {vehicle_number} entered and assigned slot {slot}")
        self.publish_snapshot()
        return True, slot

    def vehicle_exit(self, vehicle_number):
        record = self.vehicles.get(vehicle_number)
        if not record or record["exit_time"] is not None:
            return False, "Vehicle not found or already exited."

        exit_time = datetime.utcnow()
        elapsed = exit_time - record["entry_time"]
        hours = max(1, int(elapsed.total_seconds() // 3600) + (1 if elapsed.total_seconds() % 3600 > 0 else 0))
        fee = 20 + max(0, hours - 1) * 10
        record["exit_time"] = exit_time
        record["fee"] = fee

        slot = record["slot_number"]
        if slot in self.slots:
            self.slots[slot]["status"] = "Available"
            self.slots[slot]["last_updated"] = current_time_iso()

        self.total_exits += 1
        self.log_action(f"Vehicle {vehicle_number} exited from slot {slot}, fee ₹{fee}")
        self.publish_snapshot()
        return True, fee

    def book_slot(self, slot_number, vehicle_number):
        if self.slots.get(slot_number, {}).get("status") != "Available":
            return False, "Slot is not available for booking."
        self.slots[slot_number]["status"] = "Reserved"
        self.slots[slot_number]["last_updated"] = current_time_iso()
        self.bookings[slot_number] = {
            "vehicle_number": vehicle_number,
            "booking_time": current_time_iso(),
            "status": "Booked"
        }
        self.log_action(f"Slot {slot_number} booked for {vehicle_number}")
        self.publish_snapshot()
        return True, slot_number

    def cancel_booking(self, slot_number):
        booking = self.bookings.get(slot_number)
        if booking is None:
            return False, "No booking exists for this slot."
        self.slots[slot_number]["status"] = "Available"
        self.slots[slot_number]["last_updated"] = current_time_iso()
        booking["status"] = "Canceled"
        self.log_action(f"Booking for slot {slot_number} canceled")
        self.publish_snapshot()
        return True, slot_number

    def run_sensor_loop(self):
        while True:
            self.simulate_slot_status()
            self.publish_snapshot()
            time.sleep(5)

    def display_summary(self):
        summary = self.get_summary()
        print("\n=== Parking Summary ===")
        print(f"Total Slots: {summary['total_slots']}")
        print(f"Available: {summary['available']}")
        print(f"Occupied: {summary['occupied']}")
        print(f"Reserved: {summary['reserved']}")
        print(f"Vehicles Entered: {summary['entry_count']}")
        print(f"Vehicles Exited: {summary['exit_count']}")
        print(f"Current Vehicles: {summary['current_vehicles']}")
        print("=======================\n")


def main():
    parking_system = ParkingSystem()
    thread = threading.Thread(target=parking_system.run_sensor_loop, daemon=True)
    thread.start()

    while True:
        print("Smart Parking Simulation Menu")
        print("1. Vehicle Entry")
        print("2. Vehicle Exit")
        print("3. Book Slot")
        print("4. Cancel Booking")
        print("5. Show Summary")
        print("6. Exit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            vehicle_number = input("Enter vehicle number: ").strip().upper()
            success, message = parking_system.vehicle_entry(vehicle_number)
            print(f"{message}" if isinstance(message, str) else f"Assigned slot {message}")
        elif choice == "2":
            vehicle_number = input("Enter vehicle number: ").strip().upper()
            success, message = parking_system.vehicle_exit(vehicle_number)
            if success:
                print(f"Exit processed. Fee: ₹{message}")
            else:
                print(message)
        elif choice == "3":
            slot_number = input("Enter slot number to book (e.g. A1): ").strip().upper()
            vehicle_number = input("Enter vehicle number for booking: ").strip().upper()
            success, message = parking_system.book_slot(slot_number, vehicle_number)
            print(f"Slot booked: {message}" if success else message)
        elif choice == "4":
            slot_number = input("Enter slot number to cancel booking: ").strip().upper()
            success, message = parking_system.cancel_booking(slot_number)
            print(f"Canceled booking for: {message}" if success else message)
        elif choice == "5":
            parking_system.display_summary()
        elif choice == "6":
            print("Exiting simulation.")
            break
        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    main()
