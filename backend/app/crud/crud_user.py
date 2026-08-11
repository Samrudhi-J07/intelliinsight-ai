from typing import Any, Optional
from sqlalchemy.orm import Session
from app.crud.base import CRUDBase
from app.models.user import User
from pydantic import BaseModel

class UserCreate(BaseModel):
    username: str
    email: str
    password_hash: str
    role: str

class UserUpdate(BaseModel):
    username: Optional[str]
    email: Optional[str]
    password_hash: Optional[str]
    role: Optional[str]
    is_active: Optional[bool]

class CRUDUser(CRUDBase[User, UserCreate, UserUpdate]):
    def get_by_email(self, db: Session, *, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email).first()

user = CRUDUser(User)
