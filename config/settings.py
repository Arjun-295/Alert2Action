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
#  Server Ports & Hosts (Local Defaults)
# ──────────────────────────────────────────────
INGESTION_SERVER_HOST = os.getenv("INGESTION_SERVER_HOST", "127.0.0.1")
INGESTION_SERVER_PORT = int(os.getenv("INGESTION_SERVER_PORT", 8000))

MOCK_911_SERVER_HOST = os.getenv("MOCK_911_SERVER_HOST", "127.0.0.1")
MOCK_911_SERVER_PORT = int(os.getenv("MOCK_911_SERVER_PORT", 8001))

DASHBOARD_SERVER_HOST = os.getenv("DASHBOARD_SERVER_HOST", "127.0.0.1")
DASHBOARD_SERVER_PORT = int(os.getenv("DASHBOARD_SERVER_PORT", 8002))

# ──────────────────────────────────────────────
#  API Endpoints
# ──────────────────────────────────────────────
# In production, these should point to the consolidated public URL if applicable
RAPIDSOS_API_URL = os.getenv(
    "RAPIDSOS_API_URL",
    f"http://{MOCK_911_SERVER_HOST}:{MOCK_911_SERVER_PORT}/api/v1/emergency/dispatch"
)

INGESTION_API_URL = os.getenv(
    "INGESTION_API_URL",
    f"http://{INGESTION_SERVER_HOST}:{INGESTION_SERVER_PORT}/api/v1/alerts/ingest"
)

# ──────────────────────────────────────────────
#  Authentication & Security
# ──────────────────────────────────────────────
DISPATCH_AUTH_TOKEN = os.getenv("DISPATCH_AUTH_TOKEN", "Bearer ACOD_SECURE_DISPATCH_TOKEN_v1")
INGESTION_API_KEY = os.getenv("INGESTION_API_KEY", "acod_secret_key_v1")


# ──────────────────────────────────────────────
#  Dispatch Retry Policy
# ──────────────────────────────────────────────
DISPATCH_MAX_RETRIES = int(os.getenv("DISPATCH_MAX_RETRIES", 3))
DISPATCH_RETRY_BASE_DELAY = float(os.getenv("DISPATCH_RETRY_BASE_DELAY", 1.0))
DISPATCH_REQUEST_TIMEOUT = float(os.getenv("DISPATCH_REQUEST_TIMEOUT", 5.0))

# ──────────────────────────────────────────────
#  Event Queue / Kafka
# ──────────────────────────────────────────────
EVENT_QUEUE_MAX_SIZE = int(os.getenv("EVENT_QUEUE_MAX_SIZE", 1000))
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "127.0.0.1:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "acod_alerts")

# Upstash / Cloud Kafka Credentials
KAFKA_USERNAME = os.getenv("KAFKA_USERNAME", "")
KAFKA_PASSWORD = os.getenv("KAFKA_PASSWORD", "")


# ──────────────────────────────────────────────
#  Dashboard
# ──────────────────────────────────────────────
DASHBOARD_MAX_EVENTS = int(os.getenv("DASHBOARD_MAX_EVENTS", 50))

# ──────────────────────────────────────────────
#  Logging
# ──────────────────────────────────────────────
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
