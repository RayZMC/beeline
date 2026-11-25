import { useEffect, useState } from 'react'
import { fetchVehicles, type VehicleResponse } from './api'
import Header from './components/Header'
import TransitMap from './components/TransitMap'
import './index.css'

export default function App() {
  const [data, setData] = useState<VehicleResponse | null>(null)
  const [hasError, setHasError] = useState(false)

  useEffect(() => {
    const controller = new AbortController()
    fetchVehicles(controller.signal)
      .then(setData)
      .catch(() => {
        if (!controller.signal.aborted) setHasError(true)
      })
    return () => controller.abort()
  }, [])

  let status = 'Loading buses…'
  if (hasError) {
    status = 'Bus data unavailable. Reload to retry.'
  } else if (data?.source === 'demo') {
    status = data.vehicles.length ? 'Demo buses' : 'Demo data · No buses available'
  }

  return (
    <div className="app">
      <Header />
      <main className="map-panel" aria-label="Interactive map of Metro Vancouver">
        <TransitMap vehicles={data?.vehicles ?? []} />
        <p className="map-status" role="status">{status}</p>
      </main>
      <footer className="project-credit px-4 py-2 sm:px-6">
        Beeline is an independent project unaffiliated with TransLink.
      </footer>
    </div>
  )
}
