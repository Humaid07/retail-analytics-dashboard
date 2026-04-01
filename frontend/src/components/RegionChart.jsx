import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell,
} from 'recharts'

const COLORS = ['#6366f1', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6']
const fmt = (v) => `AED ${(v / 1000).toFixed(0)}K`

export default function RegionChart({ data }) {
  const outlets = data?.outlets
  if (!outlets?.length) return null

  // Aggregate by region
  const byRegion = outlets.reduce((acc, o) => {
    if (!acc[o.region]) acc[o.region] = { region: o.region, revenue: 0, margin: 0 }
    acc[o.region].revenue += o.revenue || 0
    acc[o.region].margin  += o.margin  || 0
    return acc
  }, {})

  const chartData = Object.values(byRegion).sort((a, b) => b.revenue - a.revenue)

  return (
    <div className="chart-card">
      <h3 className="chart-card__title">Revenue by Region</h3>
      <ResponsiveContainer width="100%" height={240}>
        <BarChart data={chartData} margin={{ top: 8, right: 24, bottom: 0, left: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#2a2a3a" />
          <XAxis dataKey="region" tick={{ fill: '#9ca3af', fontSize: 12 }} />
          <YAxis tickFormatter={fmt} tick={{ fill: '#9ca3af', fontSize: 12 }} />
          <Tooltip
            contentStyle={{ backgroundColor: '#1e1e2e', border: '1px solid #3a3a4a', borderRadius: 8 }}
            formatter={(v, name) => [fmt(v), name]}
          />
          <Bar dataKey="revenue" name="Revenue" radius={[4, 4, 0, 0]}>
            {chartData.map((_, i) => (
              <Cell key={i} fill={COLORS[i % COLORS.length]} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}
