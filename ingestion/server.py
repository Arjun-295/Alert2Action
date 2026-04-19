"""
ACOD — Ingestion Server  (FR1)
================================
FastAPI application that exposes the alert ingestion endpoint.
Receives IoT hardware alerts, assigns an event ID, and pushes
them into the async event queue for downstream processing.
"""

import uuid
import time
from datetime import datetime, timezone

from fastapi import FastAPI

from ingestion.schemas import AlertPayload, AlertResponse
from event_bus.event_queue import event_queue
from utils.logger import get_logger

log = get_logger(__name__)

# ──────────────────────────────────────────────
#  FastAPI Application
# ──────────────────────────────────────────────
app = FastAPI(
    title="ACOD Ingestion Server",
    description="Receives IoT hardware alerts and queues them for processing.",
    version="1.0.0",
)


@app.post(
    "/api/v1/alerts/ingest",
    response_model=AlertResponse,
    summary="Ingest a hardware alert",
)
async def ingest_alert(alert: AlertPayload) -> AlertResponse:
    """
    **FR1 — Event Ingestion**

    Accepts a hardware alert payload, assigns a unique event ID,
    and enqueues it for the Unification → EIDO → Dispatch pipeline.
    """
    start = time.perf_counter()
    event_id = f"EVT-{uuid.uuid4().hex[:8].upper()}"

    log.info(
        f"[ALERT] RECEIVED  |  event={event_id}  "
        f"device={alert.device_id}  type={alert.event_type}"
    )

    # Build the internal event envelope
    event = {
        "event_id":   event_id,
        "device_id":  alert.device_id,
        "event_type": alert.event_type,
        "timestamp":  alert.timestamp,
        "received_at": datetime.now(timezone.utc).isoformat(),
    }

    # Push into the async event queue (non-blocking)
    await event_queue.put(event)
    log.info(f"[QUEUE] Event queued  |  event={event_id}  queue_size={event_queue.qsize()}")

    elapsed_ms = (time.perf_counter() - start) * 1000

    return AlertResponse(
        status="accepted",
        message="Alert received and queued for processing.",
        device_id=alert.device_id,
        event_id=event_id,
        processed_at=datetime.now(timezone.utc).isoformat(),
        latency_ms=round(elapsed_ms, 2),
    )
