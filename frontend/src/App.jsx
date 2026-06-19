import React, { useEffect, useState } from 'react'
import { api } from './api/client.js'
import Filters from './components/Filters.jsx'
import PropertyCard from './components/PropertyCard.jsx'
import MapView from './components/MapView.jsx'
import Recommendations from './components/Recommendations.jsx'

export default function App() {
  const [items, setItems] = useState([])
  const [recs, setRecs] = useState([])
  const [userId, setUserId] = useState(1)
  const [users, setUsers] = useState([])
  const [loading, setLoading] = useState(false)

  const loadAll = async () => {
    setLoading(true)
    try {
      const [props, us] = await Promise.all([api.listProperties(), api.users()])
      setItems(props)
      setUsers(us)
    } finally { setLoading(false) }
  }

  const loadRecs = async (uid) => {
    try { setRecs(await api.recommendations(uid)) } catch { setRecs([]) }
  }

  useEffect(() => { loadAll() }, [])
  useEffect(() => { loadRecs(userId) }, [userId])

  const onSearch = async (query) => {
    setLoading(true)
    try { setItems(await api.search(query)) } finally { setLoading(false) }
  }

  // Просмотр объекта фиксируется в истории и обновляет рекомендации.
  const onView = async (item) => {
    try { await api.recordView(userId, item.id); loadRecs(userId) } catch {}
  }
  const onFavorite = async (item) => {
    try { await api.addFavorite(userId, item.id); loadRecs(userId) } catch {}
  }

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">🏠 ПодборНедвижимости</div>
        <div className="user-switch">
          Пользователь:
          <select value={userId} onChange={(e) => setUserId(Number(e.target.value))}>
            {users.map((u) => <option key={u.id} value={u.id}>{u.name}</option>)}
          </select>
        </div>
      </header>

      <Filters onSearch={onSearch} />
      <Recommendations items={recs} onView={onView} onFavorite={onFavorite} />

      <div className="layout">
        <main className="results">
          <h2>Найдено объектов: {items.length}</h2>
          {loading ? <div className="loader">Загрузка…</div> : (
            <div className="grid">
              {items.map((it) => (
                <PropertyCard key={it.id} item={it} onView={onView} onFavorite={onFavorite} />
              ))}
            </div>
          )}
        </main>
        <aside className="side"><MapView items={items} /></aside>
      </div>
    </div>
  )
}
