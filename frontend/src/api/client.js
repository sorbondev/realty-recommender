// Тонкий клиент REST API. Базовый префикс /api проксируется на FastAPI.
const BASE = '/api'

async function request(path, options = {}) {
  const resp = await fetch(BASE + path, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!resp.ok) throw new Error(`API ${resp.status}: ${path}`)
  return resp.status === 204 ? null : resp.json()
}

export const api = {
  listProperties: () => request('/properties'),
  search: (query) => request('/properties/search', { method: 'POST', body: JSON.stringify(query) }),
  recommendations: (userId) => request(`/recommendations/${userId}`),
  recordView: (userId, propertyId) =>
    request('/views', { method: 'POST', body: JSON.stringify({ user_id: userId, property_id: propertyId }) }),
  addFavorite: (userId, propertyId) =>
    request('/favorites', { method: 'POST', body: JSON.stringify({ user_id: userId, property_id: propertyId }) }),
  users: () => request('/users'),
  mapConfig: () => request('/maps/config'),
}
