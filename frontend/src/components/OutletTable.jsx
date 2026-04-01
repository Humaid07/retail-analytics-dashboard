const fmt = (v) => `AED ${Number(v).toLocaleString('en-US', { maximumFractionDigits: 0 })}`

export default function OutletTable({ data }) {
  const outlets = data?.outlets || []

  if (!outlets.length) {
    return <div className="empty-state">No outlet data for the selected period.</div>
  }

  return (
    <div className="table-card">
      <div className="table-card__header">
        <h3>Outlet Performance</h3>
        <span className="badge">{data?.total_outlets ?? outlets.length} outlets</span>
      </div>
      <div className="table-wrapper">
        <table className="data-table">
          <thead>
            <tr>
              <th>Outlet</th>
              <th>Region</th>
              <th>Brand</th>
              <th>Revenue</th>
              <th>Margin %</th>
              <th>Transactions</th>
              <th>AOV</th>
            </tr>
          </thead>
          <tbody>
            {outlets.map((o) => (
              <tr key={o.outlet_id}>
                <td>{o.outlet_name}</td>
                <td><span className="badge badge--region">{o.region}</span></td>
                <td>{o.brand}</td>
                <td>{fmt(o.revenue)}</td>
                <td>
                  <span className={o.margin_pct >= 30 ? 'text-green' : 'text-amber'}>
                    {o.margin_pct?.toFixed(1)}%
                  </span>
                </td>
                <td>{Number(o.transactions).toLocaleString()}</td>
                <td>{fmt(o.aov)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
