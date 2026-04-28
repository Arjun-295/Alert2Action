"""
ACOD — IoT Device Simulator
==============================
Enhanced simulator supporting multiple device IDs, event types,
and an auto-fire mode for stress-testing the pipeline.

Run directly:  python -m simulator.iot_device
"""

import httpx
import asyncio
import random
from datetime import datetime, timezone

from config.settings import INGESTION_API_URL, INGESTION_API_KEY
from utils.logger import get_logger


log = get_logger(__name__)


# ──────────────────────────────────────────────
#  Registered Devices (must match seed data in database/seed.py)
# ──────────────────────────────────────────────
DEVICES = [
    {"device_id": "PB-101",  "event_type": "panic_button"},
    {"device_id": "PB-102",  "event_type": "panic_button"},
    {"device_id": "FA-101",  "event_type": "fire_alarm"},
]


async def send_alert(device_id: str, event_type: str) -> None:
    """Send a single alert to the ingestion server."""
    payload = {
        "device_id":  device_id,
        "event_type": event_type,
        "timestamp":  datetime.now(timezone.utc).isoformat(),
    }

    try:
        headers = {"X-API-Key": INGESTION_API_KEY}
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.post(
                INGESTION_API_URL, 
                json=payload,
                headers=headers
            )

        if response.status_code == 200:
            data = response.json()
            log.info(
                f"[OK] Alert acknowledged  |  "
                f"event={data.get('event_id', 'N/A')}  "
                f"latency={data.get('latency_ms', 'N/A')}ms"
            )
        else:
            log.error(f"Server returned HTTP {response.status_code}")

    except httpx.ConnectError:
        log.error("Could not connect to ingestion server. Is it running?")
    except Exception as exc:
        log.error(f"Unexpected error: {exc}")


async def interactive_mode() -> None:
    """Interactive CLI for manually triggering alerts."""
    print("\n" + "=" * 60)
    print("   ACOD — IoT Edge Device Simulator")
    print("=" * 60)
    print("\n  Commands:")
    print("    [ENTER]        ->  Trigger a random device")
    print("    [1-9]          ->  Trigger a specific device (see list)")
    print("    auto [N]       ->  Auto-fire N random alerts (default 5)")
    print("    unknown        ->  Trigger an unregistered device")
    print("    exit           ->  Quit\n")

    print("\n  Registered Devices:")
    for i, dev in enumerate(DEVICES, 1):
        print(f"    [{i}]  {dev['device_id']:8s}  ({dev['event_type']})")
    print()

    while True:
        try:
            user_input = await asyncio.get_event_loop().run_in_executor(
                None, lambda: input("  ❯ ").strip()
            )
        except (EOFError, KeyboardInterrupt):
            break

        if user_input.lower() == "exit":
            break

        # ── Auto-fire mode ──
        if user_input.lower().startswith("auto"):
            parts = user_input.split()
            count = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 5
            log.info(f"[AUTO] Auto-fire mode  |  sending {count} alerts ...")
            for i in range(count):
                dev = random.choice(DEVICES)
                await send_alert(dev["device_id"], dev["event_type"])
                await asyncio.sleep(0.3)
            continue

        # ── Unknown device test ──
        if user_input.lower() == "unknown":
            await send_alert("XX-000", "unknown_device")
            continue

        # ── Specific device by number ──
        if user_input.isdigit():
            idx = int(user_input) - 1
            if 0 <= idx < len(DEVICES):
                dev = DEVICES[idx]
                await send_alert(dev["device_id"], dev["event_type"])
            else:
                print(f"  ⚠  Invalid device number. Use 1–{len(DEVICES)}")
            continue

        # ── Random device (just press Enter) ──
        dev = random.choice(DEVICES)
        await send_alert(dev["device_id"], dev["event_type"])


if __name__ == "__main__":
    asyncio.run(interactive_mode())
