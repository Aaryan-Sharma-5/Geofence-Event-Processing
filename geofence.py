"""Core geofencing logic for zone detection."""
import logging
from typing import List, Set, Tuple
from shapely.geometry import Point, Polygon
from models import Zone
from config import GEOFENCE_ZONES

logger = logging.getLogger(__name__)


class GeofenceEngine:
    """Engine for detecting point-in-polygon zone containment."""
    def __init__(self, zones: List[dict] = None):
        """Initialize with zone definitions."""
        self.zones = zones or GEOFENCE_ZONES
        self._polygon_cache = {}
        self._build_polygon_cache()
    
    def _build_polygon_cache(self):
        """Pre-build Shapely Polygon objects for performance."""
        for zone in self.zones:
            try:
                coords = [(lat, lon) for lat, lon in zone['polygon']]
                poly = Polygon(coords)
                
                if not poly.is_valid:
                    logger.warning(f"Invalid polygon for zone {zone['id']}: {poly}")
                    poly = poly.buffer(0)
                
                self._polygon_cache[zone['id']] = {
                    'polygon': poly,
                    'name': zone['name']
                }
                logger.info(f"Loaded zone: {zone['id']} ({zone['name']})")
            except Exception as e:
                logger.error(f"Failed to create polygon for zone {zone['id']}: {e}")
    
    def detect_zones(self, latitude: float, longitude: float) -> Set[str]:
        """Detect which zones contain the given point."""
        point = Point(latitude, longitude)  
        zones_containing_point = set()
        
        for zone_id, zone_data in self._polygon_cache.items():
            try:
                if zone_data['polygon'].contains(point):
                    zones_containing_point.add(zone_id)
                    logger.debug(f"Point ({latitude}, {longitude}) is in zone {zone_id}")
            except Exception as e:
                logger.error(f"Error checking point against zone {zone_id}: {e}")
        
        return zones_containing_point
    
    def get_zone_name(self, zone_id: str) -> str:
        """Get the human-readable name for a zone."""
        zone_data = self._polygon_cache.get(zone_id)
        return zone_data['name'] if zone_data else zone_id
    
    def list_zones(self) -> List[dict]:
        """List all available zones."""
        return [
            {
                'id': zone_id,
                'name': zone_data['name'],
                'area': zone_data['polygon'].area
            }
            for zone_id, zone_data in self._polygon_cache.items()
        ]
