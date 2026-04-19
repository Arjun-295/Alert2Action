"""
ACOD — Database Seed Script
=============================
Populates the SQLite database with realistic sample devices
and locations spanning campus and hospitality scenarios.

Run directly:  python -m database.seed
"""

from database.connection import init_db, SessionLocal
from database.models import Location, Device
from utils.logger import get_logger

log = get_logger(__name__)


# ──────────────────────────────────────────────
#  Sample Data
# ──────────────────────────────────────────────
SEED_DATA = [
    # ── Hospitality: Oceanview Resort ──
    {
        "location": {
            "site": "Oceanview Resort",
            "structure": "North Tower",
            "wing": "West Wing",
            "floor": 4,
            "room": "N-412",
        },
        "devices": [
            {"device_id": "PB-882", "device_type": "panic_button",
             "description": "Front-desk staff wearable panic button"},
        ],
    },
    {
        "location": {
            "site": "Oceanview Resort",
            "structure": "North Tower",
            "wing": "East Wing",
            "floor": 2,
            "room": "N-208",
        },
        "devices": [
            {"device_id": "FA-201", "device_type": "fire_alarm",
             "description": "Corridor smoke/heat detector"},
        ],
    },
    {
        "location": {
            "site": "Oceanview Resort",
            "structure": "South Tower",
            "wing": None,
            "floor": 1,
            "room": "S-101",
        },
        "devices": [
            {"device_id": "PB-340", "device_type": "panic_button",
             "description": "Lobby security wearable"},
        ],
    },

    # ── Campus: Greenfield University ──
    {
        "location": {
            "site": "Greenfield University",
            "structure": "Science Building",
            "wing": "A-Wing",
            "floor": 3,
            "room": "A-304",
        },
        "devices": [
            {"device_id": "PB-501", "device_type": "panic_button",
             "description": "Lab supervisor emergency button"},
            {"device_id": "GS-502", "device_type": "gas_sensor",
             "description": "Chemistry lab gas leak detector"},
        ],
    },
    {
        "location": {
            "site": "Greenfield University",
            "structure": "Library",
            "wing": None,
            "floor": 1,
            "room": "LIB-100",
        },
        "devices": [
            {"device_id": "FA-601", "device_type": "fire_alarm",
             "description": "Main reading hall smoke detector"},
        ],
    },
    {
        "location": {
            "site": "Greenfield University",
            "structure": "Dormitory Block C",
            "wing": "North",
            "floor": 5,
            "room": "C-512",
        },
        "devices": [
            {"device_id": "PB-710", "device_type": "panic_button",
             "description": "Resident advisor wearable"},
        ],
    },

    # ── Enterprise: Metro Convention Center ──
    {
        "location": {
            "site": "Metro Convention Center",
            "structure": "Main Hall",
            "wing": None,
            "floor": 0,
            "room": "MH-G01",
        },
        "devices": [
            {"device_id": "PB-900", "device_type": "panic_button",
             "description": "Event security wearable"},
            {"device_id": "GD-901", "device_type": "gunshot_detector",
             "description": "Acoustic gunshot detection sensor"},
        ],
    },
]


def seed() -> None:
    """Drop and recreate all data (idempotent for development)."""
    init_db()
    session = SessionLocal()

    # Clear existing data
    session.query(Device).delete()
    session.query(Location).delete()
    session.commit()

    device_count = 0

    for entry in SEED_DATA:
        loc = Location(**entry["location"])
        session.add(loc)
        session.flush()   # assigns loc.id

        for dev_data in entry["devices"]:
            device = Device(**dev_data, location_id=loc.id)
            session.add(device)
            device_count += 1

    session.commit()
    session.close()

    log.info(
        f"Seed complete  →  {len(SEED_DATA)} locations, "
        f"{device_count} devices inserted"
    )


if __name__ == "__main__":
    seed()
