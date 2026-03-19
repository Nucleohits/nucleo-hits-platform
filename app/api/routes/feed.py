from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.api.deps import db_dep, get_current_user
from app.models.entities import (
    Comment,
    Event,
    NotificationOutbox,
    NotificationStatus,
    Post,
    Reaction,
    ReactionType,
    SpaceObject,
    User,
    UserStats,
)
from app.schemas.feed import CommentCreate, ReactionCreate
from app.services.gamification import award_xp

router = APIRouter(tags=["feed"])


@router.get("/feed")
def get_feed(
    object_type: str | None = None,
    source: str | None = None,
    event_type: str | None = None,
    q: str | None = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(db_dep),
):
    stmt = (
        select(Post, Event, SpaceObject)
        .join(Event, Post.event_id == Event.id)
        .join(SpaceObject, SpaceObject.id == Event.object_id)
        .order_by(Post.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    if object_type:
        stmt = stmt.where(SpaceObject.object_type == object_type)
    if source:
        stmt = stmt.where(Event.source == source)
    if event_type:
        stmt = stmt.where(Event.event_type == event_type)
    if q:
        stmt = stmt.where(or_(Post.title.ilike(f"%{q}%"), Post.body_md.ilike(f"%{q}%")))

    rows = db.execute(stmt).all()
    data = [
        {
            "post_id": post.id,
            "event_id": event.id,
            "object_id": event.object_id,
            "object_name": obj.canonical_name,
            "object_type": obj.object_type.value,
            "source": event.source.value,
            "event_type": event.event_type.value,
            "title": post.title,
            "body_md": post.body_md,
            "created_at": post.created_at,
        }
        for post, event, obj in rows
    ]
    return {"items": data, "page": page, "page_size": page_size}


@router.post("/posts/{post_id}/comments")
def create_comment(
    post_id: UUID,
    payload: CommentCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(db_dep),
):
    if not db.get(Post, post_id):
        raise HTTPException(status_code=404, detail="Post not found")
    comment = Comment(post_id=post_id, user_id=user.id, body_md=payload.body_md)
    db.add(comment)
    award_xp(db, user.id, "comment")
    db.commit()
    return {"id": comment.id}


@router.get("/posts/{post_id}/comments")
def list_comments(
    post_id: UUID,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(db_dep),
):
    items = db.scalars(
        select(Comment)
        .where(Comment.post_id == post_id)
        .order_by(Comment.created_at)
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return [{"id": c.id, "body_md": c.body_md, "user_id": c.user_id, "created_at": c.created_at} for c in items]


@router.post("/posts/{post_id}/reactions")
def react(
    post_id: UUID,
    payload: ReactionCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(db_dep),
):
    try:
        reaction_type = ReactionType(payload.reaction_type)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Invalid reaction_type") from exc

    existing = db.scalars(
        select(Reaction).where(
            Reaction.post_id == post_id,
            Reaction.user_id == user.id,
            Reaction.reaction_type == reaction_type,
        )
    ).first()
    if existing:
        return {"id": existing.id, "idempotent": True}

    reaction = Reaction(post_id=post_id, user_id=user.id, reaction_type=reaction_type)
    db.add(reaction)
    award_xp(db, user.id, "reaction")
    db.commit()
    return {"id": reaction.id, "idempotent": False}


@router.get("/me/notifications")
def my_notifications(user: User = Depends(get_current_user), db: Session = Depends(db_dep)):
    items = db.scalars(
        select(NotificationOutbox)
        .where(
            NotificationOutbox.user_id == user.id,
            NotificationOutbox.status == NotificationStatus.pending,
        )
        .order_by(NotificationOutbox.created_at.desc())
    ).all()
    return [{"id": n.id, "payload": n.payload, "status": n.status.value, "created_at": n.created_at} for n in items]


@router.get("/leaderboard")
def leaderboard(db: Session = Depends(db_dep)):
    rows = db.execute(
        select(User.handle, UserStats.xp, UserStats.level)
        .join(UserStats, User.id == UserStats.user_id)
        .order_by(UserStats.xp.desc())
        .limit(20)
    ).all()
    return [{"handle": h, "xp": xp, "level": level} for h, xp, level in rows]


@router.get("/me/stats")
def me_stats(user: User = Depends(get_current_user), db: Session = Depends(db_dep)):
    s = db.get(UserStats, user.id) or UserStats(user_id=user.id)
    return {"xp": s.xp, "level": s.level, "streak_days": s.streak_days, "last_activity_at": s.last_activity_at}


@router.post("/me/activity")
def me_activity(user: User = Depends(get_current_user), db: Session = Depends(db_dep)):
    stats = award_xp(db, user.id, "activity")
    db.commit()
    return {"xp": stats.xp, "level": stats.level, "streak_days": stats.streak_days}
