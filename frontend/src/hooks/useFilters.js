import { useState } from 'react'
import { format, subDays, subYears } from 'date-fns'

const today = new Date()
const defaultFilters = {
  start_date: format(subDays(today, 90), 'yyyy-MM-dd'),
  end_date: format(today, 'yyyy-MM-dd'),
  compare_start: format(subYears(subDays(today, 90), 1), 'yyyy-MM-dd'),
  compare_end: format(subYears(today, 1), 'yyyy-MM-dd'),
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
