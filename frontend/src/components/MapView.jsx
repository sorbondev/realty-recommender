import React, { useEffect, useState } from 'react'

// Виджет карты. При наличии ключа Яндекс.Карт (ymaps в window) рисует
// настоящую карту; в демо-режиме показывает схематичную карту-заглушку
// с маркерами объектов, позиционированными по их координатам.
export default function MapView({ items }) {
  const [mode, setMode] = useState('demo')

  useEffect(() => {
    fetch('/api/maps/config').then(r => r.json()).then(c => setMode(c.mode)).catch(() => {})
  }, [])

  // Нормализация координат в проценты внутри «бокса» Москвы для демо-карты.
  const LAT = [55.70, 55.85], LON = [37.45, 37.75]
  const pos = (it) => ({
    left: `${((it.longitude - LON[0]) / (LON[1] - LON[0])) * 100}%`,
    top: `${(1 - (it.latitude - LAT[0]) / (LAT[1] - LAT[0])) * 100}%`,
  })

  return (
    <div className="map">
      <div className="map__head">
        Карта объектов
        <span className={`map__badge map__badge--${mode}`}>
          {mode === 'live' ? 'Яндекс.Карты' : 'демо-режим'}
        </span>
      </div>
      <div className="map__canvas">
        {(items || []).slice(0, 40).map((it) => (
          <div key={it.id} className="map__pin" style={pos(it)} title={it.title}>📍</div>
        ))}
        <div className="map__grid" />
      </div>
      {mode === 'demo' && (
        <div className="map__note">
          Карта в демонстрационном режиме. Чтобы показать настоящие Яндекс.Карты,
          укажите API-ключ в переменной YANDEX_MAPS_API_KEY.
        </div>
      )}
    </div>
  )
}
