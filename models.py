"""Data models for the geofence service."""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Literal
from datetime import datetime
from enum import Enum

class LocationEvent(BaseModel):
    """Incoming GPS location event from a vehicle."""
    vehicle_id: str = Field(..., description="Unique identifier for the vehicle")
    latitude: float = Field(..., ge=-90, le=90, description="Latitude coordinate")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude coordinate")
    timestamp: Optional[datetime] = Field(default=None, description="Event timestamp (UTC)")
    
    @field_validator('timestamp', mode='before')
    @classmethod
    def set_timestamp(cls, v):
        """Set timestamp to current time if not provided."""
        return v or datetime.utcnow()


class EventType(str, Enum):
    """Type of zone transition event."""
    ENTER = "enter"
    EXIT = "exit"


class ZoneEvent(BaseModel):
    """Zone transition event (enter or exit)."""
    vehicle_id: str
    zone_id: str
    zone_name: str
    event_type: EventType
    latitude: float
    longitude: float
    timestamp: datetime


class VehicleStatus(BaseModel):
    """Current zone status for a vehicle."""
    vehicle_id: str
    current_zones: List[str] = Field(default_factory=list, description="IDs of zones currently occupied")
    last_location: Optional[dict] = None
    last_updated: Optional[datetime] = None
    recent_events: List[ZoneEvent] = Field(default_factory=list, description="Recent zone transition events")


class Zone(BaseModel):
    """Geographic zone definition."""
    id: str
    name: str
    polygon: List[tuple]  
