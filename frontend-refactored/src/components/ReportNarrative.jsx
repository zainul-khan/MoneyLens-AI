import React from 'react'
import ReactMarkdown from 'react-markdown'
import { FileText } from 'lucide-react'

export default function ReportNarrative({ markdown }) {
  return (
    <div className="glass-panel report-markdown">
      <h2 className="report-narrative-title">
        <FileText size={22} style={{ color: 'var(--color-primary)' }} /> AI Personal Financial Report
      </h2>
      <ReactMarkdown>{markdown}</ReactMarkdown>
    </div>
  )
}
