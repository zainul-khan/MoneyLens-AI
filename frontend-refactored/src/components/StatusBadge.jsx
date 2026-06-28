import React from 'react'
import { statusLabel } from '../constants'

export default function StatusBadge({ status }) {
  const cls =
    status === 'completed' ? 'badge-status-completed' : status === 'failed' ? 'badge-status-failed' : 'badge-status-progress'

  return <span className={`badge ${cls}`}>{statusLabel(status)}</span>
}
