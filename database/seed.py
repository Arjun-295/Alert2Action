"""
ACOD — Database Seed Script
=============================
Populates the expanded database schema with Organizations, Facilities,
Rooms (mapped to UI), Personnel, and Devices.
"""

from database.connection import init_db, SessionLocal, Base, _engine
from database.models import Organization, Facility, Room, Personnel, Device
from utils.logger import get_logger

log = get_logger(__name__)

def seed() -> None:
    """Drop and recreate all data."""
    log.info("Dropping all tables ...")
    from database import models
    Base.metadata.drop_all(bind=_engine)
    
    init_db()
    session = SessionLocal()

    # Clear existing data in reverse dependency order
    session.query(Device).delete()
    session.query(Personnel).delete()
    session.query(Room).delete()
    session.query(Facility).delete()
    session.query(Organization).delete()
    session.commit()

    # 1. Create Organizations
    org = Organization(name="Grand Resort Group")
    session.add(org)
    session.flush()

    # 2. Create Facilities
    fac = Facility(name="Oceanview North Tower", organization_id=org.id)
    session.add(fac)
    session.flush()

    # 3. Create Rooms (Mapping to SVG IDs in floors/index.html)
    rooms_data = [
        {"name": "Executive Suite 101", "svg_id": "room_top_1", "floor": 1, "wing": "North"},
        {"name": "Meeting Room A",      "svg_id": "room_top_2", "floor": 1, "wing": "North"},
        {"name": "Meeting Room B",      "svg_id": "room_top_3", "floor": 1, "wing": "North"},
        {"name": "Grand Ballroom",      "svg_id": "room_top_4", "floor": 1, "wing": "North"},
        {"name": "Staff Office 1",      "svg_id": "room_bot_1", "floor": 1, "wing": "South"},
        {"name": "Staff Office 2",      "svg_id": "room_bot_2", "floor": 1, "wing": "South"},
        {"name": "Security Center",     "svg_id": "room_bot_3", "floor": 1, "wing": "South"},
    ]

    rooms = {}
    for r_data in rooms_data:
        room = Room(**r_data, facility_id=fac.id)
        session.add(room)
        session.flush()
        rooms[r_data["svg_id"]] = room

    # 4. Create Personnel
    personnel_data = [
        {"first_name": "Alice", "last_name": "Smith",    "employee_id": "EMP-001", "role": "Manager",    "room_id": rooms["room_top_1"].id},
        {"first_name": "Bob",   "last_name": "Johnson",  "employee_id": "EMP-002", "role": "Coordinator","room_id": rooms["room_top_2"].id},
        {"first_name": "Charlie","last_name": "Davis",   "employee_id": "EMP-003", "role": "Security",   "room_id": rooms["room_bot_3"].id},
    ]

    for p_data in personnel_data:
        person = Personnel(**p_data)
        session.add(person)

    # 5. Create Devices
    devices_data = [
        {"device_id": "PB-101", "device_type": "panic_button", "room_id": rooms["room_top_1"].id, "description": "Suite 101 Panic Button"},
        {"device_id": "PB-102", "device_type": "panic_button", "room_id": rooms["room_bot_3"].id, "description": "Security Center Button"},
        {"device_id": "FA-101", "device_type": "fire_alarm",   "room_id": rooms["room_top_4"].id, "description": "Ballroom Smoke Detector"},
    ]

    for d_data in devices_data:
        device = Device(**d_data)
        session.add(device)

    session.commit()
    session.close()

    log.info("Seed complete: 1 Org, 1 Facility, 7 Rooms, 3 Personnel, 3 Devices.")

if __name__ == "__main__":
    seed()
