"""Слой доступа к данным (CRUD-операции поверх SQLAlchemy ORM)."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas


# ---------- Users ----------
def create_user(db: Session, data: schemas.UserCreate) -> models.User:
    user: models.User = models.User(name=data.name, email=data.email)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user(db: Session, user_id: int) -> models.User | None:
    return db.get(models.User, user_id)


def list_users(db: Session) -> list[models.User]:
    return list(db.scalars(select(models.User)))


# ---------- Properties ----------
def create_property(db: Session, data: schemas.PropertyCreate) -> models.Property:
    prop: models.Property = models.Property(**data.model_dump())
    db.add(prop)
    db.commit()
    db.refresh(prop)
    return prop


def get_property(db: Session, property_id: int) -> models.Property | None:
    return db.get(models.Property, property_id)


def list_properties(db: Session, only_active: bool = True) -> list[models.Property]:
    stmt = select(models.Property)
    if only_active:
        stmt = stmt.where(models.Property.is_active.is_(True))
    return list(db.scalars(stmt))


def search_properties(db: Session, q: schemas.SearchQuery) -> list[models.Property]:
    """Атрибутивная фильтрация (без гео — гео накладывается в роутере)."""
    stmt = select(models.Property).where(models.Property.is_active.is_(True))
    if q.deal_type:
        stmt = stmt.where(models.Property.deal_type == q.deal_type)
    if q.property_type:
        stmt = stmt.where(models.Property.property_type == q.property_type)
    if q.price_min is not None:
        stmt = stmt.where(models.Property.price >= q.price_min)
    if q.price_max is not None:
        stmt = stmt.where(models.Property.price <= q.price_max)
    if q.rooms is not None:
        stmt = stmt.where(models.Property.rooms == q.rooms)
    if q.city:
        stmt = stmt.where(models.Property.city == q.city)
    return list(db.scalars(stmt))


# ---------- Views ----------
def add_view(db: Session, data: schemas.ViewCreate) -> models.ViewHistory:
    view: models.ViewHistory = models.ViewHistory(**data.model_dump())
    db.add(view)
    db.commit()
    db.refresh(view)
    return view


def all_interactions(db: Session) -> list[tuple[int, int, float]]:
    """Сводные неявные отклики для обучения рекомендателя.

    Просмотры берутся с их весами, добавление в избранное — с повышенным
    весом (3.0), как более сильный сигнал интереса.
    """
    interactions: list[tuple[int, int, float]] = []
    for v in db.scalars(select(models.ViewHistory)):
        interactions.append((v.user_id, v.property_id, v.weight))
    for f in db.scalars(select(models.Favorite)):
        interactions.append((f.user_id, f.property_id, 3.0))
    return interactions


def user_seen_property_ids(db: Session, user_id: int) -> set[int]:
    seen: set[int] = set()
    for v in db.scalars(select(models.ViewHistory).where(models.ViewHistory.user_id == user_id)):
        seen.add(v.property_id)
    for f in db.scalars(select(models.Favorite).where(models.Favorite.user_id == user_id)):
        seen.add(f.property_id)
    return seen


def last_viewed_property(db: Session, user_id: int) -> models.Property | None:
    stmt = (select(models.ViewHistory)
            .where(models.ViewHistory.user_id == user_id)
            .order_by(models.ViewHistory.viewed_at.desc()))
    last: models.ViewHistory | None = db.scalars(stmt).first()
    return last.property if last else None


# ---------- Favorites ----------
def add_favorite(db: Session, data: schemas.FavoriteCreate) -> models.Favorite:
    exists: models.Favorite | None = db.scalars(
        select(models.Favorite).where(
            models.Favorite.user_id == data.user_id,
            models.Favorite.property_id == data.property_id,
        )
    ).first()
    if exists:
        return exists
    fav: models.Favorite = models.Favorite(**data.model_dump())
    db.add(fav)
    db.commit()
    db.refresh(fav)
    return fav


def list_favorites(db: Session, user_id: int) -> list[models.Property]:
    stmt = select(models.Favorite).where(models.Favorite.user_id == user_id)
    return [f.property for f in db.scalars(stmt)]


# ---------- Preferences ----------
def upsert_preference(db: Session, user_id: int,
                      data: schemas.PreferenceIn) -> models.UserPreference:
    pref: models.UserPreference | None = db.scalars(
        select(models.UserPreference).where(models.UserPreference.user_id == user_id)
    ).first()
    if pref is None:
        pref = models.UserPreference(user_id=user_id, **data.model_dump())
        db.add(pref)
    else:
        for key, value in data.model_dump().items():
            setattr(pref, key, value)
    db.commit()
    db.refresh(pref)
    return pref
