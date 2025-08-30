from sqlalchemy import Column, String, ForeignKey, Text, Integer
from sqlalchemy.orm import relationship
import uuid
from src.smart_eye.db.init_database import Base, engine

class Image(Base):
    __tablename__ = "image"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))  # conversation_id
    image_id = Column(String, index=True)
    image = Column(String, nullable=False) 

    messages = relationship("Message", back_populates="image", cascade="all, delete-orphan")


class Message(Base):
    __tablename__ = "message"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    image_id = Column(String, ForeignKey("image.id"), nullable=False)   # ✅ fix here
    role = Column(String, default="system")  
    content = Column(Text, nullable=False)
    message_index = Column(Integer, nullable=False) 

    image = relationship("Image", back_populates="messages")  # ✅ fix here


Base.metadata.create_all(bind=engine)
