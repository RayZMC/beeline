import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException

from models import Route, VehicleResponse
from transit import VehicleFeed, scheduled_bus_routes

load_dotenv(Path(__file__).with_name(".env"))
# HTTP client request logs can include the API key in the URL
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
app = FastAPI(title="Beeline API")
vehicle_feed = VehicleFeed()


@app.get("/api/health")
def get_health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/routes", summary="List bus routes from the bundled schedule")
def get_routes() -> list[Route]:
    return scheduled_bus_routes()


@app.get("/api/vehicles")
def get_vehicles() -> VehicleResponse:
    snapshot = vehicle_feed.get(os.getenv("TRANSLINK_API_KEY", "").strip())
    if snapshot is None:
        raise HTTPException(status_code=503, detail="TransLink vehicle positions are unavailable")
    return snapshot
