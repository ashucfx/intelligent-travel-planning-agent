import axios, { AxiosError } from 'axios'
import type {
  ApiErrorBody, CreateTripResponse, EmailPreview, ItineraryResponse, TravelRequest, Trip, TripStatus,
} from '../types/api'

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
const client = axios.create({ baseURL: API_BASE_URL, timeout: 15_000, headers: { 'Content-Type': 'application/json' } })

export class ApiError extends Error {
  readonly status?: number
  constructor(message: string, status?: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

client.interceptors.response.use(
  (response) => response,
  (error: AxiosError<ApiErrorBody>) => {
    if (error.code === 'ECONNABORTED') return Promise.reject(new ApiError('The request timed out. Please try again.'))
    if (!error.response) return Promise.reject(new ApiError('Could not reach the travel planning service. Check that the API is running.'))
    const detail = error.response.data?.detail
    return Promise.reject(new ApiError(typeof detail === 'string' ? detail : `Request failed (${error.response.status}).`, error.response.status))
  },
)

export const api = {
  async createTrip(request: TravelRequest): Promise<CreateTripResponse> {
    const { data } = await client.post<CreateTripResponse>('/api/v1/trips', request)
    return data
  },
  async getTrip(tripId: string): Promise<Trip> {
    const { data } = await client.get<Trip>(`/api/v1/trips/${encodeURIComponent(tripId)}`)
    return data
  },
  async getStatus(tripId: string): Promise<TripStatus> {
    const { data } = await client.get<TripStatus>(`/api/v1/trips/${encodeURIComponent(tripId)}/status`)
    return data
  },
  async getItinerary(tripId: string): Promise<ItineraryResponse> {
    const { data } = await client.get<ItineraryResponse>(`/api/v1/trips/${encodeURIComponent(tripId)}/itinerary`)
    return data
  },
  async reviseTrip(tripId: string): Promise<TripStatus> {
    const { data } = await client.post<TripStatus>(`/api/v1/trips/${encodeURIComponent(tripId)}/revise`)
    return data
  },
  async approveTrip(tripId: string, approved: boolean): Promise<TripStatus> {
    const { data } = await client.post<TripStatus>(`/api/v1/trips/${encodeURIComponent(tripId)}/approve`, { approved })
    return data
  },
  async previewEmail(tripId: string): Promise<EmailPreview> {
    const { data } = await client.post<EmailPreview>(`/api/v1/trips/${encodeURIComponent(tripId)}/email/preview`)
    return data
  },
  async sendEmail(tripId: string, recipient: string): Promise<TripStatus> {
    const { data } = await client.post<TripStatus>(`/api/v1/trips/${encodeURIComponent(tripId)}/email`, { recipient })
    return data
  },
}
