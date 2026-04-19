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
    """Serve the main dashboard HTML page."""
    return FileResponse(f"{DASHBOARD_STATIC_DIR}/index.html")
