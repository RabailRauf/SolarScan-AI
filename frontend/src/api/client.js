// S1-5: API client with CSRF protection
const API_BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

async function getCsrfToken() {
  const res = await fetch(API_BASE + '/api/auth/csrf/', {
    credentials: 'include',
  })

  if (!res.ok) {
    throw new Error('Could not obtain CSRF token')
  }

  const data = await res.json()
  return data.csrfToken
}

async function request(method, path, body, isForm) {
  const options = {
    method,
    credentials: 'include',
    headers: {},
  }

  if (!['GET', 'HEAD', 'OPTIONS'].includes(method.toUpperCase())) {
    options.headers['X-CSRFToken'] = await getCsrfToken()
  }

  if (body !== undefined && body !== null) {
    if (isForm) {
      options.body = body
    } else {
      options.headers['Content-Type'] = 'application/json'
      options.body = JSON.stringify(body)
    }
  }

  const res = await fetch(API_BASE + path, options)
  let data = null
  const text = await res.text()

  if (text) {
    try {
      data = JSON.parse(text)
    } catch (e) {
      data = { detail: text }
    }
  }

  if (!res.ok) {
    const err = new Error((data && data.detail) || 'Request failed')
    err.status = res.status
    err.data = data
    throw err
  }

  return data
}

export const api = {
  get: (path) => request('GET', path),
  post: (path, body, isForm) => request('POST', path, body, isForm),
  put: (path, body) => request('PUT', path, body),
  del: (path) => request('DELETE', path),
}

export { API_BASE }