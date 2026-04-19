# ACOD — Automated Crisis Orchestration & Dispatch

> An event-driven data pipeline that automatically ingests IoT hardware alerts, unifies them with institutional spatial data, formats the intelligence into a NENA i3 EIDO payload, and dispatches it to 9-1-1 CAD systems.

---

## 🏗️ Architecture

```
IoT Device (Simulator)
    │
    ▼  HTTP POST
┌────────────────────┐
│  Ingestion Server  │  :8000  ─── Receives alerts, assigns event ID
└────────┬───────────┘
         │  async queue
         ▼
┌────────────────────┐
│   Event Consumer   │  ─── Orchestrates the full pipeline
│                    │
│  ┌──────────────┐  │
│  │ Unification  │  │  ─── Queries SQLite DB for spatial context
│  │   Engine     │  │
│  └──────┬───────┘  │
│         ▼          │
│  ┌──────────────┐  │
│  │ EIDO Builder │  │  ─── Formats NENA i3 compliant JSON
│  │ + Validator  │  │
│  └──────┬───────┘  │
│         ▼          │
│  ┌──────────────┐  │
│  │  Dispatcher  │  │  ─── POSTs to 9-1-1 with retry logic
│  └──────────────┘  │
└────────────────────┘
         │
         ▼  HTTPS POST
┌────────────────────┐
│  Mock 9-1-1 CAD    │  :8001  ─── Simulates municipal PSAP
└────────────────────┘

┌────────────────────┐
│  Dashboard UI      │  :8002  ─── Real-time monitoring via WebSocket
└────────────────────┘
```

---

## 📁 Project Structure

```
RAPID_EV/
├── config/           # Centralised settings (ports, URLs, retry config)
├── database/         # SQLAlchemy models, connection, seed data
├── ingestion/        # FastAPI alert ingestion endpoint (FR1)
├── unification/      # Spatial data unification engine (FR2)
├── eido/             # NENA i3 EIDO formatter + JSON schema validator (FR3)
├── dispatch/         # RapidSOS API dispatch with retry logic (FR4)
├── queue/            # Async event queue (lightweight Kafka stand-in)
├── dashboard/        # Real-time monitoring UI + WebSocket server
├── mock_911/         # Simulated 9-1-1 CAD endpoint
├── simulator/        # IoT device simulator (multi-device, auto mode)
├── utils/            # Structured logging
├── main.py           # Single entry point — launches everything
└── requirements.txt  # Python dependencies
```

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd RAPID_EV
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

### 2. Launch All Services

```bash
python main.py
```

This starts:
- **Ingestion Server** on `http://127.0.0.1:8000`
- **Mock 9-1-1 CAD** on `http://127.0.0.1:8001`
- **Dashboard** on `http://127.0.0.1:8002`

### 3. Open the Dashboard

Open your browser to **http://127.0.0.1:8002** to see the real-time monitoring UI.

### 4. Trigger Alerts (in a new terminal)

```bash
venv\Scripts\activate
python -m simulator.iot_device
```

**Commands in the simulator:**
| Command | Action |
|---------|--------|
| `Enter` | Trigger a random device |
| `1`–`9` | Trigger a specific device |
| `auto 5` | Auto-fire 5 random alerts |
| `unknown` | Trigger an unregistered device |
| `exit` | Quit |

---

## 🔑 Key Features

- **Zero-Latency Pipeline**: Event ingestion → unification → EIDO → dispatch in < 2 seconds
- **NENA i3 EIDO Compliance**: JSON Schema validation on every outgoing payload
- **Exponential Backoff Retry**: 3 attempts (1s → 2s → 4s) for dispatch failures
- **Real-Time Dashboard**: WebSocket-powered live event feed with statistics
- **SQLite Database**: Proper relational schema with ORM (replaces hardcoded dicts)
- **Structured Logging**: Colour-coded, timestamped, emoji-tagged console output

---

## 📊 Success KPIs

| Metric | Target | Implementation |
|--------|--------|----------------|
| Data Accuracy | 100% valid EIDO payloads | JSON Schema validation in `eido/validator.py` |
| Speed to Dispatch | < 2 seconds | Async pipeline, latency tracked in dashboard |
| API Success Rate | 99.9% | Exponential backoff retry in `dispatch/dispatcher.py` |

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Language | Python 3.10+ |
| Web Framework | FastAPI |
| Database | SQLite + SQLAlchemy |
| Validation | Pydantic + jsonschema |
| Event Queue | asyncio.Queue |
| HTTP Client | httpx (async) |
| Real-time | WebSockets |
| Dashboard | Vanilla HTML / CSS / JS |
