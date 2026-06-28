import React, { useRef, useState } from 'react'
import { Upload, AlertCircle, RefreshCw, X } from 'lucide-react'

export default function UploadModal({ open, onClose, onUpload, loading, error, clearError }) {
  const [isDragging, setIsDragging] = useState(false)
  const fileInputRef = useRef(null)

  if (!open) return null

  const handleDragOver = (e) => {
    e.preventDefault()
    setIsDragging(true)
  }
  const handleDragLeave = () => setIsDragging(false)

  const handleDrop = (e) => {
    e.preventDefault()
    setIsDragging(false)
    const file = e.dataTransfer.files?.[0]
    if (file) onUpload(file)
  }

  const triggerFileInput = () => fileInputRef.current?.click()

  const handleOverlayClick = (e) => {
    if (e.target === e.currentTarget && !loading) onClose()
  }

  return (
    <div className="modal-overlay" onClick={handleOverlayClick}>
      <div className="glass-panel modal-card" role="dialog" aria-modal="true" aria-labelledby="upload-modal-title">
        <div className="modal-header">
          <h2 id="upload-modal-title">Analyze a Statement</h2>
          <button className="icon-button" onClick={onClose} aria-label="Close" disabled={loading}>
            <X size={18} />
          </button>
        </div>

        <p className="text-muted modal-subtitle">
          Drop a bank statement PDF and the agent pipeline will sanitize it, extract transactions, and build your report.
        </p>

        <div
          className="upload-drag-area"
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={triggerFileInput}
          style={{ borderColor: isDragging ? 'var(--color-primary)' : undefined }}
        >
          <input
            type="file"
            ref={fileInputRef}
            onChange={(e) => {
              const file = e.target.files?.[0]
              if (file) onUpload(file)
              e.target.value = ''
            }}
            style={{ display: 'none' }}
            accept=".pdf"
          />

          {loading ? (
            <div>
              <RefreshCw className="badge-status-processing spin" size={32} />
              <p className="upload-title">Uploading…</p>
            </div>
          ) : (
            <div>
              <Upload size={32} className="upload-icon" />
              <p className="upload-title">Drag &amp; drop a bank statement PDF</p>
              <p className="upload-subtitle">or click to browse files</p>
            </div>
          )}
        </div>

        {error && (
          <div className="upload-error" role="alert">
            <AlertCircle size={14} />
            <span>{error}</span>
            <button className="link-button" onClick={clearError}>Dismiss</button>
          </div>
        )}
      </div>
    </div>
  )
}
