import React from 'react'
import { AlertCircle, RefreshCw } from 'lucide-react'

export default function FailedPanel({ onRetry }) {
  return (
    <div className="failed-panel">
      <AlertCircle size={20} />
      <div>
        <p>Processing failed. Make sure the uploaded file is a standard, text-based bank statement PDF.</p>
        <button className="btn btn-secondary failed-retry-btn" onClick={onRetry}>
          <RefreshCw size={14} /> Retry processing
        </button>
      </div>
    </div>
  )
}
