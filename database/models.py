"""
ACOD — ORM Models
==================
Defines the relational schema for Devices and Locations.
Each device is linked to exactly one physical location.
"""

from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from database.connection import Base


class Location(Base):
    """
    Represents a physical location within an institutional property.

    Fields map directly to NENA i3 EIDO spatial fields:
    site → campus/resort name, structure → building, wing, floor (int), room.
    """
    __tablename__ = "locations"

    id        = Column(Integer, primary_key=True, autoincrement=True)
    site      = Column(String(120), nullable=False)   # e.g. "Oceanview Resort"
    structure = Column(String(120), nullable=False)   # e.g. "North Tower"
    wing      = Column(String(60),  nullable=True)    # e.g. "West Wing"
    floor     = Column(Integer,     nullable=False)    # strictly integer per FR3
    room      = Column(String(30),  nullable=False)   # e.g. "N-412"

    # Back reference
    devices = relationship("Device", back_populates="location")

    def __repr__(self) -> str:
        return f"<Location {self.site} / {self.structure} / Floor {self.floor} / {self.room}>"


class Device(Base):
    """
    Represents an IoT alerting device (panic button, fire alarm, etc.)
    registered to a specific physical location.
    """
    __tablename__ = "devices"

    id          = Column(Integer, primary_key=True, autoincrement=True)
    device_id   = Column(String(30), unique=True, nullable=False, index=True)
    device_type = Column(String(60), nullable=False)   # e.g. "panic_button"
    description = Column(String(200), nullable=True)

    location_id = Column(Integer, ForeignKey("locations.id"), nullable=False)
    location    = relationship("Location", back_populates="devices")

    def __repr__(self) -> str:
        return f"<Device {self.device_id} ({self.device_type}) → {self.location}>"
