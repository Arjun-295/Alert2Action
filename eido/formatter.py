"""
ACOD — EIDO Payload Formatter  (FR3)
======================================
Transforms unified event data into a structured JSON payload
conforming to the NENA i3 Emergency Incident Data Object schema.
"""

from utils.logger import get_logger

log = get_logger(__name__)


def build_eido(event: dict, context: dict) -> dict:
    """
    Construct a NENA i3 EIDO-compliant payload.

    Args:
        event:   the internal event envelope (event_id, device_id, event_type, timestamp)
        context: the unified spatial data from the Unification Engine

    Returns:
        A dict representing the EIDO JSON payload ready for dispatch.
    """

    eido = {
        "eido_version": "1.0",
        "incident": {
            "incident_id": event["event_id"],
            "type":        event["event_type"],
            "urgency":     "Immediate",
            "timestamp":   event["timestamp"],

            "location": {
                "site":      context["site"],
                "structure": context["structure"],
                "wing":      context["wing"],
                "floor":     int(context["floor"]),      # strictly int per FR3
                "room":      context["room"],
            },

            "device_info": {
                "device_id":   event["device_id"],
                "device_type": context["device_type"],
                "description": context["device_description"],
                "status":      "Active Tracking",
            },
        },
    }

    log.info(
        f"[EIDO] Built  |  incident={event['event_id']}  "
        f"type={event['event_type']}  floor={context['floor']}"
    )

    return eido
