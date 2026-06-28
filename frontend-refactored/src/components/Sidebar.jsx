import React from 'react'
import { FileText, LogOut, Plus, Trash2 } from 'lucide-react'
import StatusDot from './StatusDot'

export default function Sidebar({ statements, selectedId, onSelect, onDelete, onNewStatement, onLogout, loading }) {
  return (
    <aside className="sidebar">
      <div>
        <div className="sidebar-brand">
          <span className="sidebar-brand-emoji">📊</span>
          <h2 className="gradient-text sidebar-brand-title">WealthLens AI</h2>
        </div>

        <button className="btn btn-primary btn-block sidebar-new-btn" onClick={onNewStatement}>
          <Plus size={16} /> New Statement
        </button>

        <div className="sidebar-section">
          <h3 className="sidebar-section-title">Bank Statements</h3>

          <div className="sidebar-list">
            {loading && statements.length === 0 && (
              <div className="sidebar-empty">Loading…</div>
            )}

            {statements.map((s) => (
              <div key={s.id} className={`sidebar-item ${selectedId === s.id ? 'sidebar-item-active' : ''}`}>
                <button className="sidebar-item-main" onClick={() => onSelect(s.id)} title={s.filename}>
                  <FileText size={16} />
                  <span className="sidebar-item-name">{s.filename}</span>
                </button>
                <StatusDot status={s.status} />
                <button
                  className="icon-button sidebar-item-delete"
                  onClick={() => onDelete(s.id)}
                  aria-label={`Delete ${s.filename}`}
                  title="Delete statement"
                >
                  <Trash2 size={14} />
                </button>
              </div>
            ))}

            {!loading && statements.length === 0 && (
              <div className="sidebar-empty">No statements uploaded yet.</div>
            )}
          </div>
        </div>
      </div>

      <div>
        <button onClick={onLogout} className="btn btn-secondary btn-block">
          <LogOut size={16} /> Sign Out
        </button>
      </div>
    </aside>
  )
}
