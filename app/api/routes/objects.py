from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import db_dep, get_current_user
from app.models.entities import Event, Follow, SpaceObject, User
from app.services.gamification import award_xp

router = APIRouter(tags=["objects"])


@router.get("/objects")
def list_objects(
    type: str | None = None,
    q: str | None = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(db_dep),
):
    stmt = select(SpaceObject).order_by(SpaceObject.created_at.desc())
    if type:
        stmt = stmt.where(SpaceObject.object_type == type)
    if q:
        stmt = stmt.where(SpaceObject.canonical_name.ilike(f"%{q}%"))
    items = db.scalars(stmt.offset((page - 1) * page_size).limit(page_size)).all()
    return items


@router.get("/objects/{object_id}")
def get_object(object_id: UUID, db: Session = Depends(db_dep)):
    obj = db.get(SpaceObject, object_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Object not found")
    return obj


@router.get("/objects/{object_id}/events")
def object_events(
    object_id: UUID,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(db_dep),
):
    events = db.scalars(
        select(Event)
        .where(Event.object_id == object_id)
        .order_by(Event.observed_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return events


@router.post("/objects/{object_id}/follow")
def follow_object(
    object_id: UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(db_dep),
):
    if not db.get(SpaceObject, object_id):
        raise HTTPException(status_code=404, detail="Object not found")
    existing = db.scalars(
        select(Follow).where(Follow.user_id == user.id, Follow.object_id == object_id)
    ).first()
    if existing:
        return {"ok": True, "idempotent": True}
    db.add(Follow(user_id=user.id, object_id=object_id))
    award_xp(db, user.id, "follow")
    db.commit()
    return {"ok": True, "idempotent": False}


@router.delete("/objects/{object_id}/follow")
def unfollow_object(
    object_id: UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(db_dep),
):
    existing = db.scalars(
        select(Follow).where(Follow.user_id == user.id, Follow.object_id == object_id)
    ).first()
    if existing:
        db.delete(existing)
        db.commit()
    return {"ok": True}


@router.get("/me/follows")
def my_follows(
    page: int = 1,
    page_size: int = 20,
    user: User = Depends(get_current_user),
    db: Session = Depends(db_dep),
):
    rows = (
        db.execute(
            select(SpaceObject)
            .join(Follow, SpaceObject.id == Follow.object_id)
            .where(Follow.user_id == user.id)
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        .scalars()
        .all()
    )
    return rows
