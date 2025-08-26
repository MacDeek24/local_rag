from fastapi import HTTPException
from src.doc_ai.db.database_init import Conversation, Message
from sqlalchemy import func
from src.doc_ai.db.session_manage import get_conversation_db_session

db = next(get_conversation_db_session())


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

def add_docai_message(conversation_id: str, answer: str, question: str, question_type: str):
    try:
        if question_type == "ASKQUESTION":
            conv = db.query(Conversation).filter_by(id=conversation_id).first()
            if not conv:
                raise HTTPException(status_code=404, detail="Conversation not found")

        # Get current max index for conversation
        max_index = db.query(func.max(Message.message_index)).filter_by(conversation_id=conversation_id).scalar()
        next_index = (max_index + 1) if max_index is not None else 0

        # Add user question
        user_msg = Message(
            conversation_id=conversation_id,
            role="user",
            content=question,
            question_type=question_type,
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
            question_type=question_type,
            message_index=next_index + 1
        )
        db.add(assistant_msg)
        db.commit()
        db.refresh(assistant_msg)
    except Exception as e:
        raise RuntimeError(f"Error adding message: {e}")
    finally:
        db.close()


def get_conversation_history_by_doc_id(conversation_id: str):
    try:
        conversation = db.query(Conversation).filter_by(id=conversation_id).first()
        if not conversation:
                raise HTTPException(status_code=404, detail="Conversation not found")

        messages = (
            db.query(Message)
            .filter_by(conversation_id=conversation_id)
            .order_by(Message.message_index)
            .all()
        )

        response = []
        i = 0
        while i < len(messages) - 1:
            if messages[i].role == "user" and messages[i + 1].role == "assistant":
                response.append({
                    "doc_id": conversation.doc_id,
                    "prompt": messages[i].content,
                    "answer": messages[i + 1].content,
                    "conversation_id": conversation.id,
                    "message_id": [messages[i].message_index, messages[i + 1].message_index],
                    "question_type": messages[i].question_type,
                    "created_at": messages[i + 1].created_at.isoformat()
                })
                i += 2
            else:
                i += 1

        return response
    except Exception as e:
        raise RuntimeError(f"Error getting conversation history: {e}")
    finally:
        db.close()


def delete_conversations_and_messages_by_doc_id(doc_id: str):
    try:
        conversations = db.query(Conversation).filter_by(doc_id=doc_id).all()
        if not conversations:
            raise HTTPException(status_code=404, detail="No conversations found for this doc_id")

        for conv in conversations:
            db.query(Message).filter_by(conversation_id=conv.id).delete()
            db.delete(conv)

        db.commit()
    except Exception as e:
        raise RuntimeError(f"Error deleting chat history: {e}")
    finally:
        db.close()

def get_conversation_id(doc_is:str):
    try:
        conversation = db.query(Conversation).filter_by(doc_id=doc_is).first()
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        return conversation.id
    except Exception as e:
        raise RuntimeError(f"Error getting conversation id: {e}")
    finally:
        db.close()