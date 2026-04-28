"""
ACOD — ORM Models
==================
Defines the relational schema for the hierarchical spatial registry,
personnel tracking, and incident logging.
"""

from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship

from database.connection import Base


class Organization(Base):
    """The overarching company or tenant (e.g., 'Grand Resort Group')."""
    __tablename__ = "organizations"

    id   = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(120), nullable=False, unique=True)

    facilities = relationship("Facility", back_populates="organization", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Organization {self.name}>"


class Facility(Base):
    """A physical building (e.g., 'North Tower')."""
    __tablename__ = "facilities"

    id              = Column(Integer, primary_key=True, autoincrement=True)
    name            = Column(String(120), nullable=False)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)

    organization = relationship("Organization", back_populates="facilities")
    rooms        = relationship("Room", back_populates="facility", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Facility {self.name} @ {self.organization.name if self.organization else 'N/A'}>"


class Room(Base):
    """
    Specific spaces within a facility.
    Maps directly to Dashboard SVG IDs via 'svg_id'.
    """
    __tablename__ = "rooms"

    id          = Column(Integer, primary_key=True, autoincrement=True)
    name        = Column(String(60),  nullable=False)   # e.g. "Room 304"
    svg_id      = Column(String(60),  nullable=False)   # e.g. "room_top_1"
    floor       = Column(Integer,     nullable=False)   # strictly integer per FR3
    wing        = Column(String(60),  nullable=True)
    facility_id = Column(Integer, ForeignKey("facilities.id"), nullable=False)

    facility  = relationship("Facility", back_populates="rooms")
    devices   = relationship("Device", back_populates="room", cascade="all, delete-orphan")
    personnel = relationship("Personnel", back_populates="room")
    incidents = relationship("Incident", back_populates="room")

    def __repr__(self) -> str:
        return f"<Room {self.name} (Floor {self.floor})>"


class Personnel(Base):
    """Staff members assigned to specific rooms."""
    __tablename__ = "personnel"

    id         = Column(Integer, primary_key=True, autoincrement=True)
    first_name = Column(String(60), nullable=False)
    last_name  = Column(String(60), nullable=False)
    employee_id= Column(String(30), unique=True, nullable=False)
    role       = Column(String(60), nullable=True)     # e.g. "Housekeeping", "Security"
    
    room_id    = Column(Integer, ForeignKey("rooms.id"), nullable=True)
    room       = relationship("Room", back_populates="personnel")
    incidents  = relationship("Incident", back_populates="personnel")

    def __repr__(self) -> str:
        return f"<Personnel {self.first_name} {self.last_name} ({self.role})>"


class Device(Base):
    """IoT Sensors (panic buttons, cameras, etc.)"""
    __tablename__ = "devices"

    id          = Column(Integer, primary_key=True, autoincrement=True)
    device_id   = Column(String(30), unique=True, nullable=False, index=True)
    device_type = Column(String(60), nullable=False)
    description = Column(String(200), nullable=True)

    room_id     = Column(Integer, ForeignKey("rooms.id"), nullable=False)
    room        = relationship("Room", back_populates="devices")
    incidents   = relationship("Incident", back_populates="device")

    def __repr__(self) -> str:
        return f"<Device {self.device_id} ({self.device_type})>"


class Incident(Base):
    """Historical record of triggered crises."""
    __tablename__ = "incidents"

    id          = Column(Integer, primary_key=True, autoincrement=True)
    event_id    = Column(String(60), unique=True, nullable=False)
    event_type  = Column(String(60), nullable=False)
    timestamp   = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    status      = Column(String(30), default="triggered") # triggered, dispatched, cleared
    
    device_id   = Column(Integer, ForeignKey("devices.id"), nullable=False)
    personnel_id= Column(Integer, ForeignKey("personnel.id"), nullable=True)
    room_id     = Column(Integer, ForeignKey("rooms.id"), nullable=False)

    device    = relationship("Device", back_populates="incidents")
    personnel = relationship("Personnel", back_populates="incidents")
    room      = relationship("Room", back_populates="incidents")

    def __repr__(self) -> str:
        return f"<Incident {self.event_id} ({self.event_type})>"
