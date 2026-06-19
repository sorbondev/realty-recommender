import React, { useState } from 'react'

const EMPTY = { deal_type: 'rent', property_type: '', price_min: '', price_max: '', rooms: '', radius_km: '' }

export default function Filters({ onSearch }) {
  const [f, setF] = useState(EMPTY)
  const upd = (k) => (e) => setF({ ...f, [k]: e.target.value })

  const submit = () => {
    const q = { deal_type: f.deal_type || null }
    if (f.property_type) q.property_type = f.property_type
    if (f.price_min) q.price_min = Number(f.price_min)
    if (f.price_max) q.price_max = Number(f.price_max)
    if (f.rooms) q.rooms = Number(f.rooms)
    if (f.radius_km) {
      q.center_lat = 55.751244; q.center_lon = 37.618423; q.radius_km = Number(f.radius_km)
    }
    onSearch(q)
  }

  return (
    <div className="filters">
      <select value={f.deal_type} onChange={upd('deal_type')}>
        <option value="rent">Аренда</option>
        <option value="sale">Продажа</option>
      </select>
      <select value={f.property_type} onChange={upd('property_type')}>
        <option value="">Любой тип</option>
        <option value="flat">Квартира</option>
        <option value="room">Комната</option>
        <option value="house">Дом</option>
        <option value="commercial">Коммерческая</option>
      </select>
      <input placeholder="Цена от" value={f.price_min} onChange={upd('price_min')} type="number" />
      <input placeholder="Цена до" value={f.price_max} onChange={upd('price_max')} type="number" />
      <select value={f.rooms} onChange={upd('rooms')}>
        <option value="">Комнат</option>
        <option value="1">1</option><option value="2">2</option>
        <option value="3">3</option><option value="4">4</option>
      </select>
      <input placeholder="Радиус, км (от центра)" value={f.radius_km} onChange={upd('radius_km')} type="number" />
      <button className="btn-primary" onClick={submit}>Найти</button>
    </div>
  )
}
