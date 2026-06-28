import React from 'react'
import { statusLabel } from '../constants'

export default function StatusDot({ status }) {
  const cls =
    status === 'completed' ? 'status-dot-completed' : status === 'failed' ? 'status-dot-failed' : 'status-dot-progress'

  return <span className={`status-dot ${cls}`} title={statusLabel(status)} aria-label={statusLabel(status)} />
}
