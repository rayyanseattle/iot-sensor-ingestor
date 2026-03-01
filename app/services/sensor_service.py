from __future__ import annotations

import logging

from app.models.sensor import (
    ProcessedReading,
    SensorReading,
    TemperatureUnit,
)
from app.repository.sensor_repository import SensorRepository

logger = logging.getLogger(__name__)

HIGH_TEMP_THRESHOLD_F = 100.0


def celsius_to_fahrenheit(c: float) -> float:
    return round(c * 9 / 5 + 32, 2)


class SensorService:
    def __init__(self, repo: SensorRepository) -> None:
        self._repo = repo

    def ingest(self, reading: SensorReading) -> ProcessedReading:
        value_f = reading.value
        if reading.unit == TemperatureUnit.CELSIUS:
            value_f = celsius_to_fahrenheit(reading.value)
            logger.info(
                "Converted %.2f°C -> %.2f°F for sensor %s",
                reading.value,
                value_f,
                reading.sensor_id,
            )

        alert = value_f > HIGH_TEMP_THRESHOLD_F
        if alert:
            logger.warning(
                "High Temperature Alert: sensor %s reported %.2f°F at %s",
                reading.sensor_id,
                value_f,
                reading.timestamp.isoformat(),
            )

        processed = ProcessedReading(
            sensor_id=reading.sensor_id,
            type=reading.type,
            original_value=reading.value,
            processed_value=value_f,
            high_temp_alert=alert,
            timestamp=reading.timestamp,
        )
        return self._repo.save(processed)

    def get_readings(self, sensor_id: str | None = None) -> list[ProcessedReading]:
        if sensor_id:
            return self._repo.get_by_sensor_id(sensor_id)
        return self._repo.get_all()

    def reading_count(self) -> int:
        return self._repo.count()
