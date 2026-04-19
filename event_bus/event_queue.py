"""
ACOD — Event Queue & Consumer  (Reliability Layer)
=====================================================
Async event queue that acts as a lightweight Kafka stand-in.
The consumer orchestrates the full pipeline:

    Ingestion  →  Queue  →  Unification  →  EIDO Build  →  Validate  →  Dispatch
"""

import asyncio
import time
from datetime import datetime, timezone

from config.settings import EVENT_QUEUE_MAX_SIZE
from database.connection import SessionLocal
from unification.engine import unify
from eido.formatter import build_eido
from eido.validator import validate_eido
from dispatch.dispatcher import dispatch
from utils.logger import get_logger

log = get_logger(__name__)


# ──────────────────────────────────────────────
#  Global Event Queue
# ──────────────────────────────────────────────
event_queue: asyncio.Queue = asyncio.Queue(maxsize=EVENT_QUEUE_MAX_SIZE)

# Reference to the dashboard event log (set at runtime by main.py)
_dashboard_log = None


def set_dashboard_log(dashboard_log) -> None:
    """Inject the dashboard event log so the consumer can push updates."""
    global _dashboard_log
    _dashboard_log = dashboard_log


# ──────────────────────────────────────────────
#  Pipeline Consumer
# ──────────────────────────────────────────────
async def consume_events() -> None:
    """
    Long-running coroutine that pulls events off the queue and
    processes them through the full pipeline.

    Runs forever — intended to be launched as a background task.
    """
    log.info("[QUEUE] Event consumer started  |  waiting for events ...")

    while True:
        event = await event_queue.get()
        pipeline_start = time.perf_counter()

        event_id  = event["event_id"]
        device_id = event["device_id"]

        log.info(f"[PROC] Processing event  |  event={event_id}  device={device_id}")

        # ── Step 1: Unification (FR2) ──
        db = SessionLocal()
        try:
            context = unify(device_id, db)
        finally:
            db.close()

        if context is None:
            _log_dashboard_event(event, "error", "Device not found in registry")
            event_queue.task_done()
            continue

        # ── Step 2: EIDO Build (FR3) ──
        eido_payload = build_eido(event, context)

        # ── Step 3: EIDO Validation (FR3 — Data Accuracy) ──
        try:
            validate_eido(eido_payload)
        except Exception:
            _log_dashboard_event(event, "validation_error", "EIDO schema validation failed")
            event_queue.task_done()
            continue

        # ── Step 4: Dispatch (FR4) ──
        result = await dispatch(eido_payload)

        pipeline_ms = (time.perf_counter() - pipeline_start) * 1000

        if result["success"]:
            log.info(
                f"[DONE] Pipeline complete  |  event={event_id}  "
                f"CAD={result['cad_incident_id']}  "
                f"latency={pipeline_ms:.0f}ms"
            )
            _log_dashboard_event(
                event, "dispatched",
                f"CAD {result['cad_incident_id']}",
                latency_ms=pipeline_ms,
                context=context,
            )
        else:
            log.error(
                f"Pipeline FAILED  |  event={event_id}  "
                f"error={result.get('error')}  latency={pipeline_ms:.0f}ms"
            )
            _log_dashboard_event(
                event, "dispatch_failed",
                result.get("error", "Unknown"),
                latency_ms=pipeline_ms,
                context=context,
            )

        event_queue.task_done()


# ──────────────────────────────────────────────
#  Helper: push event to dashboard log
# ──────────────────────────────────────────────
def _log_dashboard_event(
    event: dict,
    status: str,
    detail: str,
    latency_ms: float = 0,
    context: dict | None = None,
) -> None:
    """Push event details to the dashboard event log if available."""
    if _dashboard_log is None:
        return

    _dashboard_log.add({
        "event_id":   event["event_id"],
        "device_id":  event["device_id"],
        "event_type": event["event_type"],
        "timestamp":  event["timestamp"],
        "status":     status,
        "detail":     detail,
        "latency_ms": round(latency_ms, 1),
        "location":   context.get("site", "") + " / " + context.get("room", "") if context else "N/A",
        "logged_at":  datetime.now(timezone.utc).isoformat(),
    })
