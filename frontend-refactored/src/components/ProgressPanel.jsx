import React from 'react'
import { RefreshCw } from 'lucide-react'
import { PIPELINE_STAGES, statusLabel } from '../constants'

export default function ProgressPanel({ status, timedOut }) {
  const stageIndex = Math.max(0, PIPELINE_STAGES.indexOf(status))
  const pct = Math.round(((stageIndex + 1) / PIPELINE_STAGES.length) * 100)

  if (timedOut) {
    return (
      <div className="progress-panel">
        <p className="text-muted">
          This is taking longer than usual. The pipeline may still finish — refresh in a bit, or try reprocessing if it
          doesn't.
        </p>
      </div>
    )
  }

  return (
    <div className="progress-panel">
      <RefreshCw className="spin progress-spinner" size={24} />
      <p className="progress-label">{statusLabel(status)}…</p>
      <div className="progress-track">
        <div className="progress-fill" style={{ width: `${pct}%` }} />
      </div>
      <p className="text-muted progress-hint">
        The multi-agent pipeline is sanitizing PII, extracting transactions, and computing metrics. This usually takes
        15–20 seconds.
      </p>
    </div>
  )
}
