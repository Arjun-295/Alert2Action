"""
ACOD — Centralized Configuration
=================================
All system-wide constants, ports, paths, and tunable parameters
are defined here. Import from `config.settings` everywhere.
"""

import os

# ──────────────────────────────────────────────
#  Directory Paths
# ──────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_PATH = os.path.join(BASE_DIR, "acod.db")
DASHBOARD_STATIC_DIR = os.path.join(BASE_DIR, "dashboard", "static")
FIREBASE_CREDENTIALS_PATH = os.path.join(BASE_DIR, "firebase-credentials.json")


# ──────────────────────────────────────────────
#  Server Ports
# ──────────────────────────────────────────────
INGESTION_SERVER_HOST = "127.0.0.1"
INGESTION_SERVER_PORT = 8000

MOCK_911_SERVER_HOST = "127.0.0.1"
MOCK_911_SERVER_PORT = 8001

DASHBOARD_SERVER_HOST = "127.0.0.1"
DASHBOARD_SERVER_PORT = 8002

# ──────────────────────────────────────────────
#  API Endpoints
# ──────────────────────────────────────────────
RAPIDSOS_API_URL = (
    f"http://{MOCK_911_SERVER_HOST}:{MOCK_911_SERVER_PORT}"
    f"/api/v1/emergency/dispatch"
)

INGESTION_API_URL = (
    f"http://{INGESTION_SERVER_HOST}:{INGESTION_SERVER_PORT}"
    f"/api/v1/alerts/ingest"
)

# ──────────────────────────────────────────────
#  Authentication & Security
# ──────────────────────────────────────────────
DISPATCH_AUTH_TOKEN = "Bearer ACOD_SECURE_DISPATCH_TOKEN_v1"
INGESTION_API_KEY = "acod_secret_key_v1"


# ──────────────────────────────────────────────
#  Dispatch Retry Policy
# ──────────────────────────────────────────────
DISPATCH_MAX_RETRIES = 3
DISPATCH_RETRY_BASE_DELAY = 1.0          # seconds (exponential: 1s → 2s → 4s)
DISPATCH_REQUEST_TIMEOUT = 5.0           # seconds

# ──────────────────────────────────────────────
#  Event Queue / Kafka
# ──────────────────────────────────────────────
EVENT_QUEUE_MAX_SIZE = 1000              # max buffered events
KAFKA_BOOTSTRAP_SERVERS = "127.0.0.1:9092"
KAFKA_TOPIC = "acod_alerts"


# ──────────────────────────────────────────────
#  Dashboard
# ──────────────────────────────────────────────
DASHBOARD_MAX_EVENTS = 50                # events kept in memory for UI

# ──────────────────────────────────────────────
#  Logging
# ──────────────────────────────────────────────
LOG_LEVEL = "INFO"
