from src.smart_eye.db.init_database import get_img_db
from src.smart_eye.service.image_description import describe_image
from src.smart_eye.db.crud import create_conversation, add_docai_message

db = next(get_img_db())

def process_image(file_path):

    PROMPT_TEXT = "Describe this image in detail. What do you see?"
    print(file_path)
    print(type(file_path))
    conversation_id,image_id = create_conversation(db, file_path)
    description = describe_image(file_path,PROMPT_TEXT)
    add_docai_message(db, conversation_id, PROMPT_TEXT, description)

    return {
        "success": True,
        "message": "Conversation created successfully",
        "statusCode": 200,
        "data":{
            "conversation_id": conversation_id,
            "image_id": image_id,
            "content": description}
    }
   