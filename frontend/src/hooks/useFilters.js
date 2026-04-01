import { useState } from 'react'

const defaultFilters = {
  start_date: '2024-01-01',
  end_date: '2024-12-31',
  compare_start: '2023-01-01',
  compare_end: '2023-12-31',
  regions: [],
  brands: [],
}

export function useFilters() {
  const [filters, setFilters] = useState(defaultFilters)

  const updateFilter = (key, value) =>
    setFilters((prev) => ({ ...prev, [key]: value }))

  const resetFilters = () => setFilters(defaultFilters)

  return { filters, updateFilter, resetFilters }
}
