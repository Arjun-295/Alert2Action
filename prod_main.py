"""
ACOD — Consolidated Production Entry Point
==========================================
Unified FastAPI server that runs the Ingestion, Mock CAD, 
and Dashboard services in a single process.
"""

import asyncio
import os
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI
from aiokafka import AIOKafkaProducer

# Configuration and Utils
from config.settings import (
    KAFKA_BOOTSTRAP_SERVERS, KAFKA_USERNAME, KAFKA_PASSWORD,
    DASHBOARD_SERVER_HOST, DASHBOARD_SERVER_PORT
)
from database.connection import init_db
from database.seed import seed
from utils.logger import get_logger

# Component logic
from event_bus.event_queue import consume_events, set_dashboard_log
from dashboard.app import app as dashboard_app, dashboard_event_log
from ingestion.server import router as ingestion_router, set_producer
from mock_911.server import router as mock_router

log = get_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Handles startup and shutdown of shared resources (DB, Kafka, Consumer).
    """
    # 1. Initialize Database and Seed data
    log.info("[PROD] Initializing database and seeding...")
    init_db()
    seed()

    # 2. Setup Kafka Producer (with SASL if needed)
    kafka_kwargs = {
        "bootstrap_servers": KAFKA_BOOTSTRAP_SERVERS,
    }
    if KAFKA_USERNAME and KAFKA_PASSWORD:
        log.info("[KAFKA] Using SASL authentication for cloud broker")
        kafka_kwargs.update({
            "security_protocol": "SASL_SSL",
            "sasl_mechanism": "SCRAM-SHA-256",
            "sasl_plain_username": KAFKA_USERNAME,
            "sasl_plain_password": KAFKA_PASSWORD,
        })
    
    producer = AIOKafkaProducer(**kafka_kwargs)
    await producer.start()
    set_producer(producer)
    log.info(f"[KAFKA] Producer connected to {KAFKA_BOOTSTRAP_SERVERS}")

    # 3. Start Background Consumer
    set_dashboard_log(dashboard_event_log)
    consumer_task = asyncio.create_task(consume_events())
    log.info("[KAFKA] Event consumer task started in background")

    yield

    # Shutdown
    log.info("[PROD] Shutting down...")
    await producer.stop()
    consumer_task.cancel()
    try:
        await consumer_task
    except asyncio.CancelledError:
        pass
    log.info("[PROD] Cleanup complete.")


# ──────────────────────────────────────────────
#  Main FastAPI Application
# ──────────────────────────────────────────────
app = FastAPI(
    title="ACOD Unified Production Server",
    description="Consolidated Crisis Orchestration Pipeline",
    version="1.0.0",
    lifespan=lifespan
)

# 1. Mount API Routers (with versioned prefixes)
app.include_router(ingestion_router, prefix="/api/v1/alerts")
app.include_router(mock_router, prefix="/api/v1/emergency")

# 2. Mount the Dashboard App at root
# Note: This handles static files, WebSockets, and UI routes.
app.mount("/", dashboard_app)


if __name__ == "__main__":
    import uvicorn
    # Use PORT env var if available (Render/Railway standard)
    port = int(os.getenv("PORT", 8000))
    log.info(f"[START] Launching unified server on port {port}...")
    uvicorn.run(app, host="0.0.0.0", port=port)
