import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '../services/apiClient'
import type { TravelRequest } from '../types/api'

export const tripKey = (id: string) => ['trip', id] as const

export function useTripStatus(id: string) {
  return useQuery({
    queryKey: [...tripKey(id), 'status'],
    queryFn: () => api.getStatus(id),
    refetchInterval: (query) => {
      const status = query.state.data?.status
      return status === 'queued' || status === 'running' ? 2500 : false
    },
    enabled: Boolean(id),
  })
}

export function useTrip(id: string) {
  const query = useQuery({
    queryKey: tripKey(id),
    queryFn: () => api.getTrip(id),
    refetchInterval: (result) => {
      const status = result.state.data?.status
      return status === 'queued' || status === 'running' ? 2500 : false
    },
    enabled: Boolean(id),
  })
  return query
}

export function useCreateTrip() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (request: TravelRequest) => api.createTrip(request),
    onSuccess: (result) => queryClient.invalidateQueries({ queryKey: tripKey(result.trip_id) }),
  })
}

export function useApproveTrip(id: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (approved: boolean) => api.approveTrip(id, approved),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: tripKey(id) }),
  })
}
