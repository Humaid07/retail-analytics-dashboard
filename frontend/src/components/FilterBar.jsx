const REGIONS = ['UAE', 'KSA', 'KWT']
const BRANDS = ['M&S', 'ACE', 'IKEA']

function MultiSelect({ label, options, selected, onChange }) {
  const toggle = (val) => {
    const next = selected.includes(val)
      ? selected.filter((v) => v !== val)
      : [...selected, val]
    onChange(next)
  }

  return (
    <div className="filter-group">
      <label className="filter-label">{label}</label>
      <div className="filter-chips">
        {options.map((opt) => (
          <button
            key={opt}
            className={`chip ${selected.includes(opt) ? 'chip--active' : ''}`}
            onClick={() => toggle(opt)}
          >
            {opt}
          </button>
        ))}
      </div>
    </div>
  )
}

export default function FilterBar({ filters, updateFilter, onApply }) {
  return (
    <div className="filter-bar">
      <div className="filter-group">
        <label className="filter-label">From</label>
        <input
          type="date"
          className="filter-input"
          value={filters.start_date}
          onChange={(e) => updateFilter('start_date', e.target.value)}
        />
      </div>

      <div className="filter-group">
        <label className="filter-label">To</label>
        <input
          type="date"
          className="filter-input"
          value={filters.end_date}
          onChange={(e) => updateFilter('end_date', e.target.value)}
        />
      </div>

      <MultiSelect
        label="Region"
        options={REGIONS}
        selected={filters.regions}
        onChange={(v) => updateFilter('regions', v)}
      />

      <MultiSelect
        label="Brand"
        options={BRANDS}
        selected={filters.brands}
        onChange={(v) => updateFilter('brands', v)}
      />

      <div className="filter-group">
        <label className="filter-label">Compare</label>
        <select
          className="filter-input"
          onChange={(e) => {
            const val = e.target.value
            if (val === 'yoy') {
              const s = new Date(filters.start_date)
              const en = new Date(filters.end_date)
              s.setFullYear(s.getFullYear() - 1)
              en.setFullYear(en.getFullYear() - 1)
              updateFilter('compare_start', s.toISOString().split('T')[0])
              updateFilter('compare_end', en.toISOString().split('T')[0])
            } else if (val === 'prev') {
              const s = new Date(filters.start_date)
              const en = new Date(filters.end_date)
              const diff = en - s
              const ps = new Date(s - diff)
              const pe = new Date(s)
              updateFilter('compare_start', ps.toISOString().split('T')[0])
              updateFilter('compare_end', pe.toISOString().split('T')[0])
            } else {
              updateFilter('compare_start', null)
              updateFilter('compare_end', null)
            }
          }}
        >
          <option value="yoy">Year over Year</option>
          <option value="prev">Previous Period</option>
          <option value="none">No Comparison</option>
        </select>
      </div>

      <button className="btn btn--primary" onClick={onApply}>
        Apply Filters
      </button>
    </div>
  )
}
