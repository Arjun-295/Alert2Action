"""
ACOD — Ingestion Schemas
==========================
Pydantic models for request validation and response structure
on the alert ingestion endpoint (FR1).
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class AlertPayload(BaseModel):
    """
    Incoming hardware alert from an IoT device.

    Required fields per PRD FR1:
      - device_id:  unique identifier of the triggering device
      - event_type: category of alert (panic_button, fire_alarm, etc.)
      - timestamp:  ISO 8601 UTC timestamp of the event
    """
    device_id:  str = Field(..., min_length=1, examples=["PB-882"])
    event_type: str = Field(..., min_length=1, examples=["panic_button"])
    timestamp:  str = Field(
        ...,
        examples=["2026-04-17T12:30:00Z"],
        description="ISO 8601 UTC timestamp",
    )


class AlertResponse(BaseModel):
    """Standard response after an alert has been processed."""
    status:       str                       # "accepted", "error", "dispatched", "dispatch_failed"
    message:      str
    device_id:    Optional[str]  = None
    event_id:     Optional[str]  = None     # internal tracking ID
    processed_at: Optional[str]  = None
    latency_ms:   Optional[float] = None    # processing time in milliseconds
