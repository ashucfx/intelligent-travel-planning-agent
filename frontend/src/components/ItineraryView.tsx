import { CalendarDays, Clock3, MapPin, ExternalLink, BadgeDollarSign, AlertTriangle } from 'lucide-react'
import { format, parseISO } from 'date-fns'
import type { Itinerary } from '../types/api'

export function ItineraryView({ itinerary }: { itinerary: Itinerary }) {
  const sources = new Set(itinerary.research_source_urls)
  for (const day of itinerary.days) for (const activity of day.activities) for (const source of activity.source_urls) sources.add(source)
  const estimatedCosts = itinerary.days.flatMap((day) => day.activities.flatMap((activity) => activity.estimated_cost ? [activity.estimated_cost] : []))
  return <div className="itinerary-content">
    <section className="overview-card">
      <div className="overview-label"><CalendarDays size={16} /> Your trip at a glance</div>
      <p>{itinerary.overview}</p>
      <div className="trip-dates">{itinerary.days.length} days of planning · Generated {format(parseISO(itinerary.generated_at), 'MMM d, yyyy')}</div>
    </section>
    <div className="day-list">
      {itinerary.days.map((day, index) => <section className="day-card" key={day.date}>
        <div className="day-heading"><span className="day-index">{String(index + 1).padStart(2, '0')}</span><div><span className="eyebrow">Day {index + 1}</span><h2>{format(parseISO(day.date), 'EEEE, MMMM d')}</h2></div></div>
        <div className="activity-list">
          {day.activities.map((activity, activityIndex) => <article className="activity" key={`${activity.name}-${activityIndex}`}>
            <div className="activity-time"><Clock3 size={14} /> {activity.time_window}</div>
            <div className="activity-main"><h3>{activity.name}</h3><p className="activity-location"><MapPin size={14} /> {activity.location}</p><p>{activity.description}</p>
              <p className="activity-rationale">Suggested because: {activity.recommendation_rationale}</p>
              {activity.estimated_cost && <div className="cost-tag"><BadgeDollarSign size={15} /> Estimated {activity.estimated_cost.minimum}–{activity.estimated_cost.maximum} {activity.estimated_cost.currency}<span>· {activity.estimated_cost.basis}</span></div>}
              {!!activity.source_urls.length && <div className="activity-sources">{activity.source_urls.map((source) => <a href={source} target="_blank" rel="noreferrer" key={source}>Source <ExternalLink size={12} /></a>)}</div>}
            </div>
          </article>)}
        </div>
        {day.practical_warnings.map((warning) => <div className="inline-warning" key={warning}><AlertTriangle size={15} />{warning}</div>)}
      </section>)}
    </div>
    {estimatedCosts.length > 0 && <section className="cost-summary"><div><span className="eyebrow">Sourced cost ranges</span><h3>{estimatedCosts.length} activities include estimates</h3><p>Ranges are listed with each activity. They may use different cost bases, and accommodation or transport may be excluded, so no combined trip total is shown.</p></div></section>}
    {(itinerary.practical_warnings.length > 0 || itinerary.assumptions.length > 0) && <section className="notes-grid">
      {itinerary.practical_warnings.length > 0 && <div className="note-card warning-note"><h3>Practical notes</h3><ul>{itinerary.practical_warnings.map((item) => <li key={item}>{item}</li>)}</ul></div>}
      {itinerary.assumptions.length > 0 && <div className="note-card"><h3>Assumptions</h3><ul>{itinerary.assumptions.map((item) => <li key={item}>{item}</li>)}</ul></div>}
    </section>}
    <section className="sources-card"><div><span className="eyebrow">Research</span><h3>Sources used</h3><p>Retrieved information is linked below. Recommendations are suggestions, not confirmed availability or prices.</p></div>
      {sources.size ? <ul>{[...sources].map((source) => <li key={source}><a href={source} target="_blank" rel="noreferrer">{new URL(source).hostname}<ExternalLink size={13} /></a></li>)}</ul> : <p>No source URLs were returned by destination research.</p>}
    </section>
  </div>
}
