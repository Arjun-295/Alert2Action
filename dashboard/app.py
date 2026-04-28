"""
ACOD — Dashboard Server
=========================
FastAPI application that serves the monitoring dashboard UI
and provides a WebSocket endpoint for real-time event streaming.
"""

import asyncio
import json

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from config.settings import DASHBOARD_STATIC_DIR
from dashboard.event_log import EventLog
from utils.logger import get_logger

log = get_logger(__name__)


# ──────────────────────────────────────────────
#  Shared Event Log (injected from main.py)
# ──────────────────────────────────────────────
dashboard_event_log: EventLog = EventLog()


# ──────────────────────────────────────────────
#  FastAPI Application
# ──────────────────────────────────────────────
app = FastAPI(
    title="ACOD Monitoring Dashboard",
    description="Real-time crisis event monitoring.",
    version="1.0.0",
)


from database.connection import SessionLocal
from database.models import Room, Device, Incident, Personnel

# ── REST endpoints ──
@app.get("/api/events")
async def get_events():
    """Return recent events for initial page load."""
    return {
        "events": dashboard_event_log.get_recent(50),
        "stats":  dashboard_event_log.get_stats(),
    }


@app.get("/api/stats")
async def get_stats():
    """Return aggregate pipeline statistics."""
    return dashboard_event_log.get_stats()


@app.get("/api/registry")
async def get_registry():
    """Return the full device and location mapping."""
    db = SessionLocal()
    try:
        rooms = db.query(Room).all()
        data = []
        for r in rooms:
            devices = db.query(Device).filter(Device.room_id == r.id).all()
            staff = db.query(Personnel).filter(Personnel.room_id == r.id).first()
            data.append({
                "id": r.id,
                "name": r.name,
                "svg_id": r.svg_id,
                "floor": r.floor,
                "wing": r.wing,
                "personnel": f"{staff.first_name} {staff.last_name}" if staff else "Unassigned",
                "devices": [{"id": d.device_id, "type": d.device_type} for d in devices]
            })
        return data
    finally:
        db.close()


@app.get("/api/history")
async def get_history():
    """Return historical incident logs."""
    db = SessionLocal()
    try:
        # Use .timestamp instead of .created_at, and join relationships for location/personnel
        incidents = db.query(Incident).order_by(Incident.timestamp.desc()).limit(100).all()
        return [
            {
                "id": i.id,
                "event_id": i.event_id,
                "type": i.event_type,
                "status": i.status,
                "location": i.room.name if i.room else "N/A",
                "personnel": f"{i.personnel.first_name} {i.personnel.last_name}" if i.personnel else "Unassigned",
                "timestamp": i.timestamp.isoformat()
            }
            for i in incidents
        ]
    finally:
        db.close()


# ── WebSocket for real-time push ──
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Stream events to connected dashboard clients in real time."""
    await websocket.accept()
    queue = dashboard_event_log.subscribe()

    try:
        # Send current stats on connect
        await websocket.send_text(json.dumps({
            "type": "init",
            "stats": dashboard_event_log.get_stats(),
            "recent_events": dashboard_event_log.get_recent(20),
        }))

        # Stream new events
        while True:
            message = await queue.get()
            await websocket.send_text(message)

    except WebSocketDisconnect:
        log.info("Dashboard client disconnected")
    except Exception as exc:
        log.warning(f"WebSocket error: {exc}")
    finally:
        dashboard_event_log.unsubscribe(queue)


# ── Serve static files ──
app.mount("/static", StaticFiles(directory=DASHBOARD_STATIC_DIR), name="static")


@app.get("/")
async def serve_dashboard():
    return FileResponse(f"{DASHBOARD_STATIC_DIR}/index.html")

@app.get("/command")
async def serve_command():
    return FileResponse(f"{DASHBOARD_STATIC_DIR}/command.html")

@app.get("/registry")
async def serve_registry():
    return FileResponse(f"{DASHBOARD_STATIC_DIR}/registry.html")

@app.get("/history")
async def serve_history():
    return FileResponse(f"{DASHBOARD_STATIC_DIR}/history.html")
