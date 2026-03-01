# IoT Sensor Ingestor

REST API for a Smart City initiative — ingests IoT temperature and humidity data, converts units, flags high-temperature alerts, and stores processed readings.

## Architecture

```
app/
├── main.py                  # FastAPI application entry point
├── dependencies.py          # Dependency wiring (repo + service singletons)
├── models/
│   └── sensor.py            # Pydantic schemas (input + processed)
├── repository/
│   └── sensor_repository.py # Abstract repo + in-memory implementation
├── services/
│   └── sensor_service.py    # Business logic (conversion, alerting)
└── api/
    └── routes.py            # HTTP route handlers
```

**Design decisions:**
- **Repository Pattern** — storage is abstracted behind an interface so the in-memory list can be swapped for Postgres/Mongo without touching business logic.
- **Service Layer** — all conversion and alerting logic lives in `SensorService`, keeping routes thin.
- **Pydantic v2** — request validation, serialization, and OpenAPI schema generation.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn app.main:app --reload

# Run tests
pytest tests/ -v
```

## API Endpoints

| Method | Path        | Description                              |
|--------|-------------|------------------------------------------|
| POST   | `/ingest`   | Ingest a raw sensor reading              |
| GET    | `/readings` | List processed readings (filter by `sensor_id`) |
| GET    | `/health`   | Health check + stats                     |

### Interactive Docs

Once running, visit:
- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

### Example Request

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "sensor_id": "NYC-001",
    "type": "temperature",
    "value": 32.5,
    "unit": "celsius",
    "timestamp": "2024-05-20T10:00:00Z"
  }'
```

## Business Logic

1. If the unit is `celsius`, the value is converted to `fahrenheit` (internal storage standard).
2. If the processed value exceeds **100 °F**, a `High Temperature Alert` is logged.

## Running with Docker

```bash
docker build -t iot-sensor-ingestor .
docker run -p 8080:8080 iot-sensor-ingestor
```

## Deploy to DigitalOcean App Platform

### Prerequisites
1. Create a [DigitalOcean account](https://cloud.digitalocean.com/registrations/new).
2. Install the [doctl CLI](https://docs.digitalocean.com/reference/doctl/how-to/install/).
3. Push this repo to GitHub (DigitalOcean App Platform deploys from Git).

### Steps

1. **Authenticate doctl:**
   ```bash
   doctl auth init
   ```
   Paste your DigitalOcean API token when prompted (generate one at https://cloud.digitalocean.com/account/api/tokens).

2. **Push to GitHub:**
   ```bash
   git init && git add . && git commit -m "Initial commit"
   gh repo create iot-sensor-ingestor --public --source=. --push
   ```

3. **Create the app:**
   ```bash
   doctl apps create --spec .do/app.yaml
   ```

4. **Monitor deployment:**
   ```bash
   doctl apps list
   doctl apps logs <app-id>
   ```

Your app will be live at the URL shown in `doctl apps list` (e.g., `https://iot-sensor-ingestor-xxxxx.ondigitalocean.app`).
