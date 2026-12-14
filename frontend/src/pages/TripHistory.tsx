import { useQueries } from '@tanstack/react-query'
import { ArrowRight, Clock3, MapPin } from 'lucide-react'
import { Link } from 'react-router-dom'
import { api, ApiError } from '../services/apiClient'
import { PageHeading } from '../components/Ui'

export function TripHistory() {
  let tripIds: string[] = []
  try {
    const stored: unknown = JSON.parse(localStorage.getItem('waypoint.tripIds') ?? '[]')
    if (Array.isArray(stored)) tripIds = stored.filter((id): id is string => typeof id === 'string')
  } catch { /* Ignore an invalid local browser history value. */ }
  const trips = useQueries({ queries: tripIds.map((id) => ({ queryKey: ['trip', id], queryFn: () => api.getTrip(id), retry: false })) })
  const loaded = trips.flatMap((query) => query.data ? [query.data] : [])
  return <div className="page-wrap history-page">
    <PageHeading eyebrow="Your workspace" title="My trips" detail="Trips you created in this browser. Records are retrieved from the planning service." />
    {loaded.length ? <div className="history-list">{loaded.map((trip) => <Link className="history-card" to={`/trips/${trip.trip_id}/${trip.itinerary ? 'itinerary' : 'progress'}`} key={trip.trip_id}><span className="history-icon"><MapPin size={18} /></span><div className="history-main"><h2>{trip.request.destination}</h2><p>{trip.request.origin} · {trip.request.start_date} — {trip.request.end_date}</p></div><span className={`status-pill status-${trip.status}`}>{trip.status.replaceAll('_', ' ')}</span><ArrowRight size={17} /></Link>)}</div> : <section className="empty-panel"><div className="empty-icon"><Clock3 size={23} /></div><h2>No saved trips in this browser</h2><p>Trips appear here after you create them. You can also reopen a trip with its trip ID in the URL.</p><Link className="button button-primary" to="/plan">Plan your first trip <ArrowRight size={16} /></Link></section>}
    {trips.some((query) => query.error instanceof ApiError) && <p className="muted history-note">Some saved trips could not be retrieved from the API.</p>}
  </div>
}
