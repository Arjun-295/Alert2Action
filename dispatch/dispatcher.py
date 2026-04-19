"""
ACOD — Dispatch Engine  (FR4)
===============================
Sends validated EIDO payloads to the RapidSOS / 9-1-1 CAD
endpoint with OAuth 2.0 authentication and exponential-backoff
retry logic.
"""

import asyncio
import httpx

from config.settings import (
    RAPIDSOS_API_URL,
    DISPATCH_AUTH_TOKEN,
    DISPATCH_MAX_RETRIES,
    DISPATCH_RETRY_BASE_DELAY,
    DISPATCH_REQUEST_TIMEOUT,
)
from utils.logger import get_logger

log = get_logger(__name__)


async def dispatch(eido_payload: dict) -> dict:
    """
    POST the EIDO payload to the emergency dispatch endpoint.

    Implements:
      - OAuth 2.0 Bearer token authentication
      - Exponential backoff retry (1s → 2s → 4s)
      - Structured result dict for downstream logging

    Returns:
        dict with keys: success (bool), status_code, cad_incident_id, attempts, error
    """
    headers = {
        "Content-Type":  "application/json",
        "Authorization": DISPATCH_AUTH_TOKEN,
    }

    incident_id = eido_payload.get("incident", {}).get("incident_id", "UNKNOWN")
    result = {
        "success":         False,
        "status_code":     None,
        "cad_incident_id": None,
        "attempts":        0,
        "error":           None,
    }

    async with httpx.AsyncClient(timeout=DISPATCH_REQUEST_TIMEOUT) as client:
        for attempt in range(1, DISPATCH_MAX_RETRIES + 1):
            result["attempts"] = attempt

            try:
                log.info(
                    f"[DISPATCH] Sending  |  incident={incident_id}  "
                    f"attempt={attempt}/{DISPATCH_MAX_RETRIES}"
                )

                response = await client.post(
                    RAPIDSOS_API_URL,
                    json=eido_payload,
                    headers=headers,
                )
                result["status_code"] = response.status_code

                if response.status_code == 200:
                    body = response.json()
                    result["success"] = True
                    result["cad_incident_id"] = body.get("cad_incident_id")

                    log.info(
                        f"[OK] DISPATCH SUCCESS  |  incident={incident_id}  "
                        f"CAD={result['cad_incident_id']}  attempts={attempt}"
                    )
                    return result

                # Non-200 — log and retry
                log.warning(
                    f"Dispatch returned HTTP {response.status_code}  |  "
                    f"incident={incident_id}  attempt={attempt}"
                )

            except httpx.ConnectError:
                log.error(
                    f"Connection refused  |  endpoint={RAPIDSOS_API_URL}  "
                    f"attempt={attempt}"
                )
                result["error"] = "Connection refused"

            except httpx.TimeoutException:
                log.error(f"Request timed out  |  attempt={attempt}")
                result["error"] = "Timeout"

            except Exception as exc:
                log.error(f"Unexpected error  |  {exc}")
                result["error"] = str(exc)

            # Exponential backoff before next retry
            if attempt < DISPATCH_MAX_RETRIES:
                delay = DISPATCH_RETRY_BASE_DELAY * (2 ** (attempt - 1))
                log.info(f"[RETRY] Retrying in {delay}s ...")
                await asyncio.sleep(delay)

    log.critical(
        f"[FAILED] DISPATCH FAILED  |  incident={incident_id}  "
        f"after {DISPATCH_MAX_RETRIES} attempts"
    )
    return result
