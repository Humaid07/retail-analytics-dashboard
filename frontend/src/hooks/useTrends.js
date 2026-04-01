import { useQuery } from '@tanstack/react-query'
import { fetchTrends } from '../api/client'

export function useTrends(filters) {
  return useQuery({
    queryKey: ['trends', filters],
    queryFn: () => fetchTrends(filters),
    staleTime: 1000 * 60 * 5,
    retry: 1,
  })
}
