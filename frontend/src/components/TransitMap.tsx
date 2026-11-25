import { divIcon } from 'leaflet'
import { MapContainer, Marker, Popup, TileLayer } from 'react-leaflet'
import type { Vehicle } from '../api'
import 'leaflet/dist/leaflet.css'

function routeIcon(routeNumber: string | null) {
  const label = document.createElement('span')
  label.textContent = routeNumber ?? 'Bus'
  return divIcon({
    className: 'bus-marker',
    html: label,
    iconSize: [38, 28],
    popupAnchor: [0, -14],
  })
}

export default function TransitMap({ vehicles }: { vehicles: Vehicle[] }) {
  return (
    <MapContainer className="transit-map" center={[49.23, -122.99]} zoom={11}>
      <TileLayer
        url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        maxZoom={19}
      />
      {vehicles.map(vehicle => (
        <Marker
          key={vehicle.vehicle_id}
          position={[vehicle.latitude, vehicle.longitude]}
          icon={routeIcon(vehicle.route_number)}
          title={`Bus ${vehicle.vehicle_id}`}
        >
          <Popup className="bus-popup">
            <h2>{vehicle.route_number ? `Route ${vehicle.route_number}` : 'Bus details'}</h2>
            <dl>
              <dt>Vehicle ID</dt>
              <dd>{vehicle.vehicle_id}</dd>
              {vehicle.route_name && (
                <>
                  <dt>Route name</dt>
                  <dd>{vehicle.route_name}</dd>
                </>
              )}
              {vehicle.destination && (
                <>
                  <dt>Destination</dt>
                  <dd>{vehicle.destination}</dd>
                </>
              )}
              {vehicle.updated_at && (
                <>
                  <dt>Last updated</dt>
                  <dd>
                    <time dateTime={vehicle.updated_at}>
                      {new Date(vehicle.updated_at).toLocaleString('en-CA', {
                        timeZone: 'America/Vancouver',
                        timeZoneName: 'short',
                      })}
                    </time>
                  </dd>
                </>
              )}
            </dl>
          </Popup>
        </Marker>
      ))}
    </MapContainer>
  )
}
