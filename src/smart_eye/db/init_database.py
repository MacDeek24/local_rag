from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from src.smart_eye.config.settings import DB_DIR, IMAGE_DB
import os


DATABASE_PATH = os.path.join(DB_DIR, IMAGE_DB)
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"
# Create engine
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for ORM models
Base = declarative_base()


# Dependency for FastAPI
def get_img_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
