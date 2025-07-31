from sqlalchemy import DateTime, func, Column, String, Integer, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import declarative_base, relationship
from src.doc_ai.db.session_manage import user_engine,conversation_engine
import uuid

user_base = declarative_base()
Base=declarative_base()

class User(user_base):
    __tablename__ = "users"
    user_id = Column(String, primary_key=True)


class Conversation(Base):
    __tablename__ = "conversations"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    doc_id    = Column(String, nullable=True)
    messages  = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")


class Message(Base):
    __tablename__ = "messages"
    id              = Column(Integer, primary_key=True, index=True)  # global unique ID
    conversation_id = Column(String, ForeignKey("conversations.id"))
    role            = Column(String)
    content         = Column(Text)
    question_type   = Column(String, default="ASKQUESTION")
    created_at      = Column(DateTime(timezone=True), server_default=func.now())
    message_index   = Column(Integer)  
    conversation    = relationship("Conversation", back_populates="messages")


def docai_init_db():
    try:
        try:
            user_base.metadata.create_all(user_engine)
        except Exception as e:
            raise ConnectionError(f"Error creating user db: {e}")
        try:
            Base.metadata.create_all(conversation_engine)
        except Exception as e:
            raise ConnectionError(f"Error creating conversation db: {e}")
    except Exception as e:
        raise RuntimeError(f"Error in docai_init_db: {e}")

