from datetime import datetime, timezone

import pytest

from app.models.sensor import SensorReading, SensorType, TemperatureUnit
from app.repository.sensor_repository import InMemorySensorRepository
from app.services.sensor_service import SensorService, celsius_to_fahrenheit


@pytest.fixture
def service():
    repo = InMemorySensorRepository()
    return SensorService(repo)


def _make_reading(**overrides) -> SensorReading:
    defaults = {
        "sensor_id": "NYC-001",
        "type": SensorType.TEMPERATURE,
        "value": 32.5,
        "unit": TemperatureUnit.CELSIUS,
        "timestamp": datetime(2024, 5, 20, 10, 0, 0, tzinfo=timezone.utc),
    }
    defaults.update(overrides)
    return SensorReading(**defaults)


class TestCelsiusToFahrenheit:
    def test_freezing_point(self):
        assert celsius_to_fahrenheit(0) == 32.0

    def test_boiling_point(self):
        assert celsius_to_fahrenheit(100) == 212.0

    def test_body_temp(self):
        assert celsius_to_fahrenheit(37) == 98.6


class TestSensorService:
    def test_ingest_converts_celsius(self, service: SensorService):
        result = service.ingest(_make_reading(value=32.5, unit=TemperatureUnit.CELSIUS))
        assert result.processed_value == 90.5
        assert result.unit == TemperatureUnit.FAHRENHEIT

    def test_ingest_preserves_fahrenheit(self, service: SensorService):
        result = service.ingest(
            _make_reading(value=90.5, unit=TemperatureUnit.FAHRENHEIT)
        )
        assert result.processed_value == 90.5

    def test_high_temp_alert_triggered(self, service: SensorService):
        result = service.ingest(_make_reading(value=40.0, unit=TemperatureUnit.CELSIUS))
        assert result.processed_value == 104.0
        assert result.high_temp_alert is True

    def test_no_alert_below_threshold(self, service: SensorService):
        result = service.ingest(_make_reading(value=20.0, unit=TemperatureUnit.CELSIUS))
        assert result.processed_value == 68.0
        assert result.high_temp_alert is False

    def test_count_after_multiple_ingests(self, service: SensorService):
        service.ingest(_make_reading(sensor_id="A"))
        service.ingest(_make_reading(sensor_id="B"))
        assert service.reading_count() == 2

    def test_get_readings_filtered(self, service: SensorService):
        service.ingest(_make_reading(sensor_id="A"))
        service.ingest(_make_reading(sensor_id="B"))
        service.ingest(_make_reading(sensor_id="A"))
        assert len(service.get_readings("A")) == 2
        assert len(service.get_readings("B")) == 1
