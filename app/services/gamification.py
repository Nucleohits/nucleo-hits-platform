from datetime import datetime, UTC
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.entities import Mission, UserBadge, UserMission, UserStats

XP_ACTIONS = {"comment": 5, "reaction": 1, "follow": 2, "activity": 3}


def level_from_xp(xp: int) -> int:
    level = 1
    threshold = 20
    while xp >= threshold:
        level += 1
        threshold += level * 20
    return level


def get_or_create_stats(db: Session, user_id):
    stats = db.get(UserStats, user_id)
    if not stats:
        stats = UserStats(user_id=user_id)
        db.add(stats)
        db.flush()
    return stats


def award_xp(db: Session, user_id, action: str) -> UserStats:
    stats = get_or_create_stats(db, user_id)
    amount = XP_ACTIONS.get(action, 0)
    stats.xp += amount
    stats.level = level_from_xp(stats.xp)
    update_streak(stats)
    update_missions(db, user_id, action)
    db.flush()
    return stats


def update_streak(stats: UserStats) -> None:
    now = datetime.now(UTC).replace(tzinfo=None)
    if stats.last_activity_at is None:
        stats.streak_days = 1
    else:
        days = (now.date() - stats.last_activity_at.date()).days
        if days == 1:
            stats.streak_days += 1
        elif days > 1:
            stats.streak_days = 1
    stats.last_activity_at = now


def update_missions(db: Session, user_id, action: str) -> None:
    missions = db.scalars(select(Mission).where(Mission.active.is_(True))).all()
    for mission in missions:
        target = mission.criteria.get("action")
        needed = int(mission.criteria.get("count", 0))
        if target != action:
            continue
        um = db.scalars(
            select(UserMission).where(UserMission.user_id == user_id, UserMission.mission_id == mission.id)
        ).first()
        if not um:
            um = UserMission(user_id=user_id, mission_id=mission.id, progress={"count": 0})
            db.add(um)
        if um.completed_at:
            continue
        count = int(um.progress.get("count", 0)) + 1
        um.progress = {"count": count}
        if count >= needed:
            um.completed_at = datetime.utcnow()
            stats = get_or_create_stats(db, user_id)
            stats.xp += mission.xp_reward
            stats.level = level_from_xp(stats.xp)
            badge = db.scalars(select(UserBadge).where(UserBadge.user_id == user_id)).first()
            if not badge:
                # Optional badge assignment placeholder; seed creates matching badge IDs externally.
                pass
