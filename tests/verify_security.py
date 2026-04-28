import httpx
import asyncio

async def test_security():
    url = "http://127.0.0.1:8000/api/v1/alerts/ingest"
    payload = {
        "device_id": "PB-882",
        "event_type": "panic_button",
        "timestamp": "2026-04-22T22:40:00Z"
    }
    
    print("Test 1: Missing API Key...")
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.post(url, json=payload)
            print(f"Response Status: {resp.status_code}")
            print(f"Response Body: {resp.json()}")
        except Exception as e:
            print(f"Error: {e}")

    print("\nTest 2: Correct API Key...")
    headers = {"X-API-Key": "acod_secret_key_v1"}
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.post(url, json=payload, headers=headers)
            print(f"Response Status: {resp.status_code}")
            print(f"Response Body: {resp.json()}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_security())
