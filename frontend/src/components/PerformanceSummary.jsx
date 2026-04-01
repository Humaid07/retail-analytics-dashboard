const QUOTA_MSG = 'Summary unavailable. Please review the KPI data directly.'

export default function PerformanceSummary({ data, isLoading, error }) {
  if (isLoading) {
    return (
      <div className="summary-card">
        <h3>AI Performance Summary</h3>
        <div className="skeleton-lines">
          <div className="skeleton" style={{ width: '95%' }} />
          <div className="skeleton" style={{ width: '88%' }} />
          <div className="skeleton" style={{ width: '92%' }} />
          <div className="skeleton" style={{ width: '80%' }} />
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="summary-card">
        <h3>AI Performance Summary</h3>
        <div className="ai-unavailable">
          <span className="ai-unavailable__icon">⚠️</span>
          <div>
            <p className="ai-unavailable__title">OpenAI credits required</p>
            <p className="ai-unavailable__detail">
              Add billing at <strong>platform.openai.com/billing</strong> to enable AI summaries.
            </p>
          </div>
        </div>
      </div>
    )
  }

  // Catch the fallback message returned when OpenAI quota is exceeded
  if (!data?.summary || data.summary === QUOTA_MSG) {
    return (
      <div className="summary-card">
        <div className="summary-card__header">
          <h3>AI Performance Summary</h3>
        </div>
        <div className="ai-unavailable">
          <span className="ai-unavailable__icon">⚠️</span>
          <div>
            <p className="ai-unavailable__title">OpenAI credits required</p>
            <p className="ai-unavailable__detail">
              Add billing at <strong>platform.openai.com/billing</strong> to enable AI summaries.
            </p>
          </div>
        </div>
      </div>
    )
  }

  const paragraphs = data.summary.split('\n\n').filter(Boolean)

  return (
    <div className="summary-card">
      <div className="summary-card__header">
        <h3>AI Performance Summary</h3>
        <span className="ai-badge">AI Grounded</span>
      </div>
      <div className="summary-card__body">
        {paragraphs.map((para, i) => (
          <p key={i}>{para}</p>
        ))}
      </div>
      <p className="summary-card__disclaimer">
        This summary is generated from actual Databricks query results only.
      </p>
    </div>
  )
}
