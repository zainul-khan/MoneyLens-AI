// The backend pipeline moves a statement through several intermediate statuses
// before it lands on a terminal one. The UI only needs to treat "completed" and
// "failed" as final — everything else is "still working", just at a different stage.
export const STATUS_LABELS = {
  processing: 'Queued',
  pii_redaction: 'Redacting personal details',
  extracting_transactions: 'Extracting transactions',
  analyzing_spending: 'Analyzing spending',
  calculating_metrics: 'Calculating metrics',
  generating_report: 'Generating report',
  completed: 'Completed',
  failed: 'Failed',
}

export const PIPELINE_STAGES = [
  'processing',
  'pii_redaction',
  'extracting_transactions',
  'analyzing_spending',
  'calculating_metrics',
  'generating_report',
]

export function isInProgress(status) {
  return status !== 'completed' && status !== 'failed'
}

export function statusLabel(status) {
  return STATUS_LABELS[status] || status
}

export const CHART_COLORS = [
  '#6366f1', '#06b6d4', '#10b981', '#f59e0b',
  '#8b5cf6', '#f43f5e', '#ec4899', '#3b82f6', '#9ca3af',
]
