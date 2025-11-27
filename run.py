"""
Run this script to start the Geofence Event Processing Service.
The service will be available at http://localhost:8000
API documentation at http://localhost:8000/docs
"""
import uvicorn
from config import API_HOST, API_PORT

if __name__ == "__main__":
    print("=" * 60)
    print("Starting Geofence Event Processing Service")
    print("=" * 60)
    print(f"Server: http://{API_HOST}:{API_PORT}")
    print(f"API Docs: http://{API_HOST}:{API_PORT}/docs")
    print(f"Health Check: http://{API_HOST}:{API_PORT}/health")
    print("=" * 60)
    print("\nPress Ctrl+C to stop the server\n")
    
    uvicorn.run(
        "main:app",
        host=API_HOST,
        port=API_PORT,
        reload=True,
        log_level="info"
    )
