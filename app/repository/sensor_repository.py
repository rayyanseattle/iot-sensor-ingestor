"""
Repository layer — abstracts storage so we can swap the in-memory list
for a real database later without touching business logic.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from app.models.sensor import ProcessedReading


class SensorRepository(ABC):
    @abstractmethod
    def save(self, reading: ProcessedReading) -> ProcessedReading: ...

    @abstractmethod
    def get_all(self) -> list[ProcessedReading]: ...

    @abstractmethod
    def get_by_sensor_id(self, sensor_id: str) -> list[ProcessedReading]: ...

    @abstractmethod
    def count(self) -> int: ...


class InMemorySensorRepository(SensorRepository):
    """Fake DB backed by a plain Python list — easy to swap for Postgres/Mongo."""

    def __init__(self) -> None:
        self._store: list[ProcessedReading] = []

    def save(self, reading: ProcessedReading) -> ProcessedReading:
        self._store.append(reading)
        return reading

    def get_all(self) -> list[ProcessedReading]:
        return list(self._store)

    def get_by_sensor_id(self, sensor_id: str) -> list[ProcessedReading]:
        return [r for r in self._store if r.sensor_id == sensor_id]

    def count(self) -> int:
        return len(self._store)
