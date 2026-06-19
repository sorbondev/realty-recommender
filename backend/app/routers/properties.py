from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.database import get_db
from app.services.geo import within_radius

router = APIRouter(prefix="/api/properties", tags=["properties"])


@router.post("", response_model=schemas.PropertyOut, status_code=201)
def create_property(data: schemas.PropertyCreate, db: Session = Depends(get_db)):
    return crud.create_property(db, data)


@router.get("", response_model=list[schemas.PropertyOut])
def list_properties(db: Session = Depends(get_db)):
    return crud.list_properties(db)


@router.get("/{property_id}", response_model=schemas.PropertyOut)
def get_property(property_id: int, db: Session = Depends(get_db)):
    prop: models.Property | None = crud.get_property(db, property_id)
    if not prop:
        raise HTTPException(404, "Объект не найден")
    return prop


@router.post("/search", response_model=list[schemas.PropertyWithScore])
def search(q: schemas.SearchQuery, db: Session = Depends(get_db)):
    """Поиск с атрибутивной и геопространственной фильтрацией.

    Если заданы center_lat/center_lon/radius_km — результаты ограничиваются
    радиусом и сортируются по близости (поле distance_km).
    """
    items: list[models.Property] = crud.search_properties(db, q)
    if q.center_lat is not None and q.center_lon is not None and q.radius_km:
        pairs: list[tuple[object, float]] = within_radius(
            items, q.center_lat, q.center_lon, q.radius_km
        )
        out: list[schemas.PropertyWithScore] = []
        for prop, dist in pairs[: q.limit]:
            row: schemas.PropertyWithScore = schemas.PropertyWithScore.model_validate(prop)
            row.distance_km = dist
            out.append(row)
        return out
    return [schemas.PropertyWithScore.model_validate(p) for p in items[: q.limit]]
