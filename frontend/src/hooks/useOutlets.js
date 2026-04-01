import { useQuery } from '@tanstack/react-query'
import { fetchOutlets } from '../api/client'

export function useOutlets(filters) {
  return useQuery({
    queryKey: ['outlets', filters],
    queryFn: () => fetchOutlets(filters),
    staleTime: 1000 * 60 * 5,
    retry: 1,
  })
}
