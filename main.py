"""FastAPI application for geofence event processing."""
import logging
from typing import List
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from pathlib import Path
from models import LocationEvent, VehicleStatus, ZoneEvent
from geofence import GeofenceEngine
from tracker import VehicleTracker
from config import LOG_LEVEL, LOG_FORMAT

logging.basicConfig(level=LOG_LEVEL, format=LOG_FORMAT)
logger = logging.getLogger(__name__)

geofence_engine: GeofenceEngine = None
vehicle_tracker: VehicleTracker = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup and shutdown."""
    global geofence_engine, vehicle_tracker
    
    logger.info("Starting Geofence Event Processing Service")
    geofence_engine = GeofenceEngine()
    vehicle_tracker = VehicleTracker(geofence_engine)
    logger.info(f"Loaded {len(geofence_engine.list_zones())} geofence zones")
    
    yield
    
    logger.info("Shutting down Geofence Event Processing Service")

# Create FastAPI app
app = FastAPI(
    title="Geofence Event Processing Service",
    description="Real-time vehicle tracking and geofence zone detection service for taxi fleet management",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the web UI."""
    html_file = Path(__file__).parent / "static" / "index.html"
    if html_file.exists():
        return HTMLResponse(content=html_file.read_text(encoding='utf-8'), status_code=200)
    
    # Fallback to API info if no UI
    return HTMLResponse(content="""
        <html>
            <body style="font-family: Arial; padding: 50px; text-align: center;">
                <h1>Geofence Event Processing Service</h1>
                <p>API Documentation: <a href="/docs">/docs</a></p>
            </body>
        </html>
    """, status_code=200)

@app.post(
    "/events",
    response_model=List[ZoneEvent],
    status_code=status.HTTP_200_OK,
    summary="Submit vehicle location event",
    description="Submit a GPS location event from a vehicle. Returns any zone transition events detected."
)
async def submit_location_event(event: LocationEvent):
    """Process a location event from a vehicle."""
    try:
        logger.debug(f"Received location event for vehicle {event.vehicle_id}")
        zone_events = vehicle_tracker.process_location_event(event)
        
        if zone_events:
            logger.info(f"Vehicle {event.vehicle_id}: {len(zone_events)} zone transition(s) detected")
        
        return zone_events
    
    except Exception as e:
        logger.error(f"Error processing location event: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process location event: {str(e)}"
        )

@app.get(
    "/vehicles/{vehicle_id}/status",
    response_model=VehicleStatus,
    summary="Get vehicle status",
    description="Query the current zone status and recent events for a specific vehicle"
)
async def get_vehicle_status(vehicle_id: str):
    """Get current zone status for a vehicle."""
    try:
        vehicle_status = vehicle_tracker.get_vehicle_status(vehicle_id)
        
        if vehicle_status.last_location is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Vehicle {vehicle_id} not found. No location data received."
            )
        
        return vehicle_status
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting vehicle status: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get vehicle status: {str(e)}"
        )

@app.get(
    "/vehicles",
    response_model=List[str],
    summary="List all vehicles",
    description="Get a list of all vehicle IDs currently tracked by the system"
)
async def list_vehicles():
    """Get list of all tracked vehicles."""
    try:
        return vehicle_tracker.get_all_vehicles()
    except Exception as e:
        logger.error(f"Error listing vehicles: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list vehicles: {str(e)}"
        )

@app.get(
    "/zones",
    summary="List geofence zones",
    description="Get information about all configured geofence zones"
)
async def list_zones():
    """Get list of all geofence zones."""
    try:
        return geofence_engine.list_zones()
    except Exception as e:
        logger.error(f"Error listing zones: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list zones: {str(e)}"
        )

@app.get(
    "/health",
    summary="Health check",
    description="Service health check endpoint"
)
async def health_check():
    """Health check endpoint for monitoring."""
    return {
        "status": "healthy",
        "service": "geofence-event-processing",
        "zones_loaded": len(geofence_engine.list_zones()) if geofence_engine else 0
    }

@app.get(
    "/stats",
    summary="Service statistics",
    description="Get operational statistics for the service"
)
async def get_statistics():
    """Get service statistics."""
    try:
        stats = vehicle_tracker.get_statistics()
        stats['zones_configured'] = len(geofence_engine.list_zones())
        return stats
    except Exception as e:
        logger.error(f"Error getting statistics: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get statistics: {str(e)}"
        )

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for unhandled errors."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "An internal error occurred. Please check server logs.",
            "type": type(exc).__name__
        }
    )
