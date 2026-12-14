import { useState } from 'react'
import { ArrowLeft, Check, LoaderCircle, Mail, Send } from 'lucide-react'
import { Link, useParams } from 'react-router-dom'
import { useMutation, useQuery } from '@tanstack/react-query'
import { z } from 'zod'
import { api, ApiError } from '../services/apiClient'
import { tripKey } from '../hooks/useTrips'
import { Alert, LoadingState, PageHeading } from '../components/Ui'

const emailSchema = z.email()

export function EmailDelivery() {
  const { tripId = '' } = useParams()
  const trip = useQuery({ queryKey: tripKey(tripId), queryFn: () => api.getTrip(tripId), enabled: Boolean(tripId) })
  const preview = useQuery({ queryKey: [...tripKey(tripId), 'email-preview'], queryFn: () => api.previewEmail(tripId), enabled: Boolean(tripId) })
  const send = useMutation({ mutationFn: (recipient: string) => api.sendEmail(tripId, recipient) })
  const [recipient, setRecipient] = useState('')
  const [error, setError] = useState('')
  const [confirmSend, setConfirmSend] = useState(false)
  if (trip.isLoading || preview.isLoading) return <div className="page-wrap"><LoadingState label="Preparing email preview" /></div>
  if (trip.isError || preview.isError || !trip.data || !preview.data) return <div className="page-wrap"><PageHeading eyebrow="Email delivery" title="Email preview unavailable" /><Alert>{trip.error instanceof Error ? trip.error.message : preview.error instanceof Error ? preview.error.message : 'Could not load the itinerary preview.'}</Alert><Link className="button button-secondary" to={`/trips/${tripId}/itinerary`}>Back to itinerary</Link></div>
  if (trip.data.approval_status !== 'approved') return <div className="page-wrap"><PageHeading eyebrow="Email delivery" title="Approval required" detail="Review and approve this itinerary before preparing an email." /><Link className="button button-primary" to={`/trips/${tripId}/itinerary`}>Review itinerary</Link></div>
  const handleSend = async () => {
    setError('')
    const parsed = emailSchema.safeParse(recipient.trim())
    if (!parsed.success) { setError('Enter a valid email address.'); return }
    if (!confirmSend) { setConfirmSend(true); return }
    try { await send.mutateAsync(parsed.data); setConfirmSend(false) }
    catch (cause) { setError(cause instanceof ApiError ? cause.message : 'Email delivery failed. Please try again.') }
  }
  return <div className="page-wrap email-page">
    <Link className="back-link" to={`/trips/${tripId}/itinerary`}><ArrowLeft size={16} /> Back to itinerary</Link>
    <PageHeading eyebrow="Approved itinerary · Delivery" title="Send your plan" detail="Review the preview, enter a recipient, then confirm delivery." />
    {send.isSuccess && <Alert tone="success">The API accepted the email request. Status: {send.data.email_status}</Alert>}
    {error && <Alert>{error}</Alert>}
    <div className="email-layout">
      <section className="card email-controls"><div className="section-icon"><Mail size={18} /></div><h2>Recipient</h2><p>The itinerary is sent only after you explicitly confirm below.</p>
        <label className="field"><span>Email address</span><input type="email" autoComplete="email" value={recipient} onChange={(event) => { setRecipient(event.target.value); setConfirmSend(false) }} placeholder="name@example.com" /></label>
        {confirmSend && <Alert tone="warning">Confirm sending this approved itinerary to <strong>{recipient}</strong>.</Alert>}
        <button className="button button-primary button-large full-width" onClick={() => void handleSend()} disabled={send.isPending || !recipient.trim()}>{send.isPending ? <><LoaderCircle className="spin" size={17} /> Sending…</> : confirmSend ? <><Check size={17} /> Confirm and send</> : <><Send size={17} /> Review send confirmation</>}</button>
        <small className="muted">The API reports when SendGrid accepts the request. This does not prove delivery to the recipient's inbox.</small>
      </section>
      <section className="card email-preview"><div className="email-preview-header"><div><span className="eyebrow">Email preview</span><h2>What will be sent</h2></div><span className="preview-badge">Preview only</span></div>
        <iframe title="Itinerary email preview" sandbox="" srcDoc={preview.data.html} />
      </section>
    </div>
  </div>
}
