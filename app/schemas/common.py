from datetime import datetime
from uuid import UUID
from pydantic import BaseModel


class Page(BaseModel):
    page: int = 1
    page_size: int = 20


class Message(BaseModel):
    detail: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: UUID
    handle: str
    display_name: str
    avatar_url: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True
