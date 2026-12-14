import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { ItineraryView } from '../components/ItineraryView'
import type { Itinerary } from '../types/api'

const sample: Itinerary = {
  overview: 'A suggested itinerary for exploring Lisbon at a comfortable pace.',
  days: [{ date: '2027-05-01', activities: [{ time_window: 'Morning', name: 'Old town walk', location: 'Alfama, Lisbon', description: 'Explore the neighborhood on foot.', recommendation_rationale: 'A relaxed introduction to the destination.', source_urls: ['https://example.org/travel'], estimated_cost: null, factual_claims: [] }], practical_warnings: [] }],
  assumptions: ['Confirm local access before travel.'], practical_warnings: [], research_source_urls: ['https://example.org/travel'], generated_at: '2026-12-14T12:00:00Z', approval_status: 'pending',
}

describe('ItineraryView', () => {
  it('shows the itinerary and links cited research sources', () => {
    render(<ItineraryView itinerary={sample} />)
    expect(screen.getByText('Old town walk')).toBeInTheDocument()
    expect(screen.getByText('Confirm local access before travel.')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Source' })).toHaveAttribute('href', 'https://example.org/travel')
  })
})
