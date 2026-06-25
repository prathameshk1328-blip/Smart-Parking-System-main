from datetime import datetime
from passlib.hash import pbkdf2_sha256 as sha256


def hash_password(password: str) -> str:
    return sha256.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return sha256.verify(password, password_hash)


def calculate_fee(entry_time: datetime, exit_time: datetime) -> int:
    elapsed = exit_time - entry_time
    hours = max(1, int(elapsed.total_seconds() // 3600) + (1 if elapsed.total_seconds() % 3600 > 0 else 0))
    return 20 + max(0, hours - 1) * 10


def build_dashboard_payload(slots, total_entries, total_exits):
    total = len(slots)
    available = sum(1 for slot in slots if slot.status and slot.status.strip().lower() == "available")
    reserved = sum(1 for slot in slots if slot.status and slot.status.strip().lower() == "reserved")
    # Compute occupied as the remainder to keep stats synchronized with the live grid
    occupied = total - available - reserved
    summary = {
        "total_slots": total,
        "available": available,
        "occupied": occupied,
        "reserved": reserved,
        "entry_count": total_entries,
        "exit_count": total_exits,
        "current_vehicles": total_entries - total_exits
    }
    payload = {
        "summary": summary,
        "slots": [
            {
                "slot": slot.slot_number,
                "status": slot.status,
                "last_updated": slot.last_updated.isoformat() if slot.last_updated else None
            }
            for slot in slots
        ]
    }
    return payload
