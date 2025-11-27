"""Vehicle tracking and event detection service."""
import logging
from typing import Dict, List, Set
from datetime import datetime
from collections import defaultdict, deque
from models import LocationEvent, ZoneEvent, VehicleStatus, EventType
from geofence import GeofenceEngine
from config import MAX_EVENT_HISTORY

logger = logging.getLogger(__name__)

class VehicleTracker:
    """Tracks vehicle locations and detects zone transition events."""
    
    def __init__(self, geofence_engine: GeofenceEngine):
        """Initialize the vehicle tracker. """
        self.geofence_engine = geofence_engine
        
        # Track current zones for each vehicle
        self._vehicle_zones: Dict[str, Set[str]] = defaultdict(set)
        
        # Track last known location for each vehicle
        self._vehicle_locations: Dict[str, dict] = {}
        
        self._vehicle_events: Dict[str, deque] = defaultdict(
            lambda: deque(maxlen=MAX_EVENT_HISTORY)
        )
        
        self._stats = {
            'total_events_processed': 0,
            'total_zone_transitions': 0,
            'active_vehicles': 0
        }
    
    def process_location_event(self, event: LocationEvent) -> List[ZoneEvent]:
        """Process a location event and detect zone transitions."""
        try:
            self._stats['total_events_processed'] += 1
            vehicle_id = event.vehicle_id
            
            current_zones = self.geofence_engine.detect_zones(
                event.latitude, 
                event.longitude
            )
            
            previous_zones = self._vehicle_zones.get(vehicle_id, set())
            
            zone_events = []
            entered_zones = current_zones - previous_zones
            for zone_id in entered_zones:
                zone_event = ZoneEvent(
                    vehicle_id=vehicle_id,
                    zone_id=zone_id,
                    zone_name=self.geofence_engine.get_zone_name(zone_id),
                    event_type=EventType.ENTER,
                    latitude=event.latitude,
                    longitude=event.longitude,
                    timestamp=event.timestamp
                )
                zone_events.append(zone_event)
                self._vehicle_events[vehicle_id].append(zone_event)
                logger.info(f"Vehicle {vehicle_id} ENTERED zone {zone_id}")
            
            exited_zones = previous_zones - current_zones
            for zone_id in exited_zones:
                zone_event = ZoneEvent(
                    vehicle_id=vehicle_id,
                    zone_id=zone_id,
                    zone_name=self.geofence_engine.get_zone_name(zone_id),
                    event_type=EventType.EXIT,
                    latitude=event.latitude,
                    longitude=event.longitude,
                    timestamp=event.timestamp
                )
                zone_events.append(zone_event)
                self._vehicle_events[vehicle_id].append(zone_event)
                logger.info(f"Vehicle {vehicle_id} EXITED zone {zone_id}")
            
            self._vehicle_zones[vehicle_id] = current_zones
            self._vehicle_locations[vehicle_id] = {
                'latitude': event.latitude,
                'longitude': event.longitude,
                'timestamp': event.timestamp
            }
            
            if zone_events:
                self._stats['total_zone_transitions'] += len(zone_events)
            
            self._stats['active_vehicles'] = len(self._vehicle_zones)
            
            return zone_events
            
        except Exception as e:
            logger.error(f"Error processing location event for vehicle {event.vehicle_id}: {e}", 
                        exc_info=True)
            return []
    
    def get_vehicle_status(self, vehicle_id: str) -> VehicleStatus:
        """Get current status for a vehicle."""
        current_zones = list(self._vehicle_zones.get(vehicle_id, set()))
        last_location = self._vehicle_locations.get(vehicle_id)
        recent_events = list(self._vehicle_events.get(vehicle_id, []))[-10:]
        
        return VehicleStatus(
            vehicle_id=vehicle_id,
            current_zones=current_zones,
            last_location=last_location,
            last_updated=last_location['timestamp'] if last_location else None,
            recent_events=recent_events
        )
    
    def get_all_vehicles(self) -> List[str]:
        """Get list of all tracked vehicle IDs."""
        return list(self._vehicle_zones.keys())
    
    def get_statistics(self) -> dict:
        """Get service statistics."""
        return self._stats.copy()
