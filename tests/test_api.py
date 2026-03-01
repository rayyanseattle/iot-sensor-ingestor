from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

VALID_PAYLOAD = {
    "sensor_id": "NYC-001",
    "type": "temperature",
    "value": 32.5,
    "unit": "celsius",
    "timestamp": "2024-05-20T10:00:00Z",
}


class TestIngestEndpoint:
    def test_valid_reading_returns_201(self):
        resp = client.post("/ingest", json=VALID_PAYLOAD)
        assert resp.status_code == 201
        body = resp.json()
        assert body["sensor_id"] == "NYC-001"
        assert body["processed_value"] == 90.5
        assert body["unit"] == "fahrenheit"

    def test_missing_field_returns_422(self):
        bad = {k: v for k, v in VALID_PAYLOAD.items() if k != "sensor_id"}
        resp = client.post("/ingest", json=bad)
        assert resp.status_code == 422

    def test_invalid_type_returns_422(self):
        bad = {**VALID_PAYLOAD, "type": "pressure"}
        resp = client.post("/ingest", json=bad)
        assert resp.status_code == 422


class TestHealthEndpoint:
    def test_health_returns_200(self):
        resp = client.get("/health")
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "healthy"
        assert "readings_stored" in body


class TestReadingsEndpoint:
    def test_list_readings(self):
        resp = client.get("/readings")
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)
