import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Default fallback if env not set
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/intelliinsight")

# Create SQLAlchemy engine with connection pooling
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,  # Enable connection health checks
    pool_size=5,         # Number of connections to keep open
    max_overflow=10      # Max additional connections when pool is full
)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """
    Dependency to yield a database session and ensure it is closed after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
