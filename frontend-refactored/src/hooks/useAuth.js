import { useState, useEffect, useCallback } from 'react'
import { api } from '../api/client'

export function useAuth() {
  const [token, setToken] = useState(() => localStorage.getItem('token') || '')
  const [authError, setAuthError] = useState('')
  const [authLoading, setAuthLoading] = useState(false)

  useEffect(() => {
    if (token) localStorage.setItem('token', token)
    else localStorage.removeItem('token')
  }, [token])

  const login = useCallback(async (email, password) => {
    setAuthError('')
    setAuthLoading(true)
    try {
      const data = await api.login(email, password)
      setToken(data.access_token)
      return true
    } catch (err) {
      setAuthError(err.message)
      return false
    } finally {
      setAuthLoading(false)
    }
  }, [])

  const register = useCallback(async (email, password) => {
    setAuthError('')
    setAuthLoading(true)
    try {
      await api.register(email, password)
      const data = await api.login(email, password)
      setToken(data.access_token)
      return true
    } catch (err) {
      setAuthError(err.message)
      return false
    } finally {
      setAuthLoading(false)
    }
  }, [])

  // Used both for the "Sign Out" button and for automatic logout on an expired/invalid token.
  const logout = useCallback(() => {
    setToken('')
  }, [])

  return { token, authError, authLoading, login, register, logout }
}
