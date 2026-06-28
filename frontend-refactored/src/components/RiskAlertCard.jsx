import React from 'react'
import { AlertTriangle, ShieldCheck } from 'lucide-react'

function riskColor(level) {
    if (level === 'High') return 'var(--color-danger)'
    if (level === 'Medium') return 'var(--color-warning)'
    if (level === 'Low') return 'var(--color-secondary)'
    return 'var(--color-success)'
}

export default function RiskAlertCard({ riskAlert }) {
    if (!riskAlert) return null

    const hasRisk = riskAlert.has_risk
    const flagged = riskAlert.flagged_transactions || []
    const resources = riskAlert.support_resources || []
    const color = riskColor(riskAlert.overall_risk_level)

    return (
        <div className={`glass-panel risk-card ${hasRisk ? 'risk-card-alert' : 'risk-card-healthy'}`} style={{ borderColor: hasRisk ? color : undefined }}>
            <div className="risk-card-header">
                {hasRisk ? (
                    <AlertTriangle size={20} style={{ color }} />
                ) : (
                    <ShieldCheck size={20} style={{ color: 'var(--color-success)' }} />
                )}
                <h3 className="risk-card-title">Gambling &amp; Vulnerable Spending Check</h3>
                {hasRisk && (
                    <span className="badge" style={{ background: `${color}22`, color }}>
                        {riskAlert.overall_risk_level} Risk
                    </span>
                )}
            </div>

            <p className="risk-card-message">{riskAlert.alert_message}</p>

            {hasRisk && flagged.length > 0 && (
                <div className="risk-flagged-list">
                    {flagged.map((item, i) => (
                        <div key={i} className="risk-flagged-item">
                            <span className="badge risk-flag-type" style={{ background: `${riskColor(item.risk_level)}22`, color: riskColor(item.risk_level) }}>
                                {item.flag_type}
                            </span>
                            <div className="risk-flagged-body">
                                <p className="risk-flagged-desc">
                                    {item.description} <span className="text-muted">— ${Number(item.amount).toFixed(2)}</span>
                                </p>
                                <p className="text-muted risk-flagged-reason">{item.reasoning}</p>
                            </div>
                        </div>
                    ))}
                </div>
            )}

            {hasRisk && resources.length > 0 && (
                <div className="risk-resources">
                    <p className="risk-resources-label">Support resources</p>
                    <p className="risk-resources-text">{resources.join(' · ')}</p>
                </div>
            )}
        </div>
    )
}