from sqlalchemy import create_engine, Column, String, Integer, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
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
    id              = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(String, ForeignKey("conversations.id"))
    role            = Column(String)
    content         = Column(Text)
    conversation    = relationship("Conversation", back_populates="messages")