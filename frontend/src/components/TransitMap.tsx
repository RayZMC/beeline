import { divIcon } from 'leaflet'
import { MapContainer, Marker, TileLayer } from 'react-leaflet'
import type { Vehicle } from '../api'
import 'leaflet/dist/leaflet.css'

function routeIcon(routeNumber: string | null) {
  const label = document.createElement('span')
  label.textContent = routeNumber ?? 'Bus'
  return divIcon({ className: 'bus-marker', html: label, iconSize: [38, 28] })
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
          keyboard={false}
          interactive={false}
        />
      ))}
    </MapContainer>
  )
}
