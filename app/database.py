from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import StaticPool

from .config import settings

# SQLite specific: check_same_thread=False for multithreaded FastAPI
engine = create_engine(
	settings.SQLALCHEMY_DATABASE_URI,
	connect_args={"check_same_thread": False} if settings.SQLALCHEMY_DATABASE_URI.startswith("sqlite") else {},
	poolclass=StaticPool if settings.SQLALCHEMY_DATABASE_URI.startswith("sqlite") else None,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
	db = SessionLocal()
	try:
		yield db
	finally:
		db.close()


