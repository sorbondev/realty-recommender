import React from 'react'

const fmt = (n) => new Intl.NumberFormat('ru-RU').format(Math.round(n))

export default function PropertyCard({ item, onView, onFavorite }) {
  const dealLabel = item.deal_type === 'rent' ? '₽/мес' : '₽'
  return (
    <div className="card" onClick={() => onView?.(item)}>
      <div className="card__img">{item.property_type === 'flat' ? '🏢'
        : item.property_type === 'house' ? '🏡'
        : item.property_type === 'room' ? '🚪' : '🏬'}</div>
      <div className="card__body">
        <div className="card__price">{fmt(item.price)} {dealLabel}</div>
        <div className="card__title">{item.title}</div>
        <div className="card__meta">
          <span>{item.rooms} комн.</span>
          <span>{item.area} м²</span>
          <span>{item.floor} эт.</span>
        </div>
        <div className="card__addr">м. {item.metro} · {item.address}</div>
        {item.distance_km != null && (
          <div className="card__dist">📍 {item.distance_km} км от центра поиска</div>
        )}
        {item.score > 0 && (
          <div className="card__score" title={item.reason}>★ релевантность {item.score}</div>
        )}
        <button className="card__fav" onClick={(e) => { e.stopPropagation(); onFavorite?.(item) }}>
          ♥ В избранное
        </button>
      </div>
    </div>
  )
}
