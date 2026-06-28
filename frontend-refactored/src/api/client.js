// Base API URL — configurable via .env (VITE_API_BASE_URL), falls back to local dev default.
export const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api'

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

async function request(path, { token, method = 'GET', body, isForm = false, onUnauthorized } = {}) {
  const headers = {}
  if (token) headers['Authorization'] = `Bearer ${token}`
  if (body && !isForm) headers['Content-Type'] = 'application/json'

  let res
  try {
    res = await fetch(`${API_BASE}${path}`, {
      method,
      headers,
      body: isForm ? body : body ? JSON.stringify(body) : undefined,
    })
  } catch (err) {
    throw new ApiError('Could not reach the server. Check your connection and try again.', 0)
  }

  if (res.status === 401) {
    onUnauthorized?.()
    throw new ApiError('Your session has expired. Please sign in again.', 401)
  }

  // 204 No Content (e.g. delete) has no body to parse.
  let data = null
  if (res.status !== 204) {
    try {
      data = await res.json()
    } catch {
      // Non-JSON or empty body — leave data as null.
    }
  }

  if (!res.ok) {
    throw new ApiError(data?.detail || `Request failed (${res.status})`, res.status)
  }
  return data
}

export const api = {
  register: (email, password) =>
    request('/auth/register', { method: 'POST', body: { email, password } }),

  login: (email, password) =>
    request('/auth/login', { method: 'POST', body: { email, password } }),

  listStatements: (token, onUnauthorized) =>
    request('/statements/', { token, onUnauthorized }),

  getStatement: (token, id, onUnauthorized) =>
    request(`/statements/${id}`, { token, onUnauthorized }),

  uploadStatement: (token, file, onUnauthorized) => {
    const formData = new FormData()
    formData.append('file', file)
    return request('/statements/upload', { token, method: 'POST', body: formData, isForm: true, onUnauthorized })
  },

  reprocessStatement: (token, id, onUnauthorized) =>
    request(`/statements/${id}/reprocess`, { token, method: 'POST', onUnauthorized }),

  deleteStatement: (token, id, onUnauthorized) =>
    request(`/statements/${id}`, { token, method: 'DELETE', onUnauthorized }),

  getReport: (token, statementId, onUnauthorized) =>
    request(`/reports/statement/${statementId}`, { token, onUnauthorized }),
}
