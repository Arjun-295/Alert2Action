# Automated Crisis Orchestration and Dispatch (ACOD)
**Technical Project Report — Prototype V1**

---

## 1. Executive Summary

The **Automated Crisis Orchestration and Dispatch (ACOD)** project aims to solve the "analog disconnect" in large-scale properties (campuses, hospitals, hotels). When an emergency hardware sensor (such as a wearable panic button or smoke detector) is triggered, human operators traditionally need to verify the alarm and manually call 9-1-1. This process loses critical seconds and, more importantly, accurate spatial data.

The ACOD prototype replaces this manual intervention with an ultra-fast, event-driven data pipeline. It ingests simulated IoT hardware alerts, unifies the basic device triggers with relational spatial data from an onboard database, formats this enriched intelligence into a **NENA i3 EIDO (Emergency Incident Data Object)** JSON payload, and automatically dispatches it to a simulated municipal 9-1-1 CAD (Computer-Aided Dispatch) endpoint.

## 2. Project Objectives & Achievements

### Key Objectives
* **Zero-Latency Unification:** Instantly correlate anonymous hardware triggers with rich spatial and contextual data.
* **Automated Emergency Dispatch:** Bypass traditional voice calls by delivering a digital payload directly to the Public Safety Answering Point (PSAP).
* **Standardised Interoperability:** Ensure all data outputs strictly adhere to the NENA i3 EIDO formatting standard.

### Prototype Achievements
* **Speed:** The pipeline achieved end-to-end execution (ingestion to 9-1-1 CAD delivery) in under 2 milliseconds, vastly exceeding the <2.0-second requirement.
* **Accuracy:** 100% of the payloads were validated dynamically against a strict JSON schema before leaving the unification engine.
* **Resiliency:** Implemented exponential backoff retry logic (1s -> 2s -> 4s) to handle network dips to the mock CAD server.

## 3. High-Level Architecture

The architecture is built on a non-blocking asynchronous pipeline designed to run on a local edge server (Fog node).

```mermaid
flowchart TD
    A[IoT Simulator] -->|HTTP POST JSON| B(Ingestion Server :8000)
    B -->|Enqueues Payload| C{Async Event Bus}
    C -->|De-queues| D(Unification Engine)
    
    subgraph Core Processing
    D <-->|SQL Query| E[(SQLite Database)]
    D -->|Unified Context| F(EIDO Builder & Validator)
    F -->|Validated JSON| G(CAD Dispatcher)
    end
    
    G -->|HTTPS POST| H[Mock 9-1-1 CAD :8001]
    G ..->|Retry on Fail| G
    
    C -.->|WebSockets| I[Real-time Dashboard :8002]
```

## 4. Component Deep Dive

### 4.1. Ingestion Server (`localhost:8000`)
Built using FastAPI, this endpoint listens for incoming trigger events from Edge/IoT hardware. It leverages Pydantic for strict input sanitisation. Upon receiving an alert containing a `device_id` and `event_type`, the server assigns it a unique UUID and fires it immediately into the fast asynchronous event bus.

### 4.2. Unification Engine & Database Layer
The heart of the system. Instead of relying on hardcoded dictionaries, the prototype uses an onboard relational footprint. Powered by `SQLAlchemy` and SQLite, the unification engine takes the incoming `device_id` and queries the datastore to pull corresponding structural data (Site Name, Building, Wing, Floor, Room). This transforms an ambiguous "Device 4022 Activated" into "Panic Button triggered at Science Building, Wing C, Floor 3, Room 304".

### 4.3. EIDO Formatter & Validator
Before transmitting localized intelligence, the system structures the payload. The EIDO Builder transforms the Python dictionary into the hierarchical JSON structure demanded by the National Emergency Number Association (NENA) i3 specification. Crucially, the Python `jsonschema` library dynamically validates this structure to enforce 100% data integrity, rejecting malformed data before attempting dispatch.

### 4.4. RapidSOS/CAD Dispatcher
Acting as the outbound gateway, the Dispatch layer utilizes `httpx` for asynchronous HTTP requests. It securely sends the validated EIDO payload to the remote CAD endpoint. If the 9-1-1 clearinghouse is overloaded or drops the connection, a customized retry loop catches the failure and performs an exponential backoff sequence (1 second -> 2 seconds -> 4 seconds latency buffer) to guarantee delivery.

### 4.5. Mock 9-1-1 CAD (`localhost:8001`)
Since direct testing against live emergency services is impossible during prototyping, a mock 9-1-1 municipal server was engineered. It intercepts external POST requests and logs accepted Emergency Incident Data Objects with 200 OK statuses, successfully simulating the municipal clearinghouse layer.

### 4.6. Real-Time Dashboard (`localhost:8002`)
A parallel WebSocket monitoring tool built with vanilla JavaScript and CSS glassmorphism aesthetics. As events move through the internal Async Queue, status updates and processing latency times are broadcast to connected browser clients, highlighting critical active crises to the internal Campus Incident Commanders in real-time.

## 5. Technology Stack

| Domain | Technology | Purpose |
| :--- | :--- | :--- |
| **Language** | Python 3.10+ | Core Application Logic |
| **Web Framework** | FastAPI / Uvicorn | High-performance routing & endpoints |
| **Database** | SQLite + SQLAlchemy | Persistence layer and spatial mapping |
| **Data Validation** | Pydantic + jsonschema | Request sanitation & EIDO compliance |
| **Messaging Integration**| asyncio.Queue | Low-latency memory-backed messaging bus |
| **HTTP Client** | httpx (async) | Outbound dispatcher to 9-1-1 CAD |
| **Frontend UI** | HTML / vanilla CSS / JS | Dashboarding & real-time monitoring |
| **Real-Time Feed** | WebSockets | Pushing live UI updates from the backend |

## 6. Execution & Deployment
The system currently utilizes a monolithic launch script `main.py` which concurrently spins up the Ingestion server, Mock CAD, Dashboard UI, and the asynchronous event consumers. Cross-platform stability issues (such as `cp1252` encoding errors on Windows terminals) were strictly managed using custom stdout encoding overrides and a dedicated structured logging interface with terminal colorization.

## 7. Next Steps & Future Scope

Moving from a Prototype to an MVP for enterprise staging requires hardening the transport and datastore pipelines:
1. **Durable Message Broker:** Swap the lightweight `asyncio.Queue` with a robust **Apache Kafka** or HTTP/MQTT interface to handle massive concurrency without volatile memory loss during server crashes.
2. **Containerization:** Introduce `Dockerfile` and `docker-compose.yml` to bundle the edge nodes for repeatable deployment.
3. **Database Migration:** Replace the monolithic SQLite file with a scalable **PostgreSQL** instance for production spatial queries.
4. **Testing Infrastructure:** Begin mapping rigorous `pytest` unit suites covering every NENA schema variation to prevent regression.
5. **Real-world Endpoints:** Transition from the internal `Mock 9-1-1 CAD` block to utilizing secure RapidSOS API sandboxes and testing true OAuth 2.0 Client Credential flows over TLS 1.3.
