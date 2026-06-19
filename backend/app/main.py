"""Точка входа приложения FastAPI.

Собирает маршрутизаторы, настраивает CORS и при старте создаёт таблицы БД.
Документация OpenAPI доступна по адресу /docs (Swagger UI) и /redoc.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app.routers import maps, properties, recommendations, users, views

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Рекомендательная система недвижимости",
    description="Сервис подбора недвижимости на основе предпочтений пользователя: "
                "коллаборативная фильтрация, анализ истории просмотров, "
                "геопространственный поиск, интеграция с Яндекс.Картами.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router)
app.include_router(properties.router)
app.include_router(views.router)
app.include_router(recommendations.router)
app.include_router(maps.router)


@app.get("/api/health", tags=["system"])
def health():
    """Проверка работоспособности сервиса."""
    return {"status": "ok", "service": "realty-recommender", "version": "1.0.0"}
