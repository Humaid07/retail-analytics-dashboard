import { useState } from 'react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { useFilters } from './hooks/useFilters'
import { useKPIs } from './hooks/useKPIs'
import { useTrends } from './hooks/useTrends'
import { useOutlets } from './hooks/useOutlets'
import { useSummary } from './hooks/useSummary'
import { useOpportunities } from './hooks/useOpportunities'
import FilterBar from './components/FilterBar'
import KPICard from './components/KPICard'
import TrendsChart from './components/TrendsChart'
import RegionChart from './components/RegionChart'
import OutletTable from './components/OutletTable'
import PerformanceSummary from './components/PerformanceSummary'
import OpportunitiesPanel from './components/OpportunitiesPanel'
import ChatPanel from './components/ChatPanel'
import './App.css'

const queryClient = new QueryClient()

const KPI_CONFIG = [
  { key: 'total_sales',     title: 'Total Sales',       changeKey: 'total_sales_change_pct',  icon: '💰', type: 'currency' },
  { key: 'transactions',    title: 'Transactions',      changeKey: 'transactions_change_pct', icon: '🧾', type: 'number'   },
  { key: 'total_margin',    title: 'Gross Margin',      changeKey: 'total_margin_change_pct', icon: '📊', type: 'currency' },
  { key: 'margin_pct',      title: 'Margin %',          changeKey: null,                      icon: '📈', type: 'percent'  },
  { key: 'inventory_value', title: 'Inventory Value',   changeKey: null,                      icon: '📦', type: 'currency' },
  { key: 'aov',             title: 'Avg Order Value',   changeKey: 'aov_change_pct',          icon: '🛒', type: 'currency' },
]

function Dashboard() {
  const { filters, updateFilter } = useFilters()
  const [activeFilters, setActiveFilters] = useState(filters)
  const [activeTab, setActiveTab] = useState('overview')

  const kpis          = useKPIs(activeFilters)
  const trends        = useTrends(activeFilters)
  const outlets       = useOutlets(activeFilters)
  const summary       = useSummary(activeFilters)
  const opportunities = useOpportunities(activeFilters)

  const applyFilters = () => setActiveFilters({ ...filters })

  return (
    <div className="app">
      <header className="app-header">
        <div className="app-header__brand">
          <span className="app-header__logo">◈</span>
          <h1>Retail Analytics</h1>
        </div>
        <nav className="app-tabs">
          {['overview', 'outlets', 'chat'].map((tab) => (
            <button
              key={tab}
              className={`tab ${activeTab === tab ? 'tab--active' : ''}`}
              onClick={() => setActiveTab(tab)}
            >
              {tab.charAt(0).toUpperCase() + tab.slice(1)}
            </button>
          ))}
        </nav>
      </header>

      <FilterBar filters={filters} updateFilter={updateFilter} onApply={applyFilters} />

      {activeTab === 'overview' && (
        <main className="main-content">
          {/* KPI Cards */}
          <section className="kpi-grid">
            {KPI_CONFIG.map(({ key, title, changeKey, icon, type }) => (
              <KPICard
                key={key}
                title={title}
                value={kpis.data?.[key]}
                valueType={type}
                changePct={changeKey ? kpis.data?.[changeKey] : null}
                icon={icon}
                isLoading={kpis.isLoading}
              />
            ))}
          </section>

          {kpis.error && (
            <div className="error-banner">Failed to load KPIs: {kpis.error.message}</div>
          )}

          {/* Trends + Summary */}
          <div className="two-col">
            <TrendsChart data={trends.data} />
            <PerformanceSummary
              data={summary.data}
              isLoading={summary.isLoading}
              error={summary.error}
            />
          </div>

          {/* Region Breakdown + Opportunities */}
          <div className="two-col">
            <RegionChart data={outlets.data} />
            <OpportunitiesPanel
              data={opportunities.data}
              isLoading={opportunities.isLoading}
              error={opportunities.error}
            />
          </div>
        </main>
      )}

      {activeTab === 'outlets' && (
        <main className="main-content">
          <OutletTable data={outlets.data} />
        </main>
      )}

      {activeTab === 'chat' && (
        <main className="main-content">
          <ChatPanel filters={activeFilters} />
        </main>
      )}
    </div>
  )
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Dashboard />
    </QueryClientProvider>
  )
}
