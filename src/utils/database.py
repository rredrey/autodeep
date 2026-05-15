"""
Database connection and session management.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from config.settings import settings


class Database:
    """Database connection manager."""
    
    def __init__(self):
        self.engine = None
        self.SessionLocal = None
    
    def connect(self):
        """Create database connection."""
        self.engine = create_engine(
            settings.database.url,
            pool_pre_ping=True,
            echo=settings.environment == "development"
        )
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )
        return self
    
    def get_session(self) -> Session:
        """Get database session."""
        if self.SessionLocal is None:
            self.connect()
        return self.SessionLocal()
    
    def create_tables(self):
        """Create all tables."""
        from src.models import Base
        Base.metadata.create_all(bind=self.engine)
        return self


# Global database instance
db = Database()


def get_db() -> Session:
    """Dependency for FastAPI to get database session."""
    session = db.get_session()
    try:
        yield session
    finally:
        session.close()
