from datetime import UTC, datetime

import httpx
import pytest
from google.transit import gtfs_realtime_pb2

import transit
from transit import decode_vehicle_positions, fetch_positions


def sample_feed():
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.header.gtfs_realtime_version = "2.0"
    bus = feed.entity.add(id="sample-entity").vehicle
    bus.vehicle.id = "sample-bus"
    bus.position.latitude = 49.25
    bus.position.longitude = -123.125
    bus.trip.route_id = "internal-route"
    return feed


def test_decodes_vehicle_identity_location_and_observation_time():
    feed = sample_feed()
    feed.entity[0].vehicle.timestamp = 1_700_000_000
    vehicles = decode_vehicle_positions(feed.SerializeToString())

    assert len(vehicles) == 1
    bus = vehicles[0]
    assert bus.vehicle_id == "sample-bus"
    assert (bus.latitude, bus.longitude) == (49.25, -123.125)
    assert bus.updated_at == datetime(2023, 11, 14, 22, 13, 20, tzinfo=UTC)
    assert bus.route_number is None


@pytest.mark.parametrize(
    ("short_name", "expected_number"), [("023", "23"), ("R5", "R5"), ("", None)]
)
def test_uses_public_route_fields_from_matching_schedule_row(monkeypatch, short_name, expected_number):
    route = {"route_short_name": short_name, "route_long_name": "Sample route", "route_type": "3"}
    monkeypatch.setattr(transit, "ROUTES_BY_ID", {"internal-route": route})
    bus = decode_vehicle_positions(sample_feed().SerializeToString())[0]
    assert bus.route_number == expected_number
    assert bus.route_name == "Sample route"
    assert bus.destination is None


def test_excludes_known_non_bus_routes(monkeypatch):
    monkeypatch.setattr(transit, "ROUTES_BY_ID", {"internal-route": {"route_type": "1"}})
    assert decode_vehicle_positions(sample_feed().SerializeToString()) == []


def test_skips_incomplete_and_out_of_range_positions_without_losing_valid_bus():
    feed = sample_feed()
    missing = feed.entity.add(id="missing").vehicle
    missing.vehicle.id = "bus-without-longitude"
    missing.position.latitude = 49.25
    invalid = feed.entity.add(id="invalid").vehicle
    invalid.CopyFrom(feed.entity[0].vehicle)
    invalid.vehicle.id = "bus-outside-range"
    invalid.position.longitude = 181

    # Partial serialization lets the test represent a broken upstream record
    vehicles = decode_vehicle_positions(feed.SerializePartialToString())

    assert [bus.vehicle_id for bus in vehicles] == ["sample-bus"]
    assert vehicles[0].updated_at is None


@pytest.mark.parametrize("content", [b"", b"invalid feed"])
def test_rejects_missing_header_or_malformed_bytes(content):
    with pytest.raises(ValueError):
        decode_vehicle_positions(content)


def test_accepts_empty_snapshot_but_rejects_differential_updates():
    feed = sample_feed()
    feed.ClearField("entity")
    assert decode_vehicle_positions(feed.SerializeToString()) == []

    feed.header.incrementality = gtfs_realtime_pb2.FeedHeader.DIFFERENTIAL
    with pytest.raises(ValueError, match="full vehicle snapshot"):
        decode_vehicle_positions(feed.SerializeToString())


def test_old_feed_is_stale_even_after_successful_download(monkeypatch):
    feed = sample_feed()
    feed.header.timestamp = 1_700_000_000

    def old_snapshot(url, *, params, timeout):
        return httpx.Response(200, content=feed.SerializeToString(), request=httpx.Request("GET", url))

    monkeypatch.setattr(httpx, "get", old_snapshot)
    snapshot = fetch_positions("test-key")
    assert snapshot.source == "stale"
    assert len(snapshot.vehicles) == 1
