import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts'

const formatAED = (v) => `AED ${(v / 1000).toFixed(0)}K`

export default function TrendsChart({ data }) {
  if (!data?.labels?.length) {
    return <div className="empty-state">No trend data for the selected period.</div>
  }

  const chartData = data.labels.map((label, i) => ({
    month: label,
    Revenue: data.datasets.revenue[i],
    Margin: data.datasets.margin[i],
    Transactions: data.datasets.transactions[i],
  }))

  return (
    <div className="chart-card">
      <h3 className="chart-card__title">Revenue & Margin Trend</h3>
      <ResponsiveContainer width="100%" height={280}>
        <LineChart data={chartData} margin={{ top: 8, right: 24, bottom: 0, left: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#2a2a3a" />
          <XAxis dataKey="month" tick={{ fill: '#9ca3af', fontSize: 12 }} />
          <YAxis yAxisId="left" tickFormatter={formatAED} tick={{ fill: '#9ca3af', fontSize: 12 }} />
          <YAxis yAxisId="right" orientation="right" tick={{ fill: '#9ca3af', fontSize: 12 }} />
          <Tooltip
            contentStyle={{ backgroundColor: '#1e1e2e', border: '1px solid #3a3a4a', borderRadius: 8 }}
            labelStyle={{ color: '#e5e7eb' }}
            formatter={(val, name) =>
              name === 'Transactions' ? [val.toLocaleString(), name] : [formatAED(val), name]
            }
          />
          <Legend />
          <Line yAxisId="left" type="monotone" dataKey="Revenue" stroke="#6366f1" strokeWidth={2} dot={false} />
          <Line yAxisId="left" type="monotone" dataKey="Margin" stroke="#10b981" strokeWidth={2} dot={false} />
          <Line yAxisId="right" type="monotone" dataKey="Transactions" stroke="#f59e0b" strokeWidth={2} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
