import logging

from fastapi import FastAPI

from app.api.routes import router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)

app = FastAPI(
    title="IoT Sensor Ingestor",
    description=(
        "REST API for DigitalOcean's Smart City initiative. "
        "Ingests IoT temperature/humidity data, converts units, "
        "flags high-temperature alerts, and stores processed readings."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.include_router(router)
