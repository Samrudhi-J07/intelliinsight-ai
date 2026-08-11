import logging
from sqlalchemy.orm import Session
from app.db.session import SessionLocal, engine
from app.db.base import Base
from app.crud.crud_user import user
from app.crud.crud_user import UserCreate

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_db(db: Session) -> None:
    # Normally we would use alembic to create tables. But for a simple test we can do this:
    Base.metadata.create_all(bind=engine)
    
    user_in = UserCreate(
        username="admin",
        email="admin@intelliinsight.ai",
        password_hash="hashed_password_here", # Use proper hashing in production!
        role="admin"
    )
    
    db_user = user.get_by_email(db, email=user_in.email)
    if not db_user:
        db_user = user.create(db, obj_in=user_in)
        logger.info(f"Created admin user: {db_user.email}")
    else:
        logger.info(f"Admin user already exists: {db_user.email}")

def main() -> None:
    logger.info("Creating initial data")
    db = SessionLocal()
    init_db(db)
    logger.info("Initial data created")

if __name__ == "__main__":
    main()
