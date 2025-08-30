from sqlalchemy.orm import Session
from src.smart_eye.db.smart_eye_db import Image, Message
import uuid
from sqlalchemy import func

def create_conversation(db: Session, image_path: str):
    
    convo = Image(
        id=str(uuid.uuid4()),
        image_id=str(uuid.uuid4()),
        image=image_path,
    )
    db.add(convo)
    db.commit()
    db.refresh(convo)
    return convo.id, convo.image_id

def add_docai_message(db: Session, conversation_id: str, answer: str, question: str):
    try:
        conv = db.query(Image).filter_by(id=conversation_id).first()
        if not conv:
            raise ValueError("Conversation not found")
    

        # Get current max index for conversation
        max_index = db.query(func.max(Message.message_index))\
                      .filter_by(conversation_id=conversation_id)\
                      .scalar()
        next_index = (max_index + 1) if max_index is not None else 0

        # Add user question
        user_msg = Message(
            conversation_id=conversation_id,
            role="user",
            content=question,
            message_index=next_index
        )
        db.add(user_msg)
        db.commit()
        db.refresh(user_msg)

        # Add assistant answer
        assistant_msg = Message(
            conversation_id=conversation_id,
            role="assistant",
            content=answer,
            message_index=next_index + 1
        )
        db.add(assistant_msg)
        db.commit()
        db.refresh(assistant_msg)

        return {
            "user_message_id": user_msg.id,
            "assistant_message_id": assistant_msg.id,
            "conversation_id": conversation_id
        }

    except Exception as e:
        raise RuntimeError(f"Error adding message: {e}")