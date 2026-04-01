import { useQuery } from '@tanstack/react-query'
import { fetchSummary } from '../api/client'

export function useSummary(filters) {
  return useQuery({
    queryKey: ['summary', filters],
    queryFn: () => fetchSummary(filters),
    staleTime: 1000 * 60 * 15, // summaries cached for 15 min
    retry: 1,
  })
}
