import type { Vehicle } from '../api'

interface RouteFilterProps {
  vehicles: Vehicle[]
  selectedRoute: string
  onChange: (route: string) => void
}

export default function RouteFilter({ vehicles, selectedRoute, onChange }: RouteFilterProps) {
  const numbers = new Set<string>()
  for (const vehicle of vehicles) {
    if (vehicle.route_number) numbers.add(vehicle.route_number)
  }
  if (selectedRoute) numbers.add(selectedRoute)
  const routes = Array.from(numbers).sort((a, b) => a.localeCompare(b, 'en', { numeric: true }))

  return (
    <div className="route-filter">
      <label htmlFor="route-number">Route</label>
      <select
        id="route-number"
        value={selectedRoute}
        disabled={routes.length === 0}
        onChange={event => onChange(event.target.value)}
      >
        <option value="">All routes</option>
        {routes.map(route => <option key={route} value={route}>{route}</option>)}
      </select>
      {selectedRoute && <button type="button" onClick={() => onChange('')}>Clear filter</button>}
    </div>
  )
}
