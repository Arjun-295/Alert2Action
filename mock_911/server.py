"""
ACOD — Mock 9-1-1 / RapidSOS CAD Server
==========================================
Simulates a municipal Public Safety Answering Point (PSAP)
that receives EIDO payloads from the ACOD dispatch engine.

Validates the incoming payload structure and returns a
CAD incident ID, mimicking the real RapidSOS clearinghouse.
"""

import uuid
from datetime import datetime, timezone

from fastapi import FastAPI, Request, HTTPException
from utils.logger import get_logger

log = get_logger(__name__)

# ──────────────────────────────────────────────
#  FastAPI Application
# ──────────────────────────────────────────────
app = FastAPI(
    title="Mock Municipal 9-1-1 / RapidSOS CAD",
    description="Simulates a PSAP receiving EIDO digital dispatches.",
    version="1.0.0",
)


@app.post("/api/v1/emergency/dispatch")
async def receive_dispatch(request: Request):
    """
    Receive an EIDO JSON payload from the ACOD dispatch engine.

    Validates the basic structure, logs the dispatch details as a
    9-1-1 operator would see them, and returns a CAD incident ID.
    """
    # ── Authenticate ──
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        log.warning("Rejected dispatch — missing or invalid Authorization header")
        raise HTTPException(status_code=401, detail="Unauthorized")

    # ── Parse payload ──
    try:
        eido_payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON body")

    incident = eido_payload.get("incident")
    if not incident:
        raise HTTPException(status_code=422, detail="Missing 'incident' field in EIDO payload")

    loc = incident.get("location", {})
    device = incident.get("device_info", {})
    cad_id = f"CAD-{uuid.uuid4().hex[:6].upper()}"

    # ── Log as 9-1-1 operator display ──
    log.info("=" * 56)
    log.info("*** INCOMING DIGITAL DISPATCH ***")
    log.info("-" * 56)
    log.info(f"  CAD Incident ID : {cad_id}")
    log.info(f"  ACOD Event ID   : {incident.get('incident_id', 'N/A')}")
    log.info(f"  Emergency Type  : {incident.get('type', 'N/A').upper()}")
    log.info(f"  Urgency         : {incident.get('urgency', 'N/A')}")
    log.info("-" * 56)
    log.info(f"  [LOC] Site       : {loc.get('site', 'N/A')}")
    log.info(f"  [LOC] Structure  : {loc.get('structure', 'N/A')}")
    log.info(f"  [LOC] Wing       : {loc.get('wing', 'N/A')}")
    log.info(f"  [LOC] Floor      : {loc.get('floor', 'N/A')}")
    log.info(f"  [LOC] Room       : {loc.get('room', 'N/A')}")
    log.info("-" * 56)
    log.info(f"  [DEV] Device ID  : {device.get('device_id', 'N/A')}")
    log.info(f"  [DEV] Device Type: {device.get('device_type', 'N/A')}")
    log.info(f"  [DEV] Status     : {device.get('status', 'N/A')}")
    log.info("=" * 56)
    log.info(f"  [OK] Units dispatched to room coordinates.")
    log.info(f"  [TIME] Received  : {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}")

    return {
        "status": "success",
        "cad_incident_id": cad_id,
        "message": "EIDO payload received. Units dispatched.",
    }
