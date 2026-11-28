from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class Route(BaseModel):
    route_id: str
    route_number: str | None
    route_name: str | None


class Vehicle(BaseModel):
    vehicle_id: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    route_number: str | None = None
    route_name: str | None = None
    destination: str | None = None
    updated_at: datetime | None = None


class VehicleResponse(BaseModel):
    source: Literal["demo", "live", "stale"]
    updated_at: datetime | None = None
    vehicles: list[Vehicle]
