"""
ACOD — Event Consumer  (Reliability Layer)
=====================================================
Kafka Consumer that orchestrates the full pipeline:

    Ingestion →  Kafka  →  Unification  →  EIDO Build  →  Validate  →  Dispatch
"""

import asyncio
import time
import orjson
from datetime import datetime, timezone
from aiokafka import AIOKafkaConsumer

from config.settings import KAFKA_BOOTSTRAP_SERVERS, KAFKA_TOPIC
from database.connection import SessionLocal
from database.models import Device, Incident, Personnel, Room
from unification.engine import unify

from eido.formatter import build_eido
from eido.validator import validate_eido
from dispatch.dispatcher import dispatch
from utils.logger import get_logger

log = get_logger(__name__)

# Reference to the dashboard event log (set at runtime by main.py)
_dashboard_log = None

def set_dashboard_log(dashboard_log) -> None:
    """Inject the dashboard event log so the consumer can push updates."""
    global _dashboard_log
    _dashboard_log = dashboard_log


def _persist_incident(event_id: str, event_type: str, device_id_str: str, context: dict, status: str) -> None:
    """Save the incident record to the relational database."""
    session = SessionLocal()
    try:
        # Resolve IDs from context and database
        device = session.query(Device).filter(Device.device_id == device_id_str).first()
        if not device:
            return

        # Fetch personnel ID if available in context
        personnel_id = None
        if context.get("personnel") and context["personnel"].get("employee_id") != "N/A":
            person = session.query(Personnel).filter(Personnel.employee_id == context["personnel"]["employee_id"]).first()
            if person:
                personnel_id = person.id

        incident = Incident(
            event_id=event_id,
            event_type=event_type,
            status=status,
            device_id=device.id,
            room_id=device.room_id,
            personnel_id=personnel_id,
            timestamp=datetime.now(timezone.utc)
        )
        session.add(incident)
        session.commit()
    except Exception as e:
        log.error(f"[DB] Failed to persist incident {event_id}: {e}")
        session.rollback()
    finally:
        session.close()


async def consume_events() -> None:
    """
    Long-running coroutine that pulls events from Kafka and
    processes them through the full pipeline.
    """
    log.info("[QUEUE] Kafka Event consumer starting ...")

    await asyncio.sleep(2)

    from config.settings import KAFKA_BOOTSTRAP_SERVERS, KAFKA_TOPIC, KAFKA_USERNAME, KAFKA_PASSWORD

    kafka_kwargs = {
        "bootstrap_servers": KAFKA_BOOTSTRAP_SERVERS,
        "group_id": "acod-pipeline-group",
        "auto_offset_reset": "earliest"
    }

    if KAFKA_USERNAME and KAFKA_PASSWORD:
        kafka_kwargs.update({
            "security_protocol": "SASL_SSL",
            "sasl_mechanism": "SCRAM-SHA-256",
            "sasl_plain_username": KAFKA_USERNAME,
            "sasl_plain_password": KAFKA_PASSWORD,
        })

    consumer = AIOKafkaConsumer(KAFKA_TOPIC, **kafka_kwargs)

    await consumer.start()
    log.info(f"[KAFKA] Consumer connected to {KAFKA_BOOTSTRAP_SERVERS} | topic={KAFKA_TOPIC}")

    try:
        async for msg in consumer:
            pipeline_start = time.perf_counter()
            event = orjson.loads(msg.value)

            event_id  = event["event_id"]
            device_id = event["device_id"]

            log.info(f"[PROC] Processing event  |  event={event_id}  device={device_id}")

            # ── Initial Dashboard Update ──
            _log_dashboard_event(event, "processing", "Ingested into ACOD Pipeline")

            # ── Step 1: Unification (FR2) ──
            context = unify(device_id)

            if context is None:
                _log_dashboard_event(event, "error", "Device not found in registry")
                continue

            # ── Data Enriched Update ──
            _log_dashboard_event(event, "processing", "Location unified with personnel metadata", context=context)

            # ── Step 2: EIDO Build (FR3) ──
            eido_payload = build_eido(event, context)

            # ── Step 3: EIDO Validation (FR3) ──
            try:
                validate_eido(eido_payload)
            except Exception:
                _log_dashboard_event(event, "validation_error", "EIDO schema validation failed")
                continue

            # ── Step 4: Dispatch (FR4) ──
            result = await dispatch(eido_payload)

            pipeline_ms = (time.perf_counter() - pipeline_start) * 1000
            
            final_status = "dispatched" if result["success"] else "dispatch_failed"

            # ── Step 5: Persistence ──
            _persist_incident(event_id, event["event_type"], device_id, context, final_status)

            if result["success"]:
                log.info(f"[DONE] Pipeline complete | event={event_id} latency={pipeline_ms:.0f}ms")
                _log_dashboard_event(
                    event, "dispatched",
                    f"CAD {result['cad_incident_id']}",
                    latency_ms=pipeline_ms,
                    context=context,
                )
            else:
                log.error(f"Pipeline FAILED | event={event_id} error={result.get('error')}")
                _log_dashboard_event(
                    event, "dispatch_failed",
                    result.get("error", "Unknown"),
                    latency_ms=pipeline_ms,
                    context=context,
                )
    finally:
        await consumer.stop()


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
        "location":   context.get("room", "N/A") if context else "N/A",
        "svg_id":     context.get("svg_id") if context else None,
        "personnel":  (context.get("personnel") or {}).get("name", "Unknown") if context else "Unknown",
        "logged_at":  datetime.now(timezone.utc).isoformat(),
    })
