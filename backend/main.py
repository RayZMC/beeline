from fastapi import FastAPI

from demo import DEMO_VEHICLES
from models import VehicleResponse

app = FastAPI(title="Beeline API")


@app.get("/api/health")
def get_health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/vehicles")
def get_vehicles() -> VehicleResponse:
    return VehicleResponse(source="demo", vehicles=DEMO_VEHICLES)
