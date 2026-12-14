import { ArrowRight, CalendarDays, CheckCircle2, Compass, MapPin, Search, ShieldCheck } from 'lucide-react'
import { Link } from 'react-router-dom'
import { useQueries } from '@tanstack/react-query'
import { api } from '../services/apiClient'

const capabilities = [
  { icon: Search, title: 'Destination research', text: 'Find useful destination information with links to the sources behind it.' },
  { icon: CalendarDays, title: 'A plan shaped around you', text: 'Organize suggestions around your dates, pace, interests, and constraints.' },
  { icon: ShieldCheck, title: 'Review before you decide', text: 'Check the itinerary and its assumptions before approving or emailing it.' },
]

export function Home() {
  let tripIds: string[] = []
  try {
    const saved: unknown = JSON.parse(localStorage.getItem('waypoint.tripIds') ?? '[]')
    if (Array.isArray(saved)) tripIds = saved.filter((value): value is string => typeof value === 'string').slice(0, 3)
  } catch { /* Ignore invalid local browser history data. */ }
  const recent = useQueries({ queries: tripIds.map((id) => ({ queryKey: ['trip', id], queryFn: () => api.getTrip(id), retry: false })) })
  const savedTrips = recent.flatMap((query) => query.data ? [query.data] : [])
  return <div className="home-page page-wrap">
    <section className="hero">
      <div className="hero-copy"><div className="hero-kicker"><span className="kicker-dot" /> A more considered way to travel</div>
        <h1>Good trips start<br />with <em>good context.</em></h1>
        <p>Build a thoughtful travel plan grounded in destination research and shaped around the way you like to explore.</p>
        <div className="hero-actions"><Link className="button button-primary button-large" to="/plan">Start planning <ArrowRight size={18} /></Link><span>Planning only · No booking required</span></div>
      </div>
      <div className="hero-visual" aria-label="Illustration of a travel destination">
        <div className="visual-sun" /><div className="visual-hill hill-back" /><div className="visual-hill hill-front" />
        <div className="visual-city"><span /><span /><span /><span /><span /></div>
        <div className="visual-pin"><MapPin size={17} fill="currentColor" /><span>Somewhere worth going</span></div>
        <div className="visual-caption"><Compass size={15} /> FOLLOW YOUR CURIOSITY</div>
      </div>
    </section>
    <div className="promise-strip"><span><CheckCircle2 size={16} /> Research-linked suggestions</span><span><CheckCircle2 size={16} /> Your preferences, your pace</span><span><CheckCircle2 size={16} /> You approve before sharing</span></div>
    <section className="capabilities"><div className="section-intro"><span className="eyebrow">From first idea to clear plan</span><h2>Travel planning, with the<br />details thought through.</h2></div>
      <div className="capability-grid">{capabilities.map(({ icon: Icon, title, text }, index) => <article className="capability-card" key={title}><div className="capability-icon"><Icon size={20} /></div><span className="capability-number">0{index + 1}</span><h3>{title}</h3><p>{text}</p></article>)}</div>
    </section>
    {savedTrips.length > 0 && <section className="recent-trips"><div className="recent-heading"><div><span className="eyebrow">Pick up where you left off</span><h2>Recent trips</h2></div><Link className="text-link" to="/history">See all <ArrowRight size={15} /></Link></div><div className="recent-grid">{savedTrips.map((trip) => <Link className="recent-card" to={`/trips/${trip.trip_id}/${trip.itinerary ? 'itinerary' : 'progress'}`} key={trip.trip_id}><span className="eyebrow">{trip.status.replaceAll('_', ' ')}</span><h3>{trip.request.destination}</h3><p>{trip.request.start_date} — {trip.request.end_date}</p></Link>)}</div></section>}
    <section className="booking-note"><div className="booking-symbol"><Compass size={22} /></div><div><h3>A planner, not a booking engine.</h3><p>Waypoints are suggestions for you to explore. Prices, opening times, availability, transport and reservations must be confirmed directly with providers.</p></div></section>
  </div>
}
