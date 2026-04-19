Project Requirement Document (PRD)

Project Name: Automated Crisis Orchestration and Dispatch (ACOD) Prototype
Version: 1.0
Context: Campus/Enterprise Emergency Management (University/Hospitality)

1. Executive Summary

The Automated Crisis Orchestration and Dispatch (ACOD) prototype aims to eliminate the "analog disconnect" between institutional security detection and municipal emergency dispatch. Currently, when an anomaly is detected (via panic buttons, AI cameras, or IoT sensors), human operators must manually verify and verbally call 9-1-1, resulting in fatal delays and loss of critical spatial data.

This prototype will build an event-driven data orchestration pipeline that automatically ingests hardware alerts, unifies them with institutional spatial/user data, formats the intelligence into a standardized NENA i3 payload, and transmits it directly to 9-1-1 CAD (Computer-Aided Dispatch) systems via the RapidSOS API.

2. Project Objectives

Zero-Latency Data Unification: Instantly correlate anonymous hardware triggers (e.g., "Device 9942 Activated") with rich spatial and contextual data (e.g., "Science Building, Floor 3, Room 304").

Automated Emergency Dispatch: Bypass traditional 10-digit 9-1-1 voice calls by delivering a digital data payload directly to the Public Safety Answering Point (PSAP).

Standardized Interoperability: Ensure all data outputs strictly adhere to the National Emergency Number Association (NENA) Emergency Incident Data Object (EIDO) format.

3. Scope

In-Scope for Prototype

An event ingestion stream utilizing Apache Kafka / MQTT to receive simulated IoT triggers.

A backend Unification Engine (Python/Node.js) to query a simulated database (Property Management System or Student Information System).

A JSON payload formatter adhering to NENA i3 EIDO standards.

An API integration script targeting a mock RapidSOS emergency clearinghouse endpoint.

Out-of-Scope

Manufacturing physical IoT hardware or AI cameras.

Building municipal 9-1-1 CAD software from scratch.

Deploying physical Private 5G or LoRaWAN mesh networks (the prototype assumes the network layer is functioning).

4. Target Audience & Stakeholders

Primary Users (Internal): Property General Managers, Resort/Campus Incident Commanders, Hotel Security Directors, and Campus Security Dispatchers.

Primary Users (External): Municipal 9-1-1 Telecommunicators, First Responders (Police, Fire, EMS).

Beneficiaries: Hotel guests, students, faculty, hospitality staff, and visitors requiring emergency assistance.

5. Functional Requirements

FR1: Event Ingestion (The Trigger)

The system must expose an MQTT broker or HTTP endpoint to receive incoming POST requests representing hardware alerts.

The payload must include at minimum: device_id, event_type (e.g., panic_button, fire_alarm), and timestamp.

FR2: Contextual Data Unification

Upon receiving an event, the system must query a local relational database using the device_id.

The system must retrieve linked structural data: Site Name, Building/Structure, Wing, Floor (as an integer), and Room ID.

Optional: Retrieve user demographic data if legally permissible and relevant (e.g., mobility requirements).

FR3: NENA i3 EIDO Structuring

The system must transform the unified data into a structured JSON payload conforming to the NENA i3 EIDO schema.

Data fields must be strictly typed (e.g., no string representations of floors like "Third", only 3).

FR4: API Dispatch (RapidSOS Integration)

The system must authenticate securely with the emergency API gateway using OAuth 2.0 or secure API keys.

The system must POST the EIDO JSON payload to the external emergency dispatch endpoint.

The system must handle API responses, logging successful transmissions or executing retry logic for failures.

6. Non-Functional Requirements

Latency: The end-to-end process—from receiving the hardware trigger to successfully POSTing the payload to the 9-1-1 API—must execute in under 1.5 seconds.

Reliability: The Unification Engine must be built using an event-driven architecture (e.g., Kafka) to ensure no messages are dropped during a mass casualty event (message queuing).

Security: All API transmissions must utilize TLS 1.3 encryption. No Personally Identifiable Information (PII) should be stored in the stream longer than the TTL (Time to Live) required for dispatch, ensuring GDPR/CCPA compliance.

Resiliency (Design Principle): The core logic must be capable of running on a localized edge server (Fog node) to process internal routing even if the external cloud connection to 9-1-1 drops.

7. High-Level System Architecture

Edge: Wearable Panic Button -> broadcasts Bluetooth signal to local BLE beacon.

Transport: Beacon sends device_id via MQTT over Private LTE/Wi-Fi to the local server.

Fog (Local Server): * Apache Kafka ingests the MQTT message.

Unification Engine consumes the message, queries the local SQL database.

Transformation: Engine compiles the NENA i3 JSON.

Cloud/API: System transmits the JSON via HTTPS to RapidSOS API.

Endpoint: RapidSOS injects the data directly into the municipal 9-1-1 CAD mapping screen.

8. Success Metrics & KPIs for Prototype

Data Accuracy: 100% of dispatched EIDO payloads validate against the NENA i3 JSON schema without errors.

Speed to Dispatch: Average processing time from event ingestion to API transmission is < 2 seconds.

API Success Rate: 99.9% successful HTTP 200 responses from the mock emergency API endpoint.