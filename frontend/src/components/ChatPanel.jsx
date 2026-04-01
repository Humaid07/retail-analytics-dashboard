import { useState, useRef, useEffect } from 'react'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  LineChart, Line,
} from 'recharts'
import { sendChatMessage } from '../api/client'

const SUGGESTED = [
  'How many outlets do we have in UAE?',
  'Show me sales by region for last month.',
  'Compare this quarter vs last year.',
  'Which brand has the highest margin?',
  'What are the top selling categories?',
]

function ChatChart({ chart }) {
  if (!chart) return null

  if (chart.type === 'bar') {
    const data = chart.x.map((label, i) => ({ label, value: chart.y[i] }))
    return (
      <div className="chat-chart">
        <p className="chart-metric">{chart.metric}</p>
        <ResponsiveContainer width="100%" height={180}>
          <BarChart data={data} margin={{ top: 4, right: 8, bottom: 0, left: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#2a2a3a" />
            <XAxis dataKey="label" tick={{ fill: '#9ca3af', fontSize: 11 }} />
            <YAxis tick={{ fill: '#9ca3af', fontSize: 11 }} />
            <Tooltip
              contentStyle={{ backgroundColor: '#1e1e2e', border: '1px solid #3a3a4a' }}
              formatter={(v) => [`AED ${Number(v).toLocaleString()}`, chart.metric]}
            />
            <Bar dataKey="value" fill="#6366f1" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    )
  }

  if (chart.type === 'line') {
    const data = chart.x.map((label, i) => ({ label, value: chart.y[i] }))
    return (
      <div className="chat-chart">
        <p className="chart-metric">{chart.metric}</p>
        <ResponsiveContainer width="100%" height={180}>
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#2a2a3a" />
            <XAxis dataKey="label" tick={{ fill: '#9ca3af', fontSize: 11 }} />
            <YAxis tick={{ fill: '#9ca3af', fontSize: 11 }} />
            <Tooltip contentStyle={{ backgroundColor: '#1e1e2e', border: '1px solid #3a3a4a' }} />
            <Line type="monotone" dataKey="value" stroke="#6366f1" strokeWidth={2} dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    )
  }

  return null
}

function ChatTable({ table }) {
  if (!table?.columns?.length) return null
  return (
    <div className="chat-table-wrapper">
      <table className="data-table data-table--compact">
        <thead>
          <tr>{table.columns.map((c) => <th key={c}>{c}</th>)}</tr>
        </thead>
        <tbody>
          {table.rows.map((row, i) => (
            <tr key={i}>
              {row.map((cell, j) => (
                <td key={j}>
                  {typeof cell === 'number'
                    ? Number(cell).toLocaleString('en-US', { maximumFractionDigits: 2 })
                    : String(cell ?? '—')}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

function Message({ msg }) {
  if (msg.role === 'user') {
    return (
      <div className="chat-msg chat-msg--user">
        <div className="chat-bubble chat-bubble--user">{msg.content}</div>
      </div>
    )
  }

  return (
    <div className="chat-msg chat-msg--assistant">
      <div className="chat-bubble chat-bubble--assistant">
        <p>{msg.answer}</p>
        {msg.chart && <ChatChart chart={msg.chart} />}
        {msg.table && <ChatTable table={msg.table} />}
        {msg.explanation && <p className="chat-explanation">{msg.explanation}</p>}
      </div>
    </div>
  )
}

export default function ChatPanel({ filters }) {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const send = async (text) => {
    const question = text || input.trim()
    if (!question || loading) return

    setMessages((prev) => [...prev, { role: 'user', content: question }])
    setInput('')
    setLoading(true)

    try {
      const history = messages.slice(-6).map((m) => ({
        role: m.role,
        content: m.answer || m.content,
      }))

      const res = await sendChatMessage({
        message: question,
        context: { current_filters: filters },
        conversation_history: history,
      })

      setMessages((prev) => [...prev, { role: 'assistant', ...res }])
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', answer: `Error: ${err.message}`, table: null, chart: null },
      ])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="chat-panel">
      <div className="chat-panel__header">
        <h3>AI Assistant</h3>
        <span className="ai-badge">SQL Grounded</span>
      </div>

      {messages.length === 0 && (
        <div className="chat-suggestions">
          <p className="text-muted">Try asking:</p>
          {SUGGESTED.map((s) => (
            <button key={s} className="suggestion-chip" onClick={() => send(s)}>
              {s}
            </button>
          ))}
        </div>
      )}

      <div className="chat-messages">
        {messages.map((msg, i) => <Message key={i} msg={msg} />)}
        {loading && (
          <div className="chat-msg chat-msg--assistant">
            <div className="chat-bubble chat-bubble--assistant chat-bubble--loading">
              <span /><span /><span />
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <div className="chat-input-row">
        <input
          className="chat-input"
          placeholder="Ask a question about your retail data..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && send()}
          disabled={loading}
        />
        <button className="btn btn--primary" onClick={() => send()} disabled={loading || !input.trim()}>
          Send
        </button>
      </div>
    </div>
  )
}
