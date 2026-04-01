function formatValue(value, type) {
  if (value === null || value === undefined) return '—'
  if (type === 'currency') return `AED ${Number(value).toLocaleString('en-US', { maximumFractionDigits: 0 })}`
  if (type === 'number') return Number(value).toLocaleString('en-US', { maximumFractionDigits: 0 })
  if (type === 'percent') return `${Number(value).toFixed(1)}%`
  return value
}

export default function KPICard({ title, value, valueType = 'currency', changePct, icon, isLoading }) {
  const hasChange = changePct !== null && changePct !== undefined
  const isPositive = changePct >= 0

  if (isLoading) {
    return (
      <div className="kpi-card">
        <div className="kpi-card__header">
          <span className="kpi-card__icon">{icon}</span>
          <span className="kpi-card__title">{title}</span>
        </div>
        <div className="skeleton" style={{ width: '70%', height: 28, marginTop: 8 }} />
        <div className="skeleton" style={{ width: '50%', height: 14, marginTop: 8 }} />
      </div>
    )
  }

  return (
    <div className="kpi-card">
      <div className="kpi-card__header">
        <span className="kpi-card__icon">{icon}</span>
        <span className="kpi-card__title">{title}</span>
      </div>
      <div className="kpi-card__value">{formatValue(value, valueType)}</div>
      {hasChange && (
        <div className={`kpi-card__change ${isPositive ? 'kpi-card__change--up' : 'kpi-card__change--down'}`}>
          <span>{isPositive ? '▲' : '▼'}</span>
          <span>{Math.abs(changePct).toFixed(1)}% vs prior period</span>
        </div>
      )}
    </div>
  )
}
