from datetime import datetime
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, Field


class SensorType(str, Enum):
    TEMPERATURE = "temperature"
    HUMIDITY = "humidity"


class TemperatureUnit(str, Enum):
    CELSIUS = "celsius"
    FAHRENHEIT = "fahrenheit"


class SensorReading(BaseModel):
    """Incoming sensor payload — matches the IoT device contract."""

    sensor_id: str = Field(..., examples=["NYC-001"])
    type: SensorType
    value: float = Field(..., examples=[32.5])
    unit: TemperatureUnit = Field(..., examples=["celsius"])
    timestamp: datetime = Field(..., examples=["2024-05-20T10:00:00Z"])


class ProcessedReading(BaseModel):
    """Internal representation after business-logic processing."""

    id: str = Field(default_factory=lambda: uuid4().hex)
    sensor_id: str
    type: SensorType
    original_value: float
    processed_value: float
    unit: TemperatureUnit = TemperatureUnit.FAHRENHEIT
    high_temp_alert: bool = False
    timestamp: datetime
    ingested_at: datetime = Field(default_factory=datetime.utcnow)
