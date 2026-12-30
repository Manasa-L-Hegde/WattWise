import { useState } from 'react'
import {
  Bot,
  Send,
  Sparkles,
  FileText,
  Lightbulb,
  AlertCircle,
  Download,
} from 'lucide-react'
import {
  sendAiChat,
  fetchAiRecommendations,
  fetchAiMonthlyReport,
} from '../api/client'

const SAMPLE_PROMPTS = [
  'When do I consume the most electricity?',
  'Compare my weekday vs weekend electricity usage.',
  'Why was my electricity bill high recently?',
]

export default function AIAssistant({ authUser, onRequireAuth }) {
  const [tab, setTab] = useState('chat')
  const [householdId, setHouseholdId] = useState('IN_HOME_001')
  const [tariff, setTariff] = useState('7.5')

  // Chat state
  const [input, setInput] = useState('')
  const [messages, setMessages] = useState([])
  const [metrics, setMetrics] = useState(null)
  const [isMockAi, setIsMockAi] = useState(null)
  const [chatLoading, setChatLoading] = useState(false)

  // Recommendations state
  const [aiRecs, setAiRecs] = useState([])
  const [recsLoading, setRecsLoading] = useState(false)

  // Report state
  const [reportYear, setReportYear] = useState('2026')
  const [reportMonth, setReportMonth] = useState('6')
  const [report, setReport] = useState(null)
  const [reportLoading, setReportLoading] = useState(false)

  const [error, setError] = useState('')

  const handleSend = async (customText) => {
    const text = (customText ?? input).trim()
    if (!text) return
    if (!authUser) {
      onRequireAuth()
      return
    }
    setError('')
    const history = messages.map((m) => ({ role: m.role, content: m.content }))
    const nextMessages = [...messages, { role: 'user', content: text }]
    setMessages(nextMessages)
    if (!customText) setInput('')
    setChatLoading(true)

    try {
      const res = await sendAiChat({
        household_id: householdId,
        message: text,
        history,
        tariff_per_kwh: Number(tariff) || 7.5,
        currency: 'INR',
      })
      setMessages([
        ...nextMessages,
        { role: 'assistant', content: res.answer, warnings: res.warnings },
      ])
      setMetrics(res.authoritative_metrics)
      setIsMockAi(res.is_mock_ai)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          'Could not reach AI Assistant. Ensure backend & GenAI are running.'
      )
    } finally {
      setChatLoading(false)
    }
  }

  const handleLoadRecommendations = async () => {
    if (!authUser) {
      onRequireAuth()
      return
    }
    setError('')
    setRecsLoading(true)
    try {
      const res = await fetchAiRecommendations({
        household_id: householdId,
        tariff_per_kwh: Number(tariff) || 7.5,
        currency: 'INR',
        max_recommendations: 4,
      })
      setAiRecs(res.recommendations || [])
      setIsMockAi(res.is_mock_ai)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load AI recommendations.')
    } finally {
      setRecsLoading(false)
    }
  }

  const handleGenerateReport = async () => {
    if (!authUser) {
      onRequireAuth()
      return
    }
    setError('')
    setReportLoading(true)
    try {
      const res = await fetchAiMonthlyReport({
        household_id: householdId,
        year: Number(reportYear),
        month: Number(reportMonth),
        tariff_per_kwh: Number(tariff) || 7.5,
        currency: 'INR',
        include_markdown: true,
      })
      setReport(res)
      setIsMockAi(res.is_mock_ai)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to generate monthly report.')
    } finally {
      setReportLoading(false)
    }
  }

  const downloadMarkdown = () => {
    if (!report?.markdown_report) return
    const blob = new Blob([report.markdown_report], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `wattwise-report-${report.household_id}-${report.reporting_period}.md`
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="dashboard ai-assistant-page">
      <section className="welcome-section">
        <div>
          <p className="welcome-tag">GENERATIVE AI (MEMBER 3)</p>
          <h1>AI Energy Assistant</h1>
          <p>Ask questions, get evidence-backed tips, and generate monthly reports.</p>
        </div>

        <div className="ai-controls">
          <select
            className="analytics-select"
            value={householdId}
            onChange={(e) => setHouseholdId(e.target.value)}
          >
            <option value="IN_HOME_001">IN_HOME_001</option>
            <option value="IN_HOME_002">IN_HOME_002</option>
            <option value="IN_HOME_003">IN_HOME_003</option>
            <option value="UCI_HOUSEHOLD_1">UCI_HOUSEHOLD_1</option>
          </select>
          <input
            className="tariff-input"
            type="number"
            min="1"
            step="0.5"
            value={tariff}
            onChange={(e) => setTariff(e.target.value)}
            title="Tariff (INR/kWh)"
          />
          {isMockAi !== null && (
            <span className={isMockAi ? 'badge-mock' : 'badge-live'}>
              {isMockAi ? 'Mock AI' : 'Live Gemini'}
            </span>
          )}
        </div>
      </section>

      {!authUser && (
        <div className="auth-prompt-banner">
          <AlertCircle size={18} />
          <span>Sign in to chat with your live Backend + Gemini AI service.</span>
          <button type="button" onClick={onRequireAuth}>
            Sign In / Register
          </button>
        </div>
      )}

      {error && (
        <div className="ai-error-banner">
          <AlertCircle size={18} />
          <span>{error}</span>
        </div>
      )}

      <div className="ai-tabs">
        <button
          className={tab === 'chat' ? 'active' : ''}
          onClick={() => setTab('chat')}
          type="button"
        >
          <Bot size={16} /> AI Chat
        </button>
        <button
          className={tab === 'recommendations' ? 'active' : ''}
          onClick={() => setTab('recommendations')}
          type="button"
        >
          <Lightbulb size={16} /> AI Recommendations
        </button>
        <button
          className={tab === 'report' ? 'active' : ''}
          onClick={() => setTab('report')}
          type="button"
        >
          <FileText size={16} /> Monthly Report
        </button>
      </div>

      {tab === 'chat' && (
        <div className="ai-chat-layout">
          <div className="panel ai-chat-panel">
            <div className="ai-sample-chips">
              {SAMPLE_PROMPTS.map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  onClick={() => handleSend(prompt)}
                  disabled={chatLoading}
                >
                  <Sparkles size={13} /> {prompt}
                </button>
              ))}
            </div>

            <div className="ai-chat-messages">
              {messages.length === 0 ? (
                <div className="ai-chat-empty">
                  <Bot size={32} />
                  <p>Ask anything about {householdId}&apos;s electricity usage.</p>
                </div>
              ) : (
                messages.map((msg, idx) => (
                  <div key={idx} className={`ai-msg ${msg.role}`}>
                    <div className="ai-msg-bubble">
                      <p>{msg.content}</p>
                    </div>
                  </div>
                ))
              )}
              {chatLoading && (
                <div className="ai-msg assistant">
                  <div className="ai-msg-bubble">Thinking...</div>
                </div>
              )}
            </div>

            <form
              className="ai-chat-input-row"
              onSubmit={(e) => {
                e.preventDefault()
                handleSend()
              }}
            >
              <input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask about peak hours, bill cost, or trends..."
                disabled={chatLoading}
              />
              <button type="submit" disabled={chatLoading || !input.trim()}>
                <Send size={17} /> Send
              </button>
            </form>
          </div>

          {metrics && (
            <div className="panel ai-metrics-panel">
              <h3>Verified Consumption Metrics</h3>
              <p className="ai-metrics-sub">
                Computed deterministically from dataset ({metrics.data_quality?.source_dataset})
              </p>
              <div className="ai-metric-row">
                <span>Total Usage</span>
                <strong>{metrics.overall?.total_kwh} kWh</strong>
              </div>
              <div className="ai-metric-row">
                <span>Daily Average</span>
                <strong>{metrics.overall?.average_daily_kwh} kWh</strong>
              </div>
              <div className="ai-metric-row">
                <span>Trend</span>
                <strong>{metrics.trend_direction}</strong>
              </div>
              {metrics.tariff_estimate && (
                <div className="ai-metric-row">
                  <span>Estimated Cost</span>
                  <strong>
                    {metrics.tariff_estimate.currency}{' '}
                    {metrics.tariff_estimate.estimated_total_cost}
                  </strong>
                </div>
              )}
              {metrics.peak_hours?.length > 0 && (
                <div className="ai-metric-row">
                  <span>Top Peak Hour</span>
                  <strong>{metrics.peak_hours[0].hour}:00</strong>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {tab === 'recommendations' && (
        <div className="panel">
          <div className="panel-header">
            <div>
              <h3>AI-Generated Recommendations</h3>
              <p>Backed by {householdId} consumption data</p>
            </div>
            <button
              className="complete-button"
              onClick={handleLoadRecommendations}
              disabled={recsLoading}
              type="button"
            >
              {recsLoading ? 'Generating...' : 'Generate AI Tips'}
            </button>
          </div>

          <div className="ai-recs-grid">
            {aiRecs.map((rec, idx) => (
              <div key={idx} className="recommendation-card panel">
                <div className="recommendation-content">
                  <div className="recommendation-title">
                    <h3>{rec.title}</h3>
                    <span className={`priority ${rec.priority}`}>{rec.priority}</span>
                  </div>
                  <p>{rec.description}</p>
                  <p className="ai-evidence">
                    <strong>Evidence:</strong> {rec.supporting_evidence}
                  </p>
                  <p className="ai-action">
                    <strong>Action:</strong> {rec.suggested_action}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === 'report' && (
        <div className="panel">
          <div className="panel-header">
            <div>
              <h3>Monthly Energy Report</h3>
              <p>Structured report with Markdown export</p>
            </div>
            <div className="ai-controls">
              <input
                className="tariff-input"
                type="number"
                value={reportYear}
                onChange={(e) => setReportYear(e.target.value)}
              />
              <input
                className="tariff-input"
                type="number"
                min="1"
                max="12"
                value={reportMonth}
                onChange={(e) => setReportMonth(e.target.value)}
              />
              <button
                className="complete-button"
                onClick={handleGenerateReport}
                disabled={reportLoading}
                type="button"
              >
                {reportLoading ? 'Generating...' : 'Generate Report'}
              </button>
              {report?.markdown_report && (
                <button
                  className="complete-button"
                  onClick={downloadMarkdown}
                  type="button"
                >
                  <Download size={15} /> Export .md
                </button>
              )}
            </div>
          </div>

          {report && (
            <div className="ai-report-body">
              <h4>Period: {report.reporting_period}</h4>
              <p>{report.executive_summary}</p>
              <div className="ai-report-stats">
                <div>
                  <span>Total</span>
                  <strong>{report.total_consumption_kwh} kWh</strong>
                </div>
                <div>
                  <span>Daily Avg</span>
                  <strong>{report.average_daily_consumption_kwh} kWh</strong>
                </div>
                {report.estimated_electricity_cost && (
                  <div>
                    <span>Estimated Cost</span>
                    <strong>
                      {report.estimated_electricity_cost.currency}{' '}
                      {report.estimated_electricity_cost.estimated_total_cost}
                    </strong>
                  </div>
                )}
              </div>
              <p className="ai-report-conclusion">{report.conclusion}</p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
