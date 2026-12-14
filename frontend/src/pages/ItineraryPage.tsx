import { useState } from 'react'
import { ArrowLeft, ArrowRight, Check, LoaderCircle, Mail, RotateCcw, ShieldCheck } from 'lucide-react'
import { Link, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { api, ApiError } from '../services/apiClient'
import { tripKey, useApproveTrip, useTrip } from '../hooks/useTrips'
import { Alert, LoadingState, PageHeading } from '../components/Ui'
import { ItineraryView } from '../components/ItineraryView'

export function ItineraryPage() {
  const { tripId = '' } = useParams()
  const tripQuery = useTrip(tripId)
  const itineraryQuery = useQuery({ queryKey: [...tripKey(tripId), 'itinerary'], queryFn: () => api.getItinerary(tripId), enabled: Boolean(tripId) })
  const approve = useApproveTrip(tripId)
  const [confirmApproval, setConfirmApproval] = useState(false)
  const [notice, setNotice] = useState('')
  if (tripQuery.isLoading || itineraryQuery.isLoading) return <div className="page-wrap"><LoadingState label="Loading your itinerary" /></div>
  if (tripQuery.isError || itineraryQuery.isError || !tripQuery.data) return <div className="page-wrap"><Alert>{tripQuery.error instanceof Error ? tripQuery.error.message : 'This itinerary could not be loaded.'}</Alert><Link className="button button-secondary" to="/">Back to overview</Link></div>
  const trip = tripQuery.data
  const itinerary = itineraryQuery.data?.itinerary
  const validation = itineraryQuery.data?.validation
  const pending = trip.approval_status === 'pending' && trip.status === 'awaiting_approval'
  const approved = trip.approval_status === 'approved'
  const confirm = async (value: boolean) => {
    setNotice('')
    try {
      await approve.mutateAsync(value)
      setConfirmApproval(false)
      setNotice(value ? 'This itinerary is approved. Email delivery is still a separate step.' : 'This itinerary was declined.')
    } catch (error) {
      setNotice(error instanceof ApiError ? error.message : 'Your approval decision could not be saved.')
    }
  }
  return <div className="page-wrap itinerary-page">
    <Link className="back-link" to={`/trips/${tripId}/progress`}><ArrowLeft size={16} /> Back to research status</Link>
    <PageHeading eyebrow="Your itinerary · Review" title={`${trip.request.destination}, thoughtfully planned`} detail={`${trip.request.start_date} — ${trip.request.end_date} · ${trip.request.travellers} traveller${trip.request.travellers === 1 ? '' : 's'} · ${trip.request.pace} pace`} />
    {trip.status !== 'awaiting_approval' && !approved && <Alert tone="warning">This trip is currently {trip.status.replaceAll('_', ' ')}. The itinerary is shown as a preview while the backend status is updated.</Alert>}
    {validation?.errors.map((item) => <Alert key={item}>{item}</Alert>)}
    {validation?.warnings.map((item) => <Alert key={item} tone="warning">{item}</Alert>)}
    {itinerary ? <ItineraryView itinerary={itinerary} /> : <section className="empty-panel"><h2>The itinerary is not ready yet</h2><p>Check the workflow status for updates from the planning service.</p><Link className="button button-secondary" to={`/trips/${tripId}/progress`}>View trip status</Link></section>}
    {notice && <Alert tone={notice.includes('approved') || notice.includes('declined') ? 'success' : 'warning'}>{notice}</Alert>}
    {itinerary && <section className="review-bar"><div className="review-copy"><ShieldCheck size={20} /><div><strong>{approved ? 'Approved for sharing' : 'Your review comes first'}</strong><p>{approved ? 'You can now preview and email this itinerary.' : 'Check the details, assumptions, and sources before approving.'}</p></div></div>
      <div className="review-actions">
        {pending && <span className="revision-unavailable" title="The backend currently supports automatic validation revisions only."><RotateCcw size={16} /> Manual revisions unavailable</span>}
        {pending && !confirmApproval && <button className="button button-primary" onClick={() => setConfirmApproval(true)} disabled={Boolean(validation && !validation.valid)}>Review and approve <ArrowRight size={16} /></button>}
        {confirmApproval && <div className="approval-confirm"><span>Approve this itinerary?</span><button className="button button-primary" onClick={() => void confirm(true)} disabled={approve.isPending}>{approve.isPending ? <LoaderCircle className="spin" size={16} /> : <Check size={16} />} Confirm approval</button><button className="button button-quiet" onClick={() => setConfirmApproval(false)}>Cancel</button></div>}
        {approved && <Link className="button button-primary" to={`/trips/${tripId}/email`}><Mail size={16} /> Email itinerary</Link>}
      </div>
    </section>}
    {pending && <button className="text-link reject-link" onClick={() => void confirm(false)} disabled={approve.isPending}>Decline this itinerary</button>}
  </div>
}
