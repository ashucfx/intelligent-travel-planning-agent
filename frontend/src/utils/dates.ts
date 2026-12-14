import { format, parseISO } from 'date-fns'

export function formatTripDate(value: string, pattern = 'MMM d, yyyy'): string {
  const date = parseISO(value)
  return Number.isNaN(date.getTime()) ? value : format(date, pattern)
}
