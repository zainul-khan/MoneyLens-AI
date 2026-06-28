import React, { useState } from 'react'
import { useAuth } from './hooks/useAuth'
import { useStatements } from './hooks/useStatements'
import AuthScreen from './components/AuthScreen'
import Sidebar from './components/Sidebar'
import UploadModal from './components/UploadModal'
import EmptyState from './components/EmptyState'
import StatementDetail from './components/StatementDetail'
import { Plus } from 'lucide-react'

export default function App() {
  const { token, authError, authLoading, login, register, logout } = useAuth()
  const [uploadModalOpen, setUploadModalOpen] = useState(false)

  const {
    statements,
    statementsLoading,
    selectedStatement,
    selectStatement,
    report,
    reportLoading,
    uploadLoading,
    uploadError,
    setUploadError,
    uploadStatement,
    reprocessStatement,
    deleteStatement,
    pollTimedOut,
  } = useStatements(token, logout)

  if (!token) {
    return <AuthScreen onLogin={login} onRegister={register} authError={authError} authLoading={authLoading} />
  }

  const openUploadModal = () => {
    setUploadError('')
    setUploadModalOpen(true)
  }

  const handleUpload = async (file) => {
    const ok = await uploadStatement(file)
    if (ok) setUploadModalOpen(false)
  }

  return (
    <div className="app-container">
      <Sidebar
        statements={statements}
        selectedId={selectedStatement?.id}
        onSelect={selectStatement}
        onDelete={deleteStatement}
        onNewStatement={openUploadModal}
        onLogout={logout}
        loading={statementsLoading}
      />

      <main className="main-content">
        <header className="main-header">
          <div>
            <h1 className="main-title">Financial Dashboard</h1>
            <p className="text-muted">Welcome back to WealthLens AI</p>
          </div>
          <button className="btn btn-primary" onClick={openUploadModal}>
            <Plus size={16} /> New Statement
          </button>
        </header>

        {selectedStatement ? (
          <StatementDetail
            statement={selectedStatement}
            report={report}
            reportLoading={reportLoading}
            pollTimedOut={pollTimedOut}
            onRetry={reprocessStatement}
          />
        ) : (
          <EmptyState hasStatements={statements.length > 0} onNewStatement={openUploadModal} />
        )}
      </main>

      <UploadModal
        open={uploadModalOpen}
        onClose={() => setUploadModalOpen(false)}
        onUpload={handleUpload}
        loading={uploadLoading}
        error={uploadError}
        clearError={() => setUploadError('')}
      />
    </div>
  )
}
