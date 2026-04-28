"""
ACOD — EIDO Schema Validator  (FR3 — Data Accuracy KPI)
=========================================================
Validates every outgoing EIDO payload against a JSON Schema
to ensure 100 % compliance with the NENA i3 EIDO structure.
"""

import jsonschema
from utils.logger import get_logger

log = get_logger(__name__)


# ──────────────────────────────────────────────
#  NENA i3 EIDO JSON Schema (subset for prototype)
# ──────────────────────────────────────────────
EIDO_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "NENA i3 EIDO Payload",
    "type": "object",
    "required": ["eido_version", "incident"],
    "properties": {
        "eido_version": {
            "type": "string",
            "const": "1.0",
        },
        "incident": {
            "type": "object",
            "required": [
                "incident_id", "type", "urgency",
                "timestamp", "location", "device_info",
            ],
            "properties": {
                "incident_id": {"type": "string", "minLength": 1},
                "type":        {"type": "string", "minLength": 1},
                "urgency":     {"type": "string", "enum": ["Immediate", "Urgent", "Expected"]},
                "timestamp":   {"type": "string", "minLength": 1},

                "location": {
                    "type": "object",
                    "required": ["site", "structure", "floor", "room"],
                    "properties": {
                        "site":      {"type": "string", "minLength": 1},
                        "structure": {"type": "string", "minLength": 1},
                        "wing":      {"type": "string"},
                        "floor":     {"type": "integer"},
                        "room":      {"type": "string", "minLength": 1},
                    },
                    "additionalProperties": False,
                },

                "subscriber": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "role": {"type": "string"},
                        "id":   {"type": "string"},
                    },
                    "additionalProperties": False,
                },

                "device_info": {
                    "type": "object",
                    "required": ["device_id", "device_type", "status"],
                    "properties": {
                        "device_id":   {"type": "string", "minLength": 1},
                        "device_type": {"type": "string", "minLength": 1},
                        "description": {"type": "string"},
                        "status":      {"type": "string"},
                    },
                    "additionalProperties": False,
                },

                "additional_info": {
                    "type": "object",
                    "properties": {
                        "organization": {"type": "string"},
                        "facility":     {"type": "string"},
                        "svg_id":       {"type": "string"},
                    },
                    "additionalProperties": False,
                },
            },
            "additionalProperties": False,
        },
    },
    "additionalProperties": False,
}


def validate_eido(payload: dict) -> bool:
    """
    Validate the given EIDO payload against the schema.

    Returns True if valid.
    Raises jsonschema.ValidationError with details if invalid.
    """
    try:
        jsonschema.validate(instance=payload, schema=EIDO_SCHEMA)
        log.info(f"[VALID] EIDO OK  |  incident={payload['incident']['incident_id']}")
        return True
    except jsonschema.ValidationError as exc:
        log.error(
            f"EIDO validation FAILED  |  "
            f"path={'->'.join(str(p) for p in exc.absolute_path)}  "
            f"error={exc.message}"
        )
        raise
