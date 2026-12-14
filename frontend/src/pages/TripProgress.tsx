import { ArrowRight, ExternalLink, RotateCw } from 'lucide-react'
import { Link, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { api } from '../services/apiClient'
import { tripKey, useTrip, useTripStatus } from '../hooks/useTrips'
import { Alert, LoadingState, PageHeading, StatusTimeline } from '../components/Ui'

const workflowStageLabels: Record<string, string> = {
  queued: 'Request queued',
  validating_request: 'Validating trip details',
  planning_research: 'Preparing destination research',
  researching_destination: 'Researching destination sources',
  checking_research_sources: 'Checking research sources',
  generating_itinerary: 'Generating your itinerary',
  validating_itinerary: 'Checking itinerary constraints',
  revising_itinerary: 'Revising the itinerary',
  awaiting_approval: 'Ready for your review',
  approved: 'Itinerary approved',
  rejected: 'Itinerary declined',
  failed: 'Planning failed',
}

export function TripProgress() {
  const { tripId = '' } = useParams()
  const trip = useTrip(tripId)
  const status = useTripStatus(tripId)
  const researchQuery = useQuery({ queryKey: [...tripKey(tripId), 'research'], queryFn: () => api.getTrip(tripId), enabled: Boolean(tripId), refetchInterval: trip.data?.status === 'queued' || trip.data?.status === 'running' ? 2500 : false })
  if (trip.isLoading) return <main className="page-wrap"><LoadingState label="Loading trip status" /></main>
  if (trip.isError || !trip.data) return <main className="page-wrap"><PageHeading eyebrow="Trip status" title="We couldn't load this trip" /><Alert>{trip.error instanceof Error ? trip.error.message : 'Trip not found.'}</Alert><Link className="button button-secondary" to="/plan">Start a new trip</Link></main>
  const data = trip.data
  const workflowStage = status.data?.workflow_stage ?? data.workflow_stage
  const workflowStageLabel = workflowStageLabels[workflowStage] ?? workflowStage.replaceAll('_', ' ')
  const sourceUrls = researchQuery.data?.research ?? data.research ?? []
  return <div className="page-wrap progress-page">
    <PageHeading eyebrow="Your trip · Research" title={data.request.destination} detail={`${data.request.origin} to ${data.request.destination} · ${data.request.start_date} — ${data.request.end_date}`} />
    <div className="progress-layout">
      <section className="progress-main card">
        <div className="card-header"><div><span className="eyebrow">Current workflow step</span><h2>{workflowStageLabel}</h2></div><span className={`status-pill status-${data.status}`}>{data.status.replaceAll('_', ' ')}</span></div>
        <StatusTimeline status={status.data?.status ?? data.status} />
        {(data.status === 'queued' || data.status === 'running') && <div className="progress-wait"><RotateCw className="spin" size={16} /> {workflowStageLabel}. This step updates as the backend workflow advances.</div>}
        {data.status === 'failed' && <Alert>{data.error ?? 'The planning workflow could not be completed.'}</Alert>}
        {data.status === 'awaiting_approval' && <div className="ready-banner"><div><strong>Your itinerary is ready to review.</strong><p>Research and itinerary generation have completed.</p></div><Link className="button button-primary" to={`/trips/${tripId}/itinerary`}>Open itinerary <ArrowRight size={16} /></Link></div>}
      </section>
      <aside className="research-side card"><span className="eyebrow">Destination research</span><h2>Research sources</h2>
        {sourceUrls.length ? <ul className="source-list">{sourceUrls.map((item, index) => <li key={item.url ?? index}><span>{item.title ?? 'Research result'}</span>{item.url && <a href={item.url} target="_blank" rel="noreferrer" aria-label={`Open ${item.title ?? 'source'}`}><ExternalLink size={15} /></a>}{item.retrieved_at && <small>Retrieved {new Date(item.retrieved_at).toLocaleString()}</small>}</li>)}</ul> : data.status === 'queued' || data.status === 'running' ? <p className="muted">Sources will appear here when the backend has saved its research results.</p> : <p className="muted">No research sources were returned for this trip.</p>}
        {researchQuery.isError && <p className="field-error">Unable to refresh research results.</p>}
      </aside>
    </div>
    {data.validation?.warnings.map((warning) => <Alert key={warning} tone="warning">{warning}</Alert>)}
    <div className="bottom-actions"><Link className="text-link" to="/history">My trips</Link><Link className="text-link" to="/plan">Plan another trip <ArrowRight size={15} /></Link></div>
  </div>
}
