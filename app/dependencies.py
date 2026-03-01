"""
Singleton wiring — keeps the repo & service alive for the app's lifetime.
Swap InMemorySensorRepository for a real implementation when ready.
"""

from app.repository.sensor_repository import InMemorySensorRepository, SensorRepository
from app.services.sensor_service import SensorService

_repo: SensorRepository = InMemorySensorRepository()
_service: SensorService = SensorService(_repo)


def get_sensor_service() -> SensorService:
    return _service
