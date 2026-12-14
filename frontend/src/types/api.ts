export type Pace = 'relaxed' | 'balanced' | 'packed'

export interface TravelRequest {
  origin: string
  destination: string
  start_date: string
  end_date: string
  travellers: number
  budget: number | null
  currency: string
  interests: string[]
  preferred_activities: string[]
  pace: Pace
  accommodation_preferences: string[]
  constraints: string[]
}

export interface CreateTripResponse { trip_id: string; status: string }
export interface TripStatus {
  trip_id: string
  status: 'queued' | 'running' | 'awaiting_approval' | 'approved' | 'rejected' | 'failed' | string
  workflow_stage: string
  approval_status: 'pending' | 'approved' | 'rejected' | string
  email_status: string
}
export interface Trip extends TripStatus {
  request: TravelRequest
  itinerary: Itinerary | null
  validation: ValidationReport | null
  research: Array<{ title: string; snippet: string; url: string; retrieved_at: string; query: string }>
  error: string | null
}
export interface ValidationReport { valid: boolean; errors: string[]; warnings: string[] }
export interface CostEstimate {
  minimum: number | string
  maximum: number | string
  currency: string
  basis: string
  source_urls: string[]
  is_estimate: true
}
export interface ItineraryActivity {
  time_window: string
  name: string
  location: string
  description: string
  recommendation_rationale: string
  source_urls: string[]
  estimated_cost: CostEstimate | null
  factual_claims: string[]
}
export interface ItineraryDay { date: string; activities: ItineraryActivity[]; practical_warnings: string[] }
export interface Itinerary {
  overview: string
  days: ItineraryDay[]
  assumptions: string[]
  practical_warnings: string[]
  research_source_urls: string[]
  generated_at: string
  approval_status: string
}
export interface ItineraryResponse {
  trip_id: string
  itinerary: Itinerary | null
  validation: ValidationReport | null
  preview_ready: boolean
}
export interface EmailPreview { trip_id: string; html: string; delivery_status: 'preview' }
export interface ApiErrorBody { detail?: string }
