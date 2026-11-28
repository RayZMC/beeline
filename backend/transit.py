import csv
from datetime import UTC, datetime, timedelta
from pathlib import Path
from time import monotonic
from threading import Lock

import httpx
from google.protobuf.message import DecodeError
from google.transit import gtfs_realtime_pb2

from demo import DEMO_VEHICLES
from models import Route, Vehicle, VehicleResponse


def load_routes():
    with Path(__file__).with_name("routes.txt").open(encoding="utf-8-sig", newline="") as file:
        return {row["route_id"]: row for row in csv.DictReader(file)}


ROUTES_BY_ID = load_routes()
BUS_ROUTE_TYPES = {"3", "11"}


def public_route_number(short_name: str) -> str | None:
    if short_name.isdecimal():
        return str(int(short_name))
    return short_name or None


def scheduled_bus_routes() -> list[Route]:
    routes = []
    for route_id, row in ROUTES_BY_ID.items():
        if row["route_type"] in BUS_ROUTE_TYPES:
            routes.append(Route(
                route_id=route_id,
                route_number=public_route_number(row["route_short_name"]),
                route_name=row["route_long_name"] or None,
            ))
    return routes


def parse_feed(content: bytes):
    feed = gtfs_realtime_pb2.FeedMessage()
    try:
        feed.ParseFromString(content)
    except DecodeError as error:
        raise ValueError("Invalid GTFS-Realtime feed") from error

    if not feed.header.gtfs_realtime_version:
        raise ValueError("Missing GTFS-Realtime feed header")
    if feed.header.incrementality == gtfs_realtime_pb2.FeedHeader.DIFFERENTIAL:
        raise ValueError("Expected a full vehicle snapshot")
    return feed


def vehicles_from_feed(feed) -> list[Vehicle]:
    vehicles = []
    for entity in feed.entity:
        if entity.is_deleted or not entity.HasField("vehicle"):
            continue
        record = entity.vehicle
        vehicle_id = record.vehicle.id.strip()
        position = record.position
        # Protobuf returns zero for absent numeric fields
        if not vehicle_id or not position.HasField("latitude") or not position.HasField("longitude"):
            continue
        if not (-90 <= position.latitude <= 90 and -180 <= position.longitude <= 180):
            continue

        route = ROUTES_BY_ID.get(record.trip.route_id, {})
        if route and route["route_type"] not in BUS_ROUTE_TYPES:
            continue

        updated_at = None
        if record.HasField("timestamp"):
            try:
                updated_at = datetime.fromtimestamp(record.timestamp, tz=UTC)
            except (OverflowError, OSError, ValueError):
                # Keep the position when the timestamp is outside the supported range
                pass

        vehicles.append(Vehicle(
            vehicle_id=vehicle_id,
            latitude=position.latitude,
            longitude=position.longitude,
            route_number=public_route_number(route.get("route_short_name", "")),
            route_name=route.get("route_long_name") or None,
            updated_at=updated_at,
        ))
    return vehicles


def decode_vehicle_positions(content: bytes) -> list[Vehicle]:
    return vehicles_from_feed(parse_feed(content))


POSITION_URL = "https://gtfsapi.translink.ca/v3/gtfsposition"
CACHE_SECONDS = 120


def fetch_positions(api_key: str) -> VehicleResponse:
    response = httpx.get(POSITION_URL, params={"apikey": api_key}, timeout=10)
    response.raise_for_status()
    feed = parse_feed(response.content)
    vehicles = vehicles_from_feed(feed)
    received_at = datetime.now(UTC)
    observed_at = max((bus.updated_at for bus in vehicles if bus.updated_at), default=None)
    if feed.header.HasField("timestamp"):
        observed_at = datetime.fromtimestamp(feed.header.timestamp, tz=UTC)
    is_old = observed_at is not None and received_at - observed_at > timedelta(minutes=5)
    return VehicleResponse(
        source="stale" if is_old else "live", updated_at=received_at, vehicles=vehicles
    )


class VehicleFeed:
    def __init__(self):
        self.cached: VehicleResponse | None = None
        self.next_attempt = 0.0
        self.lock = Lock()

    def get(self, api_key: str) -> VehicleResponse | None:
        if not api_key:
            return VehicleResponse(source="demo", vehicles=DEMO_VEHICLES)

        # Only one request can refresh the shared feed at a time
        with self.lock:
            if monotonic() >= self.next_attempt:
                self.next_attempt = monotonic() + CACHE_SECONDS
                try:
                    self.cached = fetch_positions(api_key)
                except (httpx.HTTPError, ValueError, OverflowError, OSError) as error:
                    if self.cached and self.cached.source != "demo":
                        self.cached = self.cached.model_copy(update={"source": "stale"})
                    elif isinstance(error, httpx.HTTPStatusError) and error.response.status_code in (401, 403):
                        self.cached = VehicleResponse(source="demo", vehicles=DEMO_VEHICLES)
                    else:
                        self.cached = None
            return self.cached
