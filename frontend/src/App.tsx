import { useEffect, useState } from 'react'
import { fetchVehicles, type VehicleResponse } from './api'
import Header from './components/Header'
import RouteFilter from './components/RouteFilter'
import TransitMap from './components/TransitMap'
import './index.css'

const REFRESH_INTERVAL_MS = 30_000
const updateTimeFormat = new Intl.DateTimeFormat('en-CA', {
  timeZone: 'America/Vancouver',
  month: 'short',
  day: 'numeric',
  hour: 'numeric',
  minute: '2-digit',
  second: '2-digit',
  timeZoneName: 'short',
})

export default function App() {
  const [data, setData] = useState<VehicleResponse | null>(null)
  const [hasError, setHasError] = useState(false)
  const [selectedRoute, setSelectedRoute] = useState('')

  useEffect(() => {
    const controller = new AbortController()
    let nextRefresh: number | undefined

    async function refresh() {
      try {
        const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(20_000)])
        const snapshot = await fetchVehicles(signal)
        if (controller.signal.aborted) return
        setData(snapshot)
        setHasError(false)
      } catch {
        if (!controller.signal.aborted) setHasError(true)
      }

      if (!controller.signal.aborted) {
        nextRefresh = window.setTimeout(refresh, REFRESH_INTERVAL_MS)
      }
    }

    void refresh()
    return () => {
      controller.abort()
      window.clearTimeout(nextRefresh)
    }
  }, [])

  let status = 'Loading buses…'
  if (data?.source === 'demo') {
    status = hasError ? 'Demo data · Refresh failed' : 'Demo data'
  } else if (data && (hasError || data.source === 'stale')) {
    status = 'Stale · Last reported positions'
  } else if (data?.source === 'live') {
    status = 'Live · TransLink'
  } else if (hasError) {
    status = 'Bus data unavailable · Retrying automatically'
  }

  const vehicles = data?.vehicles ?? []
  const visibleVehicles = selectedRoute
    ? vehicles.filter(vehicle => vehicle.route_number === selectedRoute)
    : vehicles

  return (
    <div className="app">
      <Header />
      <div className="map-toolbar px-4 py-2 sm:px-6">
        <RouteFilter vehicles={vehicles} selectedRoute={selectedRoute} onChange={setSelectedRoute} />
        <p className="map-status" role="status">
          {status}
          {data && <span> · {visibleVehicles.length} {visibleVehicles.length === 1 ? 'bus' : 'buses'}</span>}
          {data?.updated_at && (
            <span> · Updated <time dateTime={data.updated_at}>{updateTimeFormat.format(new Date(data.updated_at))}</time></span>
          )}
        </p>
      </div>
      <main className="map-panel" aria-label="Interactive map of Metro Vancouver">
        <TransitMap vehicles={visibleVehicles} />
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
