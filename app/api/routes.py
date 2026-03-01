from datetime import datetime, timezone
from typing import Dict, List, Optional

from fastapi import APIRouter, Query, status

from app.dependencies import get_sensor_service
from app.models.sensor import ProcessedReading, SensorReading

router = APIRouter()


@router.post(
    "/ingest",
    response_model=ProcessedReading,
    status_code=status.HTTP_201_CREATED,
    summary="Ingest a sensor reading",
    description=(
        "Accepts a raw IoT sensor reading, converts Celsius to Fahrenheit, "
        "flags high-temperature alerts (>100 °F), and persists the result."
    ),
)
def ingest_reading(reading: SensorReading) -> ProcessedReading:
    service = get_sensor_service()
    return service.ingest(reading)


@router.get(
    "/readings",
    response_model=List[ProcessedReading],
    summary="List processed readings",
    description="Returns all stored readings, optionally filtered by sensor_id.",
)
def list_readings(
    sensor_id: Optional[str] = Query(default=None, description="Filter by sensor ID"),
) -> List[ProcessedReading]:
    service = get_sensor_service()
    return service.get_readings(sensor_id)


@router.get(
    "/health",
    summary="Health check",
    description="Returns service health status and basic stats.",
)
def health_check() -> Dict:
    service = get_sensor_service()
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "readings_stored": service.reading_count(),
    }
