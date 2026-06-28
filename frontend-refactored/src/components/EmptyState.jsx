import React from 'react'
import { FileText, Plus } from 'lucide-react'

export default function EmptyState({ hasStatements, onNewStatement }) {
  return (
    <div className="glass-panel empty-state">
      <FileText size={36} className="empty-state-icon" />
      {hasStatements ? (
        <>
          <h2>Pick a statement to view its report</h2>
          <p className="text-muted">Select one from the list on the left, or analyze a new one.</p>
        </>
      ) : (
        <>
          <h2>No statements yet</h2>
          <p className="text-muted">Upload a bank statement PDF to get your first financial health report.</p>
        </>
      )}
      <button className="btn btn-primary" onClick={onNewStatement}>
        <Plus size={16} /> Analyze a Statement
      </button>
    </div>
  )
}
