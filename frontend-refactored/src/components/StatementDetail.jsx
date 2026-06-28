import React from 'react'
import StatusBadge from './StatusBadge'
import ProgressPanel from './ProgressPanel'
import FailedPanel from './FailedPanel'
import OverviewCard from './OverviewCard'
import RiskAlertCard from './RiskAlertCard'
import ReportNarrative from './ReportNarrative'
import { SpendingPieChart, BudgetBarChart } from './ReportCharts'
import TransactionsTable from './TransactionsTable'
import { isInProgress } from '../constants'

export default function StatementDetail({ statement, report, reportLoading, pollTimedOut, onRetry }) {
  const inProgress = isInProgress(statement.status)

  return (
    <div className="statement-detail">
      <div className="glass-panel statement-header-card">
        <div className="statement-header-top">
          <div>
            <div className="statement-title-row">
              <h2 className="statement-filename">{statement.filename}</h2>
              <StatusBadge status={statement.status} />
            </div>
            <p className="text-muted statement-uploaded-at">
              Uploaded on {new Date(statement.created_at).toLocaleString()}
            </p>
          </div>
        </div>

        {inProgress && <ProgressPanel status={statement.status} timedOut={pollTimedOut} />}
        {statement.status === 'failed' && <FailedPanel onRetry={() => onRetry(statement.id)} />}
        {statement.status === 'completed' && report && <OverviewCard report={report} />}
        {statement.status === 'completed' && !report && reportLoading && (
          <p className="text-muted progress-hint">Loading report…</p>
        )}
      </div>

      {statement.status === 'completed' && report && (
        <RiskAlertCard riskAlert={report.risk_alert} />
      )}

      {statement.status === 'completed' && report && (
        <div className="statement-body-grid">
          <ReportNarrative markdown={report.full_report_markdown} />

          <div className="statement-side-col">
            <SpendingPieChart report={report} />
            <BudgetBarChart report={report} />
            <TransactionsTable transactions={statement.transactions || []} />
          </div>
        </div>
      )}
    </div>
  )
}