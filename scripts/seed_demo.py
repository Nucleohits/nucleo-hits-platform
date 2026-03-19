from sqlalchemy import select
from app.db.session import SessionLocal
from app.models.entities import Badge, Mission, User
from app.services.ingestion import ingest_events

MISSIONS = [
    ("follow_3", "Follow 3 objects", "Follow 3 objects", 25, {"action": "follow", "count": 3}),
    ("comment_5", "Comment 5 times", "Write 5 comments", 30, {"action": "comment", "count": 5}),
    ("react_10", "React 10 times", "React to 10 posts", 20, {"action": "reaction", "count": 10}),
]
BADGES = [
    ("pathfinder", "Pathfinder", "Completed your first mission"),
]


def main() -> None:
    db = SessionLocal()
    try:
        for handle in ["nova", "orion", "lyra"]:
            if not db.scalars(select(User).where(User.handle == handle)).first():
                db.add(User(handle=handle, display_name=handle.title()))
        for code, name, desc in BADGES:
            if not db.scalars(select(Badge).where(Badge.code == code)).first():
                db.add(Badge(code=code, name=name, description=desc))
        for code, title, desc, xp_reward, criteria in MISSIONS:
            if not db.scalars(select(Mission).where(Mission.code == code)).first():
                db.add(
                    Mission(
                        code=code,
                        title=title,
                        description=desc,
                        xp_reward=xp_reward,
                        criteria=criteria,
                        active=True,
                    )
                )
        db.commit()
        ingest_events(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
