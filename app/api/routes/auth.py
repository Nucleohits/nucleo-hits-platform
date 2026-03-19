from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import db_dep
from app.core.config import get_settings
from app.models.entities import User
from app.schemas.common import TokenResponse
from app.services.security import create_access_token

router = APIRouter(tags=["auth"])


@router.post("/dev/login", response_model=TokenResponse)
def dev_login(handle: str, db: Session = Depends(db_dep)):
    settings = get_settings()
    if settings.env != "dev":
        raise HTTPException(status_code=403, detail="Dev login disabled")
    user = db.query(User).filter(User.handle == handle).first()
    if not user:
        user = User(handle=handle, display_name=handle)
        db.add(user)
        db.commit()
    return TokenResponse(access_token=create_access_token(handle))
