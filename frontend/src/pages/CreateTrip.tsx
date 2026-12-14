import React, { useState } from 'react'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { useForm } from 'react-hook-form'
import { ArrowLeft, ArrowRight, CalendarDays, CircleHelp, LoaderCircle, MapPin, Users } from 'lucide-react'
import { Link, useNavigate } from 'react-router-dom'
import { useCreateTrip } from '../hooks/useTrips'
import { ApiError } from '../services/apiClient'
import { Alert, PageHeading } from '../components/Ui'
import type { TravelRequest } from '../types/api'

const tripSchema = z.object({
  origin: z.string().trim().min(2, 'Enter a starting location.').max(120),
  destination: z.string().trim().min(2, 'Enter a destination.').max(120),
  start_date: z.string().min(1, 'Choose a departure date.'),
  end_date: z.string().min(1, 'Choose a return date.'),
  travellers: z.coerce.number().int().min(1, 'At least one traveller is required.').max(20),
  budget: z.string().refine((value) => value === '' || (Number.isFinite(Number(value)) && Number(value) >= 0), 'Budget must be zero or greater.'),
  currency: z.string().regex(/^[A-Z]{3}$/, 'Use a three-letter currency code.'),
  interests: z.string(),
  preferred_activities: z.string(),
  pace: z.enum(['relaxed', 'balanced', 'packed']),
  accommodation_preferences: z.string(),
  constraints: z.string(),
}).refine((data) => data.start_date >= today, { message: 'Departure date cannot be in the past.', path: ['start_date'] })
  .refine((data) => data.end_date > data.start_date, { message: 'Return date must be after departure.', path: ['end_date'] })

type FormInput = z.input<typeof tripSchema>
type FormValues = z.output<typeof tripSchema>
const today = new Date().toISOString().slice(0, 10)
const listFrom = (value: string) => value.split(',').map((part) => part.trim()).filter(Boolean)

export function CreateTrip() {
  const navigate = useNavigate()
  const create = useCreateTrip()
  const [error, setError] = useState('')
  const { register, handleSubmit, formState: { errors } } = useForm<FormInput, unknown, FormValues>({
    resolver: zodResolver(tripSchema),
    defaultValues: { travellers: 2, currency: 'USD', pace: 'balanced', budget: '', interests: '', preferred_activities: '', accommodation_preferences: '', constraints: '' },
  })

  const onSubmit = async (values: FormValues) => {
    setError('')
    const request: TravelRequest = {
      ...values,
      budget: values.budget === '' ? null : Number(values.budget),
      interests: listFrom(values.interests),
      preferred_activities: listFrom(values.preferred_activities),
      accommodation_preferences: listFrom(values.accommodation_preferences),
      constraints: listFrom(values.constraints),
    }
    try {
      const result = await create.mutateAsync(request)
      let saved: string[] = []
      try {
        const stored: unknown = JSON.parse(localStorage.getItem('waypoint.tripIds') ?? '[]')
        if (Array.isArray(stored)) saved = stored.filter((id): id is string => typeof id === 'string')
      } catch { /* Ignore invalid local browser history and start a fresh list. */ }
      localStorage.setItem('waypoint.tripIds', JSON.stringify([result.trip_id, ...saved.filter((id) => id !== result.trip_id)].slice(0, 20)))
      navigate(`/trips/${result.trip_id}/progress`)
    } catch (cause) {
      setError(cause instanceof ApiError ? cause.message : 'Your trip could not be submitted. Please try again.')
    }
  }

  return <div className="page-wrap form-page">
    <Link className="back-link" to="/"><ArrowLeft size={16} /> Back to overview</Link>
    <PageHeading eyebrow="Trip details · Step 1 of 1" title="Where would you like to go?" detail="Share a few details so the research and itinerary can fit your trip." />
    {error && <Alert>{error}</Alert>}
    <form className="trip-form" onSubmit={handleSubmit(onSubmit)} noValidate>
      <section className="form-section"><div className="form-section-title"><span className="section-icon"><MapPin size={18} /></span><div><h2>Route and dates</h2><p>Where from, where to, and when.</p></div></div>
        <div className="field-grid two-col">
          <Field label="Starting from" error={errors.origin?.message}><input autoComplete="address-level2" placeholder="e.g. San Francisco" {...register('origin')} /></Field>
          <Field label="Going to" error={errors.destination?.message}><input placeholder="e.g. Kyoto, Japan" {...register('destination')} /></Field>
          <Field label="Departure" error={errors.start_date?.message}><input type="date" min={today} {...register('start_date')} /></Field>
          <Field label="Return" error={errors.end_date?.message}><input type="date" min={today} {...register('end_date')} /></Field>
        </div>
      </section>
      <section className="form-section"><div className="form-section-title"><span className="section-icon"><Users size={18} /></span><div><h2>Travellers and budget</h2><p>Use your total trip budget as a guide. Estimates are not quotes.</p></div></div>
        <div className="field-grid three-col">
          <Field label="Travellers" error={errors.travellers?.message}><input type="number" min="1" max="20" {...register('travellers')} /></Field>
          <Field label="Total budget (optional)" error={errors.budget?.message}><input type="number" min="0" step="1" placeholder="e.g. 2500" {...register('budget')} /></Field>
          <Field label="Currency" error={errors.currency?.message}><select {...register('currency')}><option>USD</option><option>EUR</option><option>GBP</option><option>CAD</option><option>AUD</option><option>INR</option><option>JPY</option></select></Field>
        </div>
      </section>
      <section className="form-section"><div className="form-section-title"><span className="section-icon"><CalendarDays size={18} /></span><div><h2>Your travel style</h2><p>Help us shape a plan that feels like your kind of trip.</p></div></div>
        <div className="field-grid two-col">
          <Field label="Interests" hint="Separate with commas"><input placeholder="Architecture, food, nature" {...register('interests')} /></Field>
          <Field label="Activities you'd like" hint="Separate with commas"><input placeholder="Cooking class, day hikes" {...register('preferred_activities')} /></Field>
          <Field label="Travel pace"><select {...register('pace')}><option value="relaxed">Relaxed · room to wander</option><option value="balanced">Balanced · a little of everything</option><option value="packed">Packed · make the most of each day</option></select></Field>
          <Field label="Accommodation preferences" hint="Optional · separate with commas"><input placeholder="Quiet neighborhood, boutique hotel" {...register('accommodation_preferences')} /></Field>
          <Field label="Accessibility or other needs" hint="Optional · avoid sharing private medical details"><textarea rows={3} placeholder="Step-free access, lower walking distances…" {...register('constraints')} /></Field>
        </div>
      </section>
      <div className="form-footnote"><CircleHelp size={16} /> Your trip details are sent to the planning service to create your itinerary. We never ask for passport or payment details.</div>
      <div className="form-actions"><button className="button button-primary button-large" type="submit" disabled={create.isPending}>{create.isPending ? <><LoaderCircle className="spin" size={17} /> Sending request…</> : <>Start research <ArrowRight size={17} /></>}</button></div>
    </form>
  </div>
}

function Field({ label, hint, error, children }: { label: string; hint?: string; error?: string; children: React.ReactNode }) {
  const id = `field-${label.toLowerCase().replace(/[^a-z0-9]+/g, '-')}`
  return <div className="field"><label htmlFor={id}>{label}</label>{hint && <span className="field-hint">{hint}</span>}{React.cloneElement(children as React.ReactElement<{ id?: string; 'aria-invalid'?: boolean }>, { id, 'aria-invalid': Boolean(error) })}{error && <span className="field-error">{error}</span>}</div>
}
