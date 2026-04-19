"""
ACOD — Unification Engine  (FR2)
==================================
Queries the local SQL database using the device_id from an
incoming alert and returns the linked spatial/contextual data.
"""

from sqlalchemy.orm import Session

from database.models import Device
from utils.logger import get_logger

log = get_logger(__name__)


def unify(device_id: str, db: Session) -> dict | None:
    """
    Look up a device by its hardware ID and return a unified
    context dictionary containing location + device metadata.

    Returns:
        dict with keys: site, structure, wing, floor, room,
                        device_type, device_description
        None if the device is not found in the registry.
    """
    device = (
        db.query(Device)
        .filter(Device.device_id == device_id)
        .first()
    )

    if device is None:
        log.warning(f"Device not found in registry  |  device_id={device_id}")
        return None

    loc = device.location

    unified = {
        "site":               loc.site,
        "structure":          loc.structure,
        "wing":               loc.wing or "N/A",
        "floor":              int(loc.floor),       # strictly integer per FR3
        "room":               loc.room,
        "device_type":        device.device_type,
        "device_description": device.description or "",
    }

    log.info(
        f"[UNIFIED] device={device_id} -> "
        f"{loc.site} / {loc.structure} / Floor {loc.floor} / {loc.room}"
    )

    return unified
