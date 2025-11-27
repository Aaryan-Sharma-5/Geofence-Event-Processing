"""Configuration settings for the geofence service."""
from typing import List, Dict
import logging

LOG_LEVEL = logging.INFO
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

API_HOST = "0.0.0.0"
API_PORT = 8000

# Sample geofence zones, using simplified rectangular zones for demonstration
# Format: {"name": str, "polygon": List of (lat, lon) tuples forming a closed polygon}
GEOFENCE_ZONES = [
    {
        "id": "zone_downtown",
        "name": "Downtown Mumbai",
        "polygon": [
            (19.0850, 72.8750),  
            (19.0850, 72.8900),  
            (19.0700, 72.8900),  
            (19.0700, 72.8750),  
            (19.0850, 72.8750),  
        ]
    },
    {
        "id": "zone_airport",
        "name": "Bangalore Airport",
        "polygon": [
            (13.2050, 77.7100),  
            (13.2050, 77.7250),
            (13.1900, 77.7250),
            (13.1900, 77.7100),
            (13.2050, 77.7100),
        ]
    },
    {
        "id": "zone_midtown",
        "name": "Midtown Delhi",
        "polygon": [
            (28.6350, 77.2150),  
            (28.6350, 77.2300),
            (28.6200, 77.2300),
            (28.6200, 77.2150),
            (28.6350, 77.2150),
        ]
    }
]

MAX_EVENT_HISTORY = 1000  
