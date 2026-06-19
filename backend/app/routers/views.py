from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db

router = APIRouter(prefix="/api", tags=["interactions"])


@router.post("/views", status_code=201)
def record_view(data: schemas.ViewCreate, db: Session = Depends(get_db)):
    """Зафиксировать просмотр объекта — пополняет историю для рекомендаций."""
    if not crud.get_user(db, data.user_id):
        raise HTTPException(404, "Пользователь не найден")
    if not crud.get_property(db, data.property_id):
        raise HTTPException(404, "Объект не найден")
    crud.add_view(db, data)
    return {"status": "ok"}


@router.post("/favorites", status_code=201)
def add_favorite(data: schemas.FavoriteCreate, db: Session = Depends(get_db)):
    if not crud.get_property(db, data.property_id):
        raise HTTPException(404, "Объект не найден")
    crud.add_favorite(db, data)
    return {"status": "ok"}


@router.get("/users/{user_id}/favorites", response_model=list[schemas.PropertyOut])
def list_favorites(user_id: int, db: Session = Depends(get_db)):
    return crud.list_favorites(db, user_id)
