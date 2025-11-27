# Geofence Event Processing Service

A location-based service for tracking taxi vehicles through geographic zones with real-time boundary detection. Features an interactive web dashboard with live map visualization of vehicle movements across Indian cities.

## Quick Start

### Installation
```powershell
# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run the service
python run.py
```

### Access Points
- **Dashboard**: http://localhost:8000 - Interactive map with real-time tracking
- **API Docs**: http://localhost:8000/docs - Swagger UI for testing
- **Health Check**: http://localhost:8000/health - Service status

## API Endpoints

- **GET /** - Interactive web dashboard with live map
- **POST /events** - Submit GPS location events from vehicles
- **GET /vehicles/{id}/status** - Query current zone status for a vehicle
- **GET /vehicles** - List all tracked vehicles
- **GET /zones** - List all geofence zones
- **GET /stats** - Service statistics (events, vehicles, transitions)
- **GET /health** - Health check endpoint

## Example Usage

### Via Web Dashboard
1. Open http://localhost:8000 in your browser
2. Use the interactive map to visualize zones
3. Submit test events using the quick-test buttons
4. Watch real-time updates on the map and event feed

### Via API
```python
import requests

# Submit location event (Mumbai Downtown)
response = requests.post("http://localhost:8000/events", json={
    "vehicle_id": "taxi_001",
    "latitude": 19.0775,
    "longitude": 72.8825
})
print(response.json())  # Shows enter/exit events

# Get vehicle status
status = requests.get("http://localhost:8000/vehicles/taxi_001/status")
print(status.json())
```

## Design Decisions

### Technology Stack
- **FastAPI** - Modern web framework with automatic API documentation
- **Shapely 2.0.2** - Industrial-grade point-in-polygon detection for geofencing
- **Pydantic 2.5.0** - Data validation with type safety
- **Uvicorn 0.24.0** - High-performance ASGI server
- **Leaflet.js** - Interactive map visualization
- **NumPy** - Optimized for Shapely compatibility

### Key Choices
- **In-memory storage** - Fast and simple for assessment; Redis/PostgreSQL recommended for production
- **REST API** - Standard HTTP endpoints, easy to test and integrate
- **Event-driven architecture** - Real-time zone detection on each location update
- **Interactive dashboard** - Web UI with live map for monitoring and testing
- **Minimalist design** - Black/white/grey color scheme for professional appearance

## Zones Configuration

Three zones covering major Indian cities are pre-configured in `config.py`:

| Zone | Location | Coordinates |
|------|----------|-------------|
| **Downtown Mumbai** | Colaba/Fort area | Lat 19.07-19.085°N, Lon 72.875-72.89°E |
| **Midtown Delhi** | Connaught Place area | Lat 28.62-28.635°N, Lon 77.215-77.23°E |
| **Bangalore Airport** | Kempegowda International | Lat 13.19-13.205°N, Lon 77.71-77.725°E |

Each zone is defined as a rectangular polygon for demonstration purposes. The system supports complex polygon shapes.

## Assumptions

- GPS coordinates are reasonably accurate (±10m)
- Events may arrive out of order (each event processed independently)
- Zones are static and loaded at startup from configuration
- Single-instance deployment (no distributed coordination)
- All timestamps in UTC
- Vehicles can be in multiple zones simultaneously (overlapping zones supported)
- Windows environment with PowerShell (UTF-8 encoding handled)

## Features

✅ **Real-time zone detection** - Instant enter/exit events on GPS updates  
✅ **Interactive dashboard** - Live map with Leaflet.js showing zones and vehicles  
✅ **REST API** - 7 endpoints with automatic Swagger documentation  
✅ **Vehicle tracking** - Maintains state and history for each vehicle  
✅ **Statistics** - Real-time metrics on events, vehicles, and transitions  
✅ **Error handling** - Comprehensive logging and HTTP error responses  
✅ **Modern UI** - Professional black/grey/white design with hover effects  

## Future Improvements

Given more time, I would add:

1. **Persistent Storage** - Redis for caching + PostgreSQL for long-term storage
2. **Testing Suite** - Unit tests and integration tests with pytest
3. **Performance** - Spatial indexing (R-tree) for zones, caching strategies
4. **Security** - JWT authentication, API keys, rate limiting
5. **Monitoring** - Prometheus metrics, Grafana dashboards, structured logging
6. **Advanced Features** - Circular zones, dwell time detection, zone hierarchies, geofencing alerts
7. **Scalability** - Horizontal scaling with Redis pub/sub, load balancing
8. **Mobile SDK** - Client libraries for iOS/Android with offline support

## Project Structure

```
├── main.py              # FastAPI application with 7 REST endpoints
├── geofence.py          # Core zone detection engine (Shapely point-in-polygon)
├── tracker.py           # Vehicle state management and event detection
├── models.py            # Pydantic data models (validation)
├── config.py            # Configuration and zone definitions
├── run.py               # Service launcher (Uvicorn)
├── requirements.txt     # Python dependencies
├── static/
│   └── index.html       # Interactive web dashboard with Leaflet map
├── .gitignore           # Git ignore patterns
└── README.md            # This file
```

## Technical Highlights

- **Point-in-Polygon Algorithm**: Uses Shapely's optimized geometric operations
- **Set-based Detection**: Efficient zone transition detection using set differences
- **Polygon Caching**: Zones converted to Shapely objects once at startup
- **Event History**: Maintains last 1000 events per vehicle (configurable)
- **Auto-reload**: Development mode with automatic code reloading
- **Type Safety**: Full type hints throughout codebase
- **Error Resilience**: Try-catch blocks with detailed logging

## Performance Characteristics

- **Time Complexity**: O(Z) per location event, where Z = number of zones
- **Space Complexity**: O(V × H) where V = vehicles, H = history size per vehicle
- **Typical Response Time**: <10ms for zone detection
- **Concurrent Support**: Async/await with FastAPI for high throughput
