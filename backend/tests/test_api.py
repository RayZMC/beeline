from fastapi.testclient import TestClient

from main import app


def test_health_endpoint_returns_ok():
    with TestClient(app) as client:
        response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_vehicles_endpoint_returns_labelled_demo_positions():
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
