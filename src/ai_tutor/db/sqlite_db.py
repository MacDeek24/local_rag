from pathlib import Path
from sqlalchemy import create_engine, Column, String, Integer, Text, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

APP_DIR  = Path(__file__).resolve().parent.parent
DATA_DIR = Path.home() / ".smarton"
DATA_DIR.mkdir(exist_ok=True)
DB_FILE  = DATA_DIR / "conversations.db"

DATABASE_URL = f"sqlite:///{DB_FILE}"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base         = declarative_base()

class Conversation(Base):
    __tablename__ = "conversations"
    id        = Column(String, primary_key=True, index=True)
    messages  = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")

class Message(Base):
    __tablename__ = "messages"
    id              = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(String, ForeignKey("conversations.id"))
    role            = Column(String)
    content         = Column(Text)
    conversation    = relationship("Conversation", back_populates="messages")

def init_db() -> None:
    Base.metadata.create_all(bind=engine)
