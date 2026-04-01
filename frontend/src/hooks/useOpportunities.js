import { useQuery } from '@tanstack/react-query'
import { fetchOpportunities } from '../api/client'

export function useOpportunities(filters) {
  return useQuery({
    queryKey: ['opportunities', filters],
    queryFn: () => fetchOpportunities(filters),
    staleTime: 1000 * 60 * 15,
    retry: 1,
  })
}
