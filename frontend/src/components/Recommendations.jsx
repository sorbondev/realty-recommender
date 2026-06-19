import React from 'react'
import PropertyCard from './PropertyCard.jsx'

// Блок персональных рекомендаций. Получает уже загруженный список и
// показывает его отдельной лентой с пояснением механизма подбора.
export default function Recommendations({ items, onView, onFavorite }) {
  if (!items?.length) return null
  return (
    <section className="recs">
      <h2>Рекомендуем вам</h2>
      <p className="recs__hint">
        Подобрано по истории просмотров методом коллаборативной фильтрации
      </p>
      <div className="grid">
        {items.map((it) => (
          <PropertyCard key={it.id} item={it} onView={onView} onFavorite={onFavorite} />
        ))}
      </div>
    </section>
  )
}
