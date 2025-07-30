from fastapi import HTTPException
from src.doc_ai.db.sqlite_vss import ConversationSessionLocal
from src.doc_ai.db.database_models import Conversation, Message
from src.doc_ai.db.conversation_model import MessageIn, MessageOut, ConversationOut
db = ConversationSessionLocal()


def create_docai_conversation(doc_id: str) -> str:
    try:
        conversation = Conversation(doc_id=doc_id)
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        return conversation.id
    except Exception as e:
        raise RuntimeError(f"Error creating conversation: {e}")
    finally:
        db.close()

def add_docai_message(conversation_id: str, answer: str, question: str):
    try:
        # Validate conversation exists
        conv = db.query(Conversation).filter_by(id=conversation_id).first()
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found")

        # Add user question
        user_msg = Message(conversation_id=conversation_id, role="user", content=question)
        db.add(user_msg)
        db.commit()
        db.refresh(user_msg)

        # Add assistant answer
        assistant_msg = Message(conversation_id=conversation_id, role="assistant", content=answer)
        db.add(assistant_msg)
        db.commit()
        db.refresh(assistant_msg)

    except Exception as e:
        raise RuntimeError(f"Error adding message: {e}")
    finally:
        db.close()


def get_docai_conversation(conv_id: str):
    conv = db.query(Conversation).filter_by(id=conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    messages = [
        MessageOut(id=m.id, role=m.role, content=m.content) for m in conv.messages
    ]
    return ConversationOut(id=conv.id, messages=messages)

def get_docai_list_conversations():
    return [c.id for c in db.query(Conversation).all()]