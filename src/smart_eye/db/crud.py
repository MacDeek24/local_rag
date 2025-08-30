from sqlalchemy.orm import Session
from src.smart_eye.db.smart_eye_db import Image, Message
from src.smart_eye.db.init_database import get_img_db
import uuid
from sqlalchemy import func


db = next(get_img_db())


def create_conversation(image_path: str):
    
    convo = Image(
        id=str(uuid.uuid4()),
        image_id=str(uuid.uuid4()),
        image=image_path,
    )
    db.add(convo)
    db.commit()
    db.refresh(convo)
    return convo.id, convo.image_id

def add_docai_message(conversation_id: str, answer: str, question: str):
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
    

def fetch_image_by_path(conversation_id: str):
    image_path= db.query(Image).filter_by(id=conversation_id).first().image
    print(image_path)
    return image_path

def delete_conversation_by_id(conversation_id: str):
    try:
        db.query(Message).filter(Message.conversation_id == conversation_id).delete()
        db.commit()
        return {
            "message": "Conversation deleted successfully",
            "statusCode": 200,  
            "success": True
        }
    except Exception as e:
        raise RuntimeError(f"Error deleting chat history: {e}")
    finally:
        db.close()

        
def get_all_conversations():
    conversations = db.query(Image).all()
    result = []
    for convo in conversations:
        result.append({
            "conversation_id": convo.id,
            "image_id": convo.image_id,
            "image": convo.image,
            "total_messages": len(convo.messages) if convo.messages else 0
        })
    return result



def get_all_messages_by_conversation_id(conversation_id: str):
    try:
        conversation = db.query(Image).filter_by(id=conversation_id).first()
        if not conversation:
                raise ValueError(status_code=404, detail="Conversation not found")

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
                    "image_id": conversation.image_id,
                    "answer": messages[i].content,
                    "prompt": messages[i + 1].content,
                    "conversation_id": conversation.id,
                    "message_id": [messages[i].message_index, messages[i + 1].message_index],
                    
                    
                })
                i += 2
            else:
                i += 1

        return response
    except Exception as e:
        raise RuntimeError(f"Error getting conversation history: {e}")
    finally:
        db.close()
