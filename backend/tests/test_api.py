import httpx
from fastapi.testclient import TestClient
from google.transit import gtfs_realtime_pb2

import main
import transit
from main import app


def test_health_endpoint_returns_ok():
    with TestClient(app) as client:
        response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_routes_endpoint_lists_scheduled_bus_routes_without_a_key(monkeypatch):
    monkeypatch.delenv("TRANSLINK_API_KEY", raising=False)
    monkeypatch.setattr(transit, "ROUTES_BY_ID", {
        "bus": {"route_type": "3", "route_short_name": "023", "route_long_name": "Sample route"},
        "trolley": {"route_type": "11", "route_short_name": "R5", "route_long_name": ""},
        "rail": {"route_type": "2", "route_short_name": "", "route_long_name": "Sample rail"},
    })
    with TestClient(app) as client:
        response = client.get("/api/routes")

    assert response.status_code == 200
    assert response.json() == [
        {"route_id": "bus", "route_number": "23", "route_name": "Sample route"},
        {"route_id": "trolley", "route_number": "R5", "route_name": None},
    ]


def test_vehicles_endpoint_returns_labelled_demo_positions(monkeypatch):
    monkeypatch.delenv("TRANSLINK_API_KEY", raising=False)
    with TestClient(app) as client:
        response = client.get("/api/vehicles")

    assert response.status_code == 200
    data = response.json()
    assert data["source"] == "demo"
    assert data["updated_at"] is None
    vehicles = data["vehicles"]
    assert len(vehicles) == 3
    assert len({vehicle["vehicle_id"] for vehicle in vehicles}) == 3
    for vehicle in vehicles:
        assert vehicle["route_number"] in {"D1", "D2"}
        assert 49.0 < vehicle["latitude"] < 49.4
        assert -123.3 < vehicle["longitude"] < -122.5
        assert vehicle["updated_at"] is None


def test_live_snapshot_is_shared_and_preserved_after_timeout(monkeypatch):
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.header.gtfs_realtime_version = "2.0"
    bus = feed.entity.add(id="entry").vehicle
    bus.vehicle.id = "sample-bus"
    bus.position.latitude = 49.25
    bus.position.longitude = -123.1
    calls = []

    def mock_get(url, *, params, timeout):
        calls.append(url)
        assert params == {"apikey": "test-key"}
        if len(calls) > 1:
            raise httpx.ReadTimeout("Upstream timed out")
        return httpx.Response(200, content=feed.SerializeToString(), request=httpx.Request("GET", url))

    cache = transit.VehicleFeed()
    monkeypatch.setattr(main, "vehicle_feed", cache)
    monkeypatch.setenv("TRANSLINK_API_KEY", "test-key")
    monkeypatch.setattr(transit.httpx, "get", mock_get)
    with TestClient(app) as client:
        first = client.get("/api/vehicles").json()
        assert first["source"] == "live"
        assert first["vehicles"][0]["vehicle_id"] == "sample-bus"
        assert first["updated_at"]
        assert client.get("/api/vehicles").json() == first
        assert calls == [transit.POSITION_URL]

        cache.next_attempt = 0
        stale = client.get("/api/vehicles").json()
        assert stale == {**first, "source": "stale"}
        assert client.get("/api/vehicles").json() == stale
        assert len(calls) == 2


def test_failed_first_request_returns_safe_error_and_limits_retries(monkeypatch):
    calls = []

    def mock_get(url, *, params, timeout):
        calls.append(url)
        raise httpx.ConnectError("private upstream details")

    monkeypatch.setenv("TRANSLINK_API_KEY", "test-key")
    monkeypatch.setattr(main, "vehicle_feed", transit.VehicleFeed())
    monkeypatch.setattr(transit.httpx, "get", mock_get)
    with TestClient(app) as client:
        for _ in range(2):
            response = client.get("/api/vehicles")
            assert response.status_code == 503
            assert response.json() == {"detail": "TransLink vehicle positions are unavailable"}
    assert len(calls) == 1


def test_rejected_key_uses_labelled_demo_data(monkeypatch):
    def unauthorized(url, *, params, timeout):
        return httpx.Response(401, request=httpx.Request("GET", url))

    monkeypatch.setattr(transit.httpx, "get", unauthorized)
    snapshot = transit.VehicleFeed().get("rejected-test-key")
    assert snapshot.source == "demo"
    assert snapshot.updated_at is None
