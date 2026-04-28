"""
ACOD — Unification Engine
==========================
Queries the relational database using the device_id from an incoming alert
and returns a unified context dictionary containing Location, Organization,
and Personnel details.
"""

from database.connection import SessionLocal
from database.models import Device, Room, Facility, Organization, Personnel
from utils.logger import get_logger

log = get_logger(__name__)

def unify(device_id: str) -> dict | None:
    """
    Look up a device in the database and return a unified context.
    
    Includes:
    - Organization & Facility info
    - Room & Spatial info (floor, wing, svg_id)
    - Personnel info (assigned staff)
    """
    session = SessionLocal()
    try:
        # Perform a joined query to pull all relevant context in one go
        device = session.query(Device).filter(Device.device_id == device_id).first()
        
        if not device:
            log.warning(f"Device not found in registry | device_id={device_id}")
            return None

        room = device.room
        facility = room.facility
        org = facility.organization
        
        # Get the first assigned personnel (if any)
        person = room.personnel[0] if room.personnel else None

        unified = {
            "device_id":          device.device_id,
            "device_type":        device.device_type,
            "device_description": device.description,
            
            "organization":       org.name,
            "facility":           facility.name,
            
            "site":               org.name,        # Mapping back to NENA 'site'
            "structure":          facility.name,   # Mapping back to NENA 'structure'
            "wing":               room.wing or "N/A",
            "floor":              room.floor,
            "room":               room.name,
            "svg_id":             room.svg_id,     # CRITICAL for Dashboard mapping
            
            "personnel": {
                "name": f"{person.first_name} {person.last_name}" if person else "Unknown",
                "role": person.role if person else "N/A",
                "employee_id": person.employee_id if person else "N/A"
            } if person else None
        }

        log.info(
            f"[UNIFIED] device={device_id} -> {unified['organization']} | "
            f"{unified['room']} ({unified['svg_id']}) | Personnel: {unified['personnel']['name'] if unified['personnel'] else 'None'}"
        )

        return unified

    except Exception as e:
        log.error(f"Unification failed for {device_id}: {e}")
        return None
    finally:
        session.close()
