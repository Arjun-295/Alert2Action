"""
ACOD — Ingestion Server  (FR1)
================================
FastAPI application that exposes the alert ingestion endpoint.
Receives IoT hardware alerts, assigns an event ID, and pushes
them into Apache Kafka for downstream processing.
"""

import uuid
import time
import orjson
from datetime import datetime, timezone
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends
from aiokafka import AIOKafkaProducer

from ingestion.schemas import AlertPayload, AlertResponse
from ingestion.dependencies import validate_api_key
from config.settings import KAFKA_BOOTSTRAP_SERVERS, KAFKA_TOPIC
from utils.logger import get_logger


log = get_logger(__name__)

# Global producer
producer = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global producer
    producer = AIOKafkaProducer(bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS)
    await producer.start()
    log.info(f"[KAFKA] Producer connected to {KAFKA_BOOTSTRAP_SERVERS}")
    yield
    await producer.stop()
    log.info("[KAFKA] Producer disconnected")

# ──────────────────────────────────────────────
#  FastAPI Application
# ──────────────────────────────────────────────
app = FastAPI(
    title="ACOD Ingestion Server",
    description="Receives IoT hardware alerts and queues them for processing via Kafka.",
    version="1.0.0",
    lifespan=lifespan
)


@app.post(
    "/api/v1/alerts/ingest",
    response_model=AlertResponse,
    summary="Ingest a hardware alert",
)
async def ingest_alert(
    alert: AlertPayload, 
    api_key: str = Depends(validate_api_key)
) -> AlertResponse:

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

    # Push into Kafka topic
    payload_bytes = orjson.dumps(event)
    await producer.send_and_wait(KAFKA_TOPIC, payload_bytes)
    log.info(f"[KAFKA] Event published  |  event={event_id}  topic={KAFKA_TOPIC}")

    elapsed_ms = (time.perf_counter() - start) * 1000

    return AlertResponse(
        status="accepted",
        message="Alert received and queued in Kafka.",
        device_id=alert.device_id,
        event_id=event_id,
        processed_at=datetime.now(timezone.utc).isoformat(),
        latency_ms=round(elapsed_ms, 2),
    )
