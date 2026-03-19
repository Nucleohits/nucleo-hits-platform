import hashlib
import json
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.models.entities import (
    Event,
    EventType,
    Follow,
    NotificationOutbox,
    Post,
    SourceType,
    SpaceObject,
    ObjectType,
)
from app.services.summarizer import RuleBasedSummarizer


class BaseConnector:
    source: SourceType

    def fetch(self) -> list[dict]:
        raise NotImplementedError


class MockMPCConnector(BaseConnector):
    source = SourceType.mpc

    def fetch(self) -> list[dict]:
        return [
            {
                "object_name": "C/2024 A1",
                "object_type": "comet",
                "event_type": "observation",
                "observed_at": datetime.utcnow().isoformat(),
                "key_fact": "magnitude 8.2",
            }
        ]


class MockJPLConnector(BaseConnector):
    source = SourceType.nasa_jpl

    def fetch(self) -> list[dict]:
        return [
            {
                "object_name": "(99942) Apophis",
                "object_type": "neo",
                "event_type": "orbit_update",
                "observed_at": datetime.utcnow().isoformat(),
                "key_fact": "perihelion refined",
            }
        ]


def dedupe_hash(source: str, payload: dict) -> str:
    core = {
        "source": source,
        "object_name": payload.get("object_name"),
        "event_type": payload.get("event_type"),
        "observed_at": payload.get("observed_at"),
        "key_fact": payload.get("key_fact"),
    }
    raw = json.dumps(core, sort_keys=True)
    return hashlib.sha256(raw.encode()).hexdigest()


def _parse_object_type(value: str | None) -> ObjectType:
    if not value:
        return ObjectType.other
    try:
        return ObjectType(value)
    except ValueError:
        return ObjectType.other


def _parse_event_type(value: str | None) -> EventType:
    if not value:
        return EventType.other
    try:
        return EventType(value)
    except ValueError:
        return EventType.other


def ingest_events(db: Session, connectors: list[BaseConnector] | None = None) -> int:
    connectors = connectors or [MockMPCConnector(), MockJPLConnector()]
    summarizer = RuleBasedSummarizer()
    inserted = 0
    for connector in connectors:
        for raw in connector.fetch():
            h = dedupe_hash(connector.source.value, raw)
            if db.scalars(select(Event).where(Event.hash_dedupe == h)).first():
                continue
            obj = db.scalars(
                select(SpaceObject).where(SpaceObject.canonical_name == raw["object_name"])
            ).first()
            if not obj:
                obj = SpaceObject(
                    canonical_name=raw["object_name"],
                    object_type=_parse_object_type(raw.get("object_type")),
                    source_tags={connector.source.value: True},
                )
                db.add(obj)
                db.flush()
            normalized = {
                "object_name": obj.canonical_name,
                "event_type": _parse_event_type(raw.get("event_type")).value,
                "key_fact": raw.get("key_fact"),
            }
            pt, en = summarizer.summarize(normalized)
            event = Event(
                object_id=obj.id,
                source=connector.source,
                event_type=_parse_event_type(raw.get("event_type")),
                observed_at=datetime.fromisoformat(raw["observed_at"]),
                raw_payload=raw,
                normalized=normalized,
                summary_pt=pt,
                summary_en=en,
                confidence=1.0,
                hash_dedupe=h,
            )
            db.add(event)
            db.flush()
            post = Post(event_id=event.id, author_user_id=None, title=f"{obj.canonical_name} update", body_md=en)
            db.add(post)
            followers = db.scalars(select(Follow).where(Follow.object_id == obj.id)).all()
            for f in followers:
                db.add(
                    NotificationOutbox(
                        user_id=f.user_id,
                        object_id=obj.id,
                        event_id=event.id,
                        payload={"title": post.title, "summary": en},
                    )
                )
            inserted += 1
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
    return inserted
