import os
import uuid
import requests
from fastapi import HTTPException
from sqlalchemy.orm import Session
from src.ai_tutor.db.sqlite_db import Conversation, Message
from src.ai_tutor.models.model import MessageIn, MessageOut, ConversationOut
from dotenv import load_dotenv

load_dotenv()

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma3:4b")

def create_conversation(db: Session):
    conv = Conversation(id=str(uuid.uuid4()))
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return ConversationOut(id=conv.id, messages=[])

def list_conversations(db: Session):
    return [c.id for c in db.query(Conversation).all()]

def get_conversation(conv_id: str, db: Session):
    conv = db.query(Conversation).filter_by(id=conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    messages = [
        MessageOut(id=m.id, role=m.role, content=m.content) for m in conv.messages
    ]
    return ConversationOut(id=conv.id, messages=messages)

def delete_conversation(conv_id: str, db: Session):
    conv = db.query(Conversation).filter_by(id=conv_id).first()
    if conv:
        db.delete(conv)
        db.commit()
    return

def add_message(conv_id: str, message: MessageIn, db: Session):
    conv = db.query(Conversation).filter_by(id=conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    user_msg = Message(conversation_id=conv_id, role=message.role, content=message.content)
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)

    context = "\n".join([f"{m.role}: {m.content}" for m in conv.messages])

    try:
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={"model": OLLAMA_MODEL, "prompt": context, "stream": False},
            timeout=120,
        )
        response.raise_for_status()
        assistant_content = response.json()["response"]
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Ollama unavailable: {e}")

    assistant_msg = Message(conversation_id=conv_id, role="assistant", content=assistant_content)
    db.add(assistant_msg)
    db.commit()
    db.refresh(assistant_msg)

    return MessageOut(id=assistant_msg.id, role="assistant", content=assistant_msg.content)
