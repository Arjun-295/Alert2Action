"""
ACOD -- Main Entry Point
=========================
Launches all services concurrently:
  - Ingestion Server  (port 8000)
  - Mock 9-1-1 CAD    (port 8001)
  - Dashboard          (port 8002)
  - Event Queue Consumer (background)

Usage:  python main.py
"""

import sys
import os
import asyncio
import uvicorn

# Force UTF-8 output on Windows consoles
if sys.platform == "win32":
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from config.settings import (
    INGESTION_SERVER_HOST, INGESTION_SERVER_PORT,
    MOCK_911_SERVER_HOST,  MOCK_911_SERVER_PORT,
    DASHBOARD_SERVER_HOST, DASHBOARD_SERVER_PORT,
)
from database.connection import init_db
from database.seed import seed
from event_bus.event_queue import consume_events, set_dashboard_log
from dashboard.app import dashboard_event_log
from utils.logger import get_logger

log = get_logger(__name__)


async def start_server(app_path: str, host: str, port: int, label: str) -> None:
    """Start a uvicorn server as an async task."""
    config = uvicorn.Config(
        app_path,
        host=host,
        port=port,
        log_level="warning",
        access_log=False,
    )
    server = uvicorn.Server(config)
    log.info(f"[>>] {label} starting on http://{host}:{port}")
    await server.serve()


async def main() -> None:
    """Orchestrate all ACOD services."""
    print()
    print("=" * 60)
    print("   +-------------------------------------------+")
    print("   |   ACOD - Crisis Orchestration Prototype   |")
    print("   +-------------------------------------------+")
    print("=" * 60)
    print()

    # ── 1. Initialise database ──
    log.info("Initialising database …")
    init_db()
    seed()

    # ── 2. Wire up dashboard event log to the queue consumer ──
    set_dashboard_log(dashboard_event_log)

    # ── 3. Launch all services concurrently ──
    log.info("Launching all services …\n")

    await asyncio.gather(
        start_server(
            "mock_911.server:app",
            MOCK_911_SERVER_HOST, MOCK_911_SERVER_PORT,
            "Mock 9-1-1 CAD",
        ),
        start_server(
            "ingestion.server:app",
            INGESTION_SERVER_HOST, INGESTION_SERVER_PORT,
            "Ingestion Server",
        ),
        start_server(
            "dashboard.app:app",
            DASHBOARD_SERVER_HOST, DASHBOARD_SERVER_PORT,
            "Monitoring Dashboard",
        ),
        consume_events(),  # background queue consumer
    )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log.info("\n[STOP] ACOD shutdown complete.")
