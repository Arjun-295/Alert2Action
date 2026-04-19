from fastapi import FastAPI, Request
import uvicorn

app = FastAPI(title="Mock Municipal 9-1-1 / RapidSOS CAD")

@app.post("/api/v1/emergency/dispatch")
async def receive_dispatch(request: Request):
    # Receive the EIDO JSON payload sent from the hotel
    eido_payload = await request.json()
    
    print("\n[🚨 9-1-1 CAD SYSTEM: INCOMING DIGITAL DISPATCH 🚨]")
    print("--- VERIFIED EIDO SPATIAL DATA RECEIVED ---")
    
    # Extracting the exact location for the responding police/EMS units
    loc = eido_payload['incident']['location']
    print(f"Location:       {loc['site']} - {loc['structure']}")
    print(f"Exact Floor:    {loc['floor']}")
    print(f"Exact Room:     {loc['room']}")
    print(f"Emergency Type: {eido_payload['incident']['type'].upper()}")
    print("-------------------------------------------")
    print("[TACTICAL STATUS] Units dispatched directly to the room coordinates.")
    
    # Send a confirmation back to the hotel server
    return {"status": "success", "cad_incident_id": "CAD-993821"}

if __name__ == "__main__":
    print("Starting Mock 9-1-1 Dispatch Screen on port 8001...")
    uvicorn.run(app, host="127.0.0.1", port=8001, log_level="error")