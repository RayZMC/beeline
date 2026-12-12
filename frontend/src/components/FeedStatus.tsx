import type { VehicleResponse } from '../api'

const updateTimeFormat = new Intl.DateTimeFormat('en-CA', {
  timeZone: 'America/Vancouver',
  month: 'short',
  day: 'numeric',
  hour: 'numeric',
  minute: '2-digit',
  second: '2-digit',
  timeZoneName: 'short',
})

const labels = {
  live: 'Live · TransLink',
  demo: 'Demo data',
  stale: 'Stale positions',
  loading: 'Loading buses…',
  unavailable: 'Bus data unavailable',
}

interface FeedStatusProps {
  data: VehicleResponse | null
  hasError: boolean
  busCount: number
}

export default function FeedStatus({ data, hasError, busCount }: FeedStatusProps) {
  let state: keyof typeof labels = data?.source ?? 'loading'
  if (hasError && !data) state = 'unavailable'
  if (hasError && state === 'live') state = 'stale'

  return (
    <p className="map-status" role="status">
      <strong className="feed-label" data-state={state}>{labels[state]}</strong>
      {hasError && <span>Retrying automatically</span>}
      {data && <span>{busCount} {busCount === 1 ? 'bus' : 'buses'}</span>}
      {data?.updated_at && (
        <span>Updated <time dateTime={data.updated_at}>{updateTimeFormat.format(new Date(data.updated_at))}</time></span>
      )}
    </p>
  )
}
