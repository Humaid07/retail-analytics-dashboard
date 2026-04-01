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
      <div className="summary-card summary-card--error">
        <h3>AI Performance Summary</h3>
        <p>Unable to generate summary. Please try again.</p>
      </div>
    )
  }

  if (!data?.summary) return null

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
