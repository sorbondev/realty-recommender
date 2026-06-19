# Рекомендательная система недвижимости

Сервис подбора объектов недвижимости на основе предпочтений пользователя.
Реализованы коллаборативная фильтрация по истории просмотров,
геопространственный поиск и интеграция с Яндекс.Картами.

> Курсовой проект по дисциплине «Технологии и методы программирования».
> Стек: **Python + FastAPI + React + PostgreSQL**.

## Возможности

- Каталог объектов недвижимости (аренда/продажа) с фильтрами.
- **Персональные рекомендации** методом item-based коллаборативной фильтрации
  по неявным откликам (просмотры, избранное); контентный фолбэк для холодного старта.
- **Геопространственный поиск** — отбор объектов в радиусе вокруг точки.
- **Интеграция с Яндекс.Картами** (геокодер + карта); работает в демо-режиме без ключа.
- REST API с автодокументацией OpenAPI (Swagger UI).
- Тесты (pytest), контейнеризация (Docker Compose), статический анализ (Bandit).

## Архитектура

```mermaid
flowchart LR
    U[Пользователь] -->|HTTP| FE[React SPA<br/>Vite + nginx]
    FE -->|REST /api| BE[FastAPI<br/>backend]
    BE --> SR[Сервис рекомендаций<br/>numpy / scipy]
    BE --> SG[Геосервис<br/>geopy]
    BE --> SY[Яндекс.Карты<br/>геокодер]
    BE -->|SQLAlchemy ORM| DB[(PostgreSQL)]
    SY -.демо-режим.-> STUB[Заглушка координат]
```

Слои бэкенда: `routers` (контроллеры) → `services` (бизнес-логика подбора и
гео) и `crud` (доступ к данным) → `models` (ORM) → база данных. DTO-схемы
(`schemas`) валидируют вход/выход.

## Модель данных (ER)

```mermaid
erDiagram
    USERS ||--o{ VIEW_HISTORY : "смотрит"
    USERS ||--o{ FAVORITES : "сохраняет"
    USERS ||--o| USER_PREFERENCES : "имеет"
    PROPERTIES ||--o{ VIEW_HISTORY : "просматривается"
    PROPERTIES ||--o{ FAVORITES : "в избранном"
    USERS { int id PK; string name; string email }
    PROPERTIES { int id PK; string title; float price; int rooms; float latitude; float longitude }
    VIEW_HISTORY { int id PK; int user_id FK; int property_id FK; float weight }
    FAVORITES { int id PK; int user_id FK; int property_id FK }
    USER_PREFERENCES { int id PK; int user_id FK; float price_max; float radius_km }
```

## Сценарий рекомендаций (sequence)

```mermaid
sequenceDiagram
    actor U as Пользователь
    participant FE as React
    participant API as FastAPI
    participant REC as Рекомендатель
    participant DB as PostgreSQL
    U->>FE: открывает объект
    FE->>API: POST /api/views
    API->>DB: сохранить просмотр
    FE->>API: GET /api/recommendations/{id}
    API->>DB: выгрузить взаимодействия
    API->>REC: fit() + recommend()
    REC-->>API: top-K объектов со score
    API-->>FE: список рекомендаций
    FE-->>U: лента «Рекомендуем вам»
```

## Запуск

### Через Docker Compose (рекомендуется)

```bash
docker compose up --build
# frontend: http://localhost:3000
# backend (Swagger): http://localhost:8000/docs
```

### Локально (без Docker)

Бэкенд:
```bash
cd backend
pip install -r requirements.txt
python -m app.seed          # засев демо-данных (SQLite по умолчанию)
uvicorn app.main:app --reload
```

Фронтенд:
```bash
cd frontend
npm install
npm run dev                 # http://localhost:5173
```

## Тестирование и анализ кода

```bash
cd backend
pytest -q                   # модульные и интеграционные тесты
bandit -r app -c bandit.yaml  # статический анализ безопасности (SAST)
```

## Интеграция с Яндекс.Картами

По умолчанию карта работает в демо-режиме (координаты выдаёт заглушка).
Чтобы включить настоящие Яндекс.Карты, получите ключ на
`https://developer.tech.yandex.ru/` и укажите его:

```bash
export YANDEX_MAPS_API_KEY=ваш_ключ
docker compose up --build
```

## Структура репозитория

```
realty/
├── backend/            # FastAPI-приложение
│   ├── app/
│   │   ├── routers/    # REST-эндпоинты
│   │   ├── services/   # рекомендатель, гео, Яндекс.Карты
│   │   ├── models.py   # ORM-модели
│   │   ├── crud.py     # доступ к данным
│   │   └── main.py     # точка входа
│   ├── alembic/        # миграции схемы БД
│   └── tests/          # pytest
├── frontend/           # React (Vite)
├── docs/               # диаграммы (PlantUML/Mermaid)
└── docker-compose.yml
```

## Git Flow

Используется ветвление: `main` (стабильные релизы) ← `develop` (интеграция) ←
`feature/*` (отдельные функции). Коммиты — семантические:
`feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`.
