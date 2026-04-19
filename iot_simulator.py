import requests
from datetime import datetime

# The address of our local Ingestion Server
INGESTION_URL = "http://127.0.0.1:8000/api/v1/alerts/ingest"

def trigger_panic_button(device_id="PB-882"):
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 🔴 Employee activated panic button: {device_id}")
    
    # Construct the raw hardware payload
    payload = {
        "device_id": device_id,
        "event_type": "panic_button",
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }
    
    try:
        # Transmit the payload to the server
        response = requests.post(INGESTION_URL, json=payload)
        
        if response.status_code == 200:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] ✅ Transmission successful. Server acknowledged.")
        else:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] ❌ Transmission failed. Status: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ CRITICAL ERROR: Could not connect to the local ingestion server. Is it running?")

if __name__ == "__main__":
    print("--- IoT Edge Device Simulator ---")
    print("Press ENTER to simulate pressing the panic button. Type 'exit' to quit.")
    
    while True:
        user_input = input("\n> ")
        if user_input.lower() == 'exit':
            break
        trigger_panic_button()