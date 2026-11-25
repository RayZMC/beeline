from datetime import UTC, datetime

from google.protobuf.message import DecodeError
from google.transit import gtfs_realtime_pb2

from models import Vehicle


def decode_vehicle_positions(content: bytes) -> list[Vehicle]:
    feed = gtfs_realtime_pb2.FeedMessage()
    try:
        feed.ParseFromString(content)
    except DecodeError as error:
        raise ValueError("Invalid GTFS-Realtime feed") from error

    if not feed.header.gtfs_realtime_version:
        raise ValueError("Missing GTFS-Realtime feed header")
    if feed.header.incrementality == gtfs_realtime_pb2.FeedHeader.DIFFERENTIAL:
        raise ValueError("Expected a full vehicle snapshot")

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
            updated_at=updated_at,
        ))
    return vehicles
