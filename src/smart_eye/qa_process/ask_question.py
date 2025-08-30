from src.smart_eye.db.crud import fetch_image_by_path, add_docai_message
from src.smart_eye.service.image_description import describe_image



def ask_questions_pipeline(prompt, conversation_id):
    print(conversation_id)
    image_path = fetch_image_by_path(conversation_id)
    answer = describe_image(image_path, prompt)
    add_docai_message(conversation_id, prompt, answer)

    
    return {
        "success": True,
        "message": "Conversation created successfully",
        "statusCode": 200,
        "data":{
            "conversation_id": conversation_id,
            "content": answer}
    }
    