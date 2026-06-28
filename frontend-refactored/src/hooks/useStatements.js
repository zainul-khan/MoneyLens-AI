import { useState, useEffect, useRef, useCallback } from 'react'
import { api } from '../api/client'
import { isInProgress } from '../constants'

const POLL_INTERVAL_MS = 3000
const MAX_POLL_MS = 3 * 60 * 1000 // safety cutoff so a stuck pipeline doesn't poll forever

export function useStatements(token, onUnauthorized) {
  const [statements, setStatements] = useState([])
  const [statementsLoading, setStatementsLoading] = useState(false)
  const [selectedId, setSelectedId] = useState(null)
  const [report, setReport] = useState(null)
  const [reportLoading, setReportLoading] = useState(false)
  const [uploadLoading, setUploadLoading] = useState(false)
  const [uploadError, setUploadError] = useState('')
  const [pollTimedOut, setPollTimedOut] = useState(false)

  const pollingRef = useRef(null)
  const pollStartRef = useRef(null)

  const selectedStatement = statements.find((s) => s.id === selectedId) || null

  const fetchStatements = useCallback(async () => {
    if (!token) return
    setStatementsLoading(true)
    try {
      const data = await api.listStatements(token, onUnauthorized)
      setStatements(data)
    } catch (err) {
      console.error('Failed to fetch statements', err)
    } finally {
      setStatementsLoading(false)
    }
  }, [token, onUnauthorized])

  // Load the list whenever we have a token; clear everything on logout.
  useEffect(() => {
    if (token) {
      fetchStatements()
    } else {
      setStatements([])
      setSelectedId(null)
      setReport(null)
    }
  }, [token, fetchStatements])

  const fetchReport = useCallback(
    async (statementId) => {
      setReportLoading(true)
      try {
        const data = await api.getReport(token, statementId, onUnauthorized)
        setReport(data)
      } catch (err) {
        console.error('Failed to fetch report', err)
        setReport(null)
      } finally {
        setReportLoading(false)
      }
    },
    [token, onUnauthorized]
  )

  const refreshStatement = useCallback(
    async (id) => {
      try {
        const data = await api.getStatement(token, id, onUnauthorized)
        setStatements((prev) => prev.map((s) => (s.id === id ? data : s)))
        return data
      } catch (err) {
        console.error('Failed to refresh statement', err)
        return null
      }
    },
    [token, onUnauthorized]
  )

  // Poll while the selected statement is anywhere in the pipeline (not just the
  // initial "processing" status — there are several intermediate stages before
  // it reaches "completed" or "failed").
  useEffect(() => {
    const clear = () => {
      if (pollingRef.current) {
        clearInterval(pollingRef.current)
        pollingRef.current = null
      }
    }
    clear()
    setPollTimedOut(false)

    if (!selectedStatement || !isInProgress(selectedStatement.status)) return clear

    pollStartRef.current = Date.now()
    pollingRef.current = setInterval(async () => {
      if (Date.now() - pollStartRef.current > MAX_POLL_MS) {
        clear()
        setPollTimedOut(true)
        return
      }
      const updated = await refreshStatement(selectedStatement.id)
      if (updated && !isInProgress(updated.status)) {
        clear()
        if (updated.status === 'completed') fetchReport(updated.id)
      }
    }, POLL_INTERVAL_MS)

    return clear
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedStatement?.id, selectedStatement?.status])

  useEffect(() => {
    return () => {
      if (pollingRef.current) clearInterval(pollingRef.current)
    }
  }, [])

  const selectStatement = useCallback(
    (id) => {
      setSelectedId(id)
      setReport(null)
      const s = statements.find((x) => x.id === id)
      if (s && s.status === 'completed') fetchReport(id)
    },
    [statements, fetchReport]
  )

  const clearSelection = useCallback(() => {
    setSelectedId(null)
    setReport(null)
  }, [])

  const uploadStatement = useCallback(
    async (file) => {
      setUploadLoading(true)
      setUploadError('')
      try {
        const data = await api.uploadStatement(token, file, onUnauthorized)
        setStatements((prev) => [data, ...prev])
        setSelectedId(data.id)
        setReport(null)
        return true
      } catch (err) {
        setUploadError(err.message)
        return false
      } finally {
        setUploadLoading(false)
      }
    },
    [token, onUnauthorized]
  )

  const reprocessStatement = useCallback(
    async (id) => {
      try {
        const data = await api.reprocessStatement(token, id, onUnauthorized)
        setStatements((prev) => prev.map((s) => (s.id === id ? { ...s, status: data.status } : s)))
        setReport(null)
      } catch (err) {
        console.error('Failed to reprocess statement', err)
      }
    },
    [token, onUnauthorized]
  )

  const deleteStatement = useCallback(
    async (id) => {
      try {
        await api.deleteStatement(token, id, onUnauthorized)
        setStatements((prev) => prev.filter((s) => s.id !== id))
        if (selectedId === id) clearSelection()
      } catch (err) {
        console.error('Failed to delete statement', err)
      }
    },
    [token, onUnauthorized, selectedId, clearSelection]
  )

  return {
    statements,
    statementsLoading,
    selectedStatement,
    selectStatement,
    clearSelection,
    report,
    reportLoading,
    uploadLoading,
    uploadError,
    setUploadError,
    uploadStatement,
    reprocessStatement,
    deleteStatement,
    pollTimedOut,
  }
}
