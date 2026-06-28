import React from 'react'
import { Award, PiggyBank } from 'lucide-react'

function scoreColor(score) {
  if (score > 75) return 'var(--color-success)'
  if (score > 50) return 'var(--color-warning)'
  return 'var(--color-danger)'
}

export default function OverviewCard({ report }) {
  const color = scoreColor(report.health_score)
  const surplus = Number(report.investment_readiness?.monthly_surplus) || 0
  const advice = report.investment_readiness?.investment_advice || ''

  return (
    <div className="overview-grid">
      <div className="overview-score" style={{ borderColor: 'var(--panel-border)' }}>
        <p className="overview-label">Health Score</p>
        <div className="score-circle-wrapper" style={{ borderColor: color }}>
          <span className="score-value" style={{ color }}>{report.health_score}</span>
        </div>
      </div>

      <div className="overview-summary">
        <div className="overview-summary-item">
          <Award size={18} style={{ color: 'var(--color-primary)' }} />
          <div>
            <p className="overview-summary-label">Status</p>
            <p className="overview-summary-value">{report.investment_readiness?.status || 'Processing'} for Investment</p>
          </div>
        </div>
        <div className="overview-summary-item">
          <PiggyBank size={18} style={{ color: 'var(--color-success)' }} />
          <div>
            <p className="overview-summary-label">Savings Margin</p>
            <p className="overview-summary-value">${surplus.toLocaleString()} / month</p>
          </div>
        </div>
      </div>

      <div className="overview-advice">
        <p>"{advice.slice(0, 140)}{advice.length > 140 ? '…' : ''}"</p>
      </div>
    </div>
  )
}
