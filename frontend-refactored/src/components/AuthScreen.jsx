import React, { useState } from 'react'
import { AlertCircle } from 'lucide-react'

export default function AuthScreen({ onLogin, onRegister, authError, authLoading }) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [isRegistering, setIsRegistering] = useState(false)

  const handleSubmit = (e) => {
    e.preventDefault()
    if (isRegistering) onRegister(email, password)
    else onLogin(email, password)
  }

  return (
    <div className="auth-container">
      <div className="glass-panel auth-card">
        <div className="auth-brand">
          <span className="auth-brand-emoji">📊</span>
          <h2 className="gradient-text auth-brand-title">WealthLens AI</h2>
          <p className="text-muted">Personal Financial Health Assistant</p>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="email">Email Address</label>
            <input
              type="email"
              id="email"
              className="form-control"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              autoComplete="email"
              required
            />
          </div>
          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              type="password"
              id="password"
              className="form-control"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete={isRegistering ? 'new-password' : 'current-password'}
              required
            />
          </div>

          {authError && (
            <div className="auth-error">
              <AlertCircle size={16} /> {authError}
            </div>
          )}

          <button type="submit" className="btn btn-primary btn-block" disabled={authLoading}>
            {authLoading ? 'Please wait…' : isRegistering ? 'Create Account' : 'Sign In'}
          </button>
        </form>

        <div className="auth-switch">
          <span className="text-muted">
            {isRegistering ? 'Already have an account? ' : 'New to WealthLens? '}
          </span>
          <button type="button" className="link-button gradient-text" onClick={() => setIsRegistering(!isRegistering)}>
            {isRegistering ? 'Sign In' : 'Create Account'}
          </button>
        </div>
      </div>
    </div>
  )
}
