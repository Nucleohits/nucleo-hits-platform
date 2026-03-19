from datetime import datetime
from uuid import UUID
from pydantic import BaseModel


class FeedItem(BaseModel):
    post_id: UUID
    event_id: UUID
    object_id: UUID
    object_name: str
    object_type: str
    source: str
    event_type: str
    title: str
    body_md: str
    created_at: datetime


class CommentCreate(BaseModel):
    body_md: str


class ReactionCreate(BaseModel):
    reaction_type: str
