const PRIORITY_COLOR = {
  high: 'opp--high',
  medium: 'opp--medium',
  low: 'opp--low',
}

const TYPE_ICON = {
  underperforming_region: '📉',
  growth_opportunity: '📈',
  margin_improvement: '💰',
  inventory_risk: '📦',
}

export default function OpportunitiesPanel({ data, isLoading, error }) {
  if (isLoading) {
    return (
      <div className="opp-panel">
        <h3>AI Opportunities</h3>
        {[1, 2, 3].map((i) => (
          <div key={i} className="opp-card opp-card--skeleton">
            <div className="skeleton" style={{ width: '60%', height: 16 }} />
            <div className="skeleton" style={{ width: '90%', height: 12, marginTop: 8 }} />
          </div>
        ))}
      </div>
    )
  }

  if (error) {
    return (
      <div className="opp-panel">
        <h3>AI Opportunities</h3>
        <p className="text-muted">Unable to generate opportunities. Try again later.</p>
      </div>
    )
  }

  const opportunities = data?.opportunities || []

  if (!opportunities.length) {
    return (
      <div className="opp-panel">
        <h3>AI Opportunities</h3>
        <p className="text-muted">No opportunities identified for this period.</p>
      </div>
    )
  }

  return (
    <div className="opp-panel">
      <div className="opp-panel__header">
        <h3>AI Opportunities</h3>
        <span className="ai-badge">AI Grounded</span>
      </div>
      {opportunities.map((opp, i) => (
        <div key={i} className={`opp-card ${PRIORITY_COLOR[opp.priority] || ''}`}>
          <div className="opp-card__header">
            <span className="opp-card__icon">{TYPE_ICON[opp.type] || '💡'}</span>
            <span className="opp-card__title">{opp.title}</span>
            <span className={`opp-priority opp-priority--${opp.priority}`}>{opp.priority}</span>
          </div>
          <p className="opp-card__detail">{opp.detail}</p>
        </div>
      ))}
    </div>
  )
}
