from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db

router = APIRouter(prefix="/api/users", tags=["users"])


@router.post("", response_model=schemas.UserOut, status_code=201)
def create_user(data: schemas.UserCreate, db: Session = Depends(get_db)):
    return crud.create_user(db, data)


@router.get("", response_model=list[schemas.UserOut])
def list_users(db: Session = Depends(get_db)):
    return crud.list_users(db)


@router.get("/{user_id}", response_model=schemas.UserOut)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(404, "Пользователь не найден")
    return user


@router.put("/{user_id}/preferences", response_model=schemas.PreferenceOut)
def set_preferences(user_id: int, data: schemas.PreferenceIn, db: Session = Depends(get_db)):
    if not crud.get_user(db, user_id):
        raise HTTPException(404, "Пользователь не найден")
    return crud.upsert_preference(db, user_id, data)
