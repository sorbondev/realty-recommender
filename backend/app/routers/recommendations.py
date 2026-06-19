"""Маршрут выдачи персональных рекомендаций."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.config import settings
from app.database import get_db
from app.services.recommender import CollaborativeRecommender, content_based_fallback

router = APIRouter(prefix="/api/recommendations", tags=["recommendations"])


@router.get("/{user_id}", response_model=list[schemas.PropertyWithScore])
def recommend(user_id: int, top_k: int | None = None, db: Session = Depends(get_db)):
    """Подобрать объекты недвижимости под пользователя.

    Основной метод — item-based коллаборативная фильтрация по истории
    просмотров и избранному. При недостатке данных применяется контентный
    фолбэк по последнему просмотренному объекту (или по предпочтениям).
    """
    user: models.User | None = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(404, "Пользователь не найден")

    top_k = top_k or settings.recommender_top_k
    interactions: list[tuple[int, int, float]] = crud.all_interactions(db)
    seen: set[int] = crud.user_seen_property_ids(db, user_id)

    recommender: CollaborativeRecommender = (
        CollaborativeRecommender(settings.recommender_min_interactions).fit(interactions)
    )
    ranked: list[tuple[int, float]] = recommender.recommend(user_id, top_k=top_k)

    results: list[schemas.PropertyWithScore] = []
    if ranked:
        for property_id, score in ranked:
            prop: models.Property | None = crud.get_property(db, property_id)
            if not prop:
                continue
            row: schemas.PropertyWithScore = schemas.PropertyWithScore.model_validate(prop)
            row.score = score
            row.reason = "Похоже на объекты, которые вы смотрели"
            results.append(row)
        return results

    # --- Холодный старт: контентный фолбэк ---
    anchor: models.Property | None = crud.last_viewed_property(db, user_id)
    candidates: list[models.Property] = [
        p for p in crud.list_properties(db) if p.id not in seen
    ]
    if anchor:
        for property_id, score in content_based_fallback(anchor, candidates, top_k):
            prop = crud.get_property(db, property_id)
            row = schemas.PropertyWithScore.model_validate(prop)
            row.score = score
            row.reason = "Похоже на последний просмотренный объект"
            results.append(row)
    else:
        # Совсем нет истории — отдаём популярные/новые объекты.
        for prop in candidates[:top_k]:
            row = schemas.PropertyWithScore.model_validate(prop)
            row.reason = "Популярные предложения"
            results.append(row)
    return results
