from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.entities import User
from app.services.security import decode_token

bearer = HTTPBearer(auto_error=False)


def db_dep(db: Session = Depends(get_db)) -> Session:
    return db


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    if not creds:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Auth required")
    try:
        payload = decode_token(creds.credentials)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=401, detail="Invalid token") from exc
    handle = payload.get("sub")
    user = db.query(User).filter(User.handle == handle).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user
