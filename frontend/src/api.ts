export interface Vehicle {
  vehicle_id: string
  latitude: number
  longitude: number
  route_number: string | null
  route_name: string | null
  destination: string | null
  updated_at: string | null
}

export interface VehicleResponse {
  source: 'demo' | 'live' | 'stale'
  updated_at: string | null
  vehicles: Vehicle[]
}

export async function fetchVehicles(signal: AbortSignal): Promise<VehicleResponse> {
  const baseUrl = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '')
  const response = await fetch(`${baseUrl}/api/vehicles`, { signal })
  if (!response.ok) {
    throw new Error(`Vehicle request failed with HTTP ${response.status}`)
  }
  return response.json()
}
