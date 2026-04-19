from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn
import requests
import json

app = FastAPI(title="ACOD Ingestion, Unification & Dispatch Node")

# The URL for our mock 9-1-1 API (running on port 9000)
RAPIDSOS_API_URL = "http://127.0.0.1:9000/api/v1/emergency/dispatch"

MOCK_PMS_DB = {
    "PB-882": {"site": "Oceanview Resort", "structure": "North Tower", "wing": "West Wing", "floor": 4, "room": "N-412"}
}

class AlertPayload(BaseModel):
    device_id: str
    event_type: str
    timestamp: str

def generate_eido_payload(alert, location):
    return {
        "incident": {
            "type": alert.event_type,
            "urgency": "Immediate",
            "location": {
                "site": location["site"], "structure": location["structure"],
                "wing": location["wing"], "floor": int(location["floor"]), "room": location["room"]
            },
            "device_info": {"id": alert.device_id, "timestamp": alert.timestamp, "status": "Active Tracking"}
        }
    }

# --- PHASE 4: API DISPATCH ENGINE ---
def dispatch_to_911(eido_payload):
    print("\n[SYSTEM] Transmitting EIDO payload to 9-1-1 CAD API...")
    headers = {"Content-Type": "application/json", "Authorization": "Bearer MOCK_SECURE_TOKEN"}
    
    try:
        response = requests.post(RAPIDSOS_API_URL, json=eido_payload, headers=headers)
        if response.status_code == 200:
            print(f"[SUCCESS] ✅ 9-1-1 Acknowledged. CAD Incident ID: {response.json().get('cad_incident_id')}")
            return True
        else:
            print(f"[ERROR] ❌ Dispatch failed with status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("[CRITICAL ERROR] ❌ Could not reach the 9-1-1 API endpoint!")
        return False

@app.post("/api/v1/alerts/ingest")
async def ingest_alert(alert: AlertPayload):
    print(f"\n[URGENT] 🚨 Incoming Alert Detected! 🚨")
    
    location_data = MOCK_PMS_DB.get(alert.device_id)
    if not location_data:
        return {"status": "error", "message": "Device not found."}

    # Generate EIDO Payload
    eido_payload = generate_eido_payload(alert, location_data)
    
    # Send it to 9-1-1
    dispatch_successful = dispatch_to_911(eido_payload)
    
    return {
        "status": "success" if dispatch_successful else "failed_dispatch", 
        "message": "Alert processed.", 
    }

if __name__ == "__main__":
    print("Starting ACOD Server on port 8000...")
    uvicorn.run(app, host="localhost", port=8000, log_level="error")