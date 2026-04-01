import { useQuery } from '@tanstack/react-query'
import { fetchKPIs } from '../api/client'

export function useKPIs(filters) {
  return useQuery({
    queryKey: ['kpis', filters],
    queryFn: () => fetchKPIs(filters),
    staleTime: 1000 * 60 * 5,
    retry: 1,
  })
}
