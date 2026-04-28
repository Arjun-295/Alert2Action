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
    
    Includes:
    - Spatial location (Site, Structure, Floor, Room)
    - Device metadata
    - Subscriber info (Personnel linked to the location)
    - Custom extensions (SVG IDs for mapping)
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

            "subscriber": {
                "name":      context["personnel"]["name"] if context.get("personnel") else "Unknown",
                "role":      context["personnel"]["role"] if context.get("personnel") else "N/A",
                "id":        context["personnel"]["employee_id"] if context.get("personnel") else "N/A",
            },

            "device_info": {
                "device_id":   event["device_id"],
                "device_type": context["device_type"],
                "description": context["device_description"],
                "status":      "Active Tracking",
            },

            "additional_info": {
                "organization": context["organization"],
                "facility":     context["facility"],
                "svg_id":       context["svg_id"],       # Pass SVG ID for dashboard highlighting
            }
        },
    }

    log.info(
        f"[EIDO] Built  |  incident={event['event_id']}  "
        f"personnel={eido['incident']['subscriber']['name']}  "
        f"svg_id={context['svg_id']}"
    )

    return eido
