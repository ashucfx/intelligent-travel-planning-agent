import React from 'react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { api } from '../services/apiClient'
import { CreateTrip } from './CreateTrip'
import { EmailDelivery } from './EmailDelivery'
import { ItineraryPage } from './ItineraryPage'

vi.mock('../services/apiClient', () => ({
  api: {
    createTrip: vi.fn(), getTrip: vi.fn(), getStatus: vi.fn(), getItinerary: vi.fn(),
    approveTrip: vi.fn(), previewEmail: vi.fn(), sendEmail: vi.fn(), reviseTrip: vi.fn(),
  },
  ApiError: class ApiError extends Error {},
}))

const trip = {
  trip_id: 'trip-test', status: 'awaiting_approval', workflow_stage: 'awaiting_approval', approval_status: 'pending', email_status: 'not_requested',
  request: { origin: 'Boston', destination: 'Lisbon', start_date: '2027-05-01', end_date: '2027-05-02', travellers: 1, budget: null, currency: 'USD', interests: [], preferred_activities: [], pace: 'balanced' as const, accommodation_preferences: [], constraints: [] },
  itinerary: null, validation: { valid: true, errors: [], warnings: [] }, research: [], error: null,
}

const itinerary = {
  overview: 'A suggested itinerary for exploring Lisbon at a comfortable pace.',
  days: [{ date: '2027-05-01', activities: [{ time_window: 'Morning', name: 'Old town walk', location: 'Lisbon', description: 'Explore the old town on foot.', recommendation_rationale: 'A relaxed introduction.', source_urls: [], estimated_cost: null, factual_claims: [] }], practical_warnings: [] }],
  assumptions: ['Check local conditions before travel.'], practical_warnings: [], research_source_urls: [], generated_at: '2026-12-14T12:00:00Z', approval_status: 'pending',
}

function renderRoute(path: string, element: React.ReactNode, extraRoutes = false) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(<QueryClientProvider client={client}><MemoryRouter initialEntries={[path]}><Routes><Route path="/plan" element={element} />{extraRoutes && <Route path="/trips/:tripId/progress" element={<p>Progress page</p>} />}<Route path="/trips/:tripId/itinerary" element={element} /><Route path="/trips/:tripId/email" element={element} /></Routes></MemoryRouter></QueryClientProvider>)
}

describe('trip planning user flows', () => {
  beforeEach(() => vi.clearAllMocks())

  it('validates the trip form before submitting to the API', async () => {
    const user = userEvent.setup()
    renderRoute('/plan', <CreateTrip />, true)
    await user.click(screen.getAllByRole('button', { name: /start research/i })[0])
    expect(await screen.findByText('Enter a starting location.')).toBeInTheDocument()
    expect(api.createTrip).not.toHaveBeenCalled()
  })

  it('submits a valid trip request and opens its progress route', async () => {
    const user = userEvent.setup()
    vi.mocked(api.createTrip).mockResolvedValue({ trip_id: 'trip-test', status: 'queued' })
    renderRoute('/plan', <CreateTrip />)
    await user.type(screen.getByLabelText('Starting from'), 'Boston')
    await user.type(screen.getByLabelText('Going to'), 'Lisbon')
    fireEvent.change(screen.getByLabelText('Departure'), { target: { value: '2027-05-01' } })
    fireEvent.change(screen.getByLabelText('Return'), { target: { value: '2027-05-02' } })
    await user.click(screen.getAllByRole('button', { name: /start research/i })[0])
    expect(await screen.findByText('Progress page')).toBeInTheDocument()
    expect(api.createTrip).toHaveBeenCalledWith(expect.objectContaining({ origin: 'Boston', destination: 'Lisbon', travellers: 2, start_date: '2027-05-01', end_date: '2027-05-02' }))
  })

  it('does not approve an itinerary until the user confirms', async () => {
    const user = userEvent.setup()
    vi.mocked(api.getTrip).mockResolvedValue(trip)
    vi.mocked(api.getItinerary).mockResolvedValue({ trip_id: 'trip-test', itinerary, validation: trip.validation, preview_ready: true })
    vi.mocked(api.approveTrip).mockResolvedValue({ trip_id: 'trip-test', status: 'approved', workflow_stage: 'approved', approval_status: 'approved', email_status: 'not_requested' })
    renderRoute('/trips/trip-test/itinerary', <ItineraryPage />)
    await user.click(await screen.findByRole('button', { name: /review and approve/i }))
    expect(api.approveTrip).not.toHaveBeenCalled()
    await user.click(screen.getByRole('button', { name: /confirm approval/i }))
    await waitFor(() => expect(api.approveTrip).toHaveBeenCalledWith('trip-test', true))
  })

  it('requires a second explicit confirmation before sending email', async () => {
    const user = userEvent.setup()
    vi.mocked(api.getTrip).mockResolvedValue({ ...trip, approval_status: 'approved', status: 'approved' })
    vi.mocked(api.previewEmail).mockResolvedValue({ trip_id: 'trip-test', html: '<p>Preview</p>', delivery_status: 'preview' })
    vi.mocked(api.sendEmail).mockResolvedValue({ trip_id: 'trip-test', status: 'approved', workflow_stage: 'approved', approval_status: 'approved', email_status: 'Email accepted by SendGrid (HTTP 202)' })
    renderRoute('/trips/trip-test/email', <EmailDelivery />)
    await screen.findByText('Send your plan')
    await user.type(screen.getByLabelText('Email address'), 'traveller@example.com')
    await user.click(screen.getByRole('button', { name: /review send confirmation/i }))
    expect(api.sendEmail).not.toHaveBeenCalled()
    await user.click(screen.getByRole('button', { name: /confirm and send/i }))
    await waitFor(() => expect(api.sendEmail).toHaveBeenCalledWith('trip-test', 'traveller@example.com'))
  })
})
