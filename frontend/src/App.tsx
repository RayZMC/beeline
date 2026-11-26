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
  } else if (data?.source === 'live') {
    status = data.vehicles.length ? 'Live · TransLink' : 'Live · No positions reported'
  } else if (data?.source === 'stale') {
    status = 'Stale · Last reported positions'
  }

  return (
    <div className="app">
      <Header />
      <main className="map-panel" aria-label="Interactive map of Metro Vancouver">
        <TransitMap vehicles={data?.vehicles ?? []} />
        <p className="map-status" role="status">{status}</p>
      </main>
      <footer className="project-credit px-4 py-2 sm:px-6">
        {data && data.source !== 'demo' && (
          <div>
            Some of the data used in this product or service is provided by permission of TransLink.
            Route and arrival data used in this product or service is provided by permission of TransLink.
            TransLink assumes no responsibility for the accuracy or currency of the Data used in this product or service.
          </div>
        )}
        Beeline is an independent project unaffiliated with TransLink.
      </footer>
    </div>
  )
}
