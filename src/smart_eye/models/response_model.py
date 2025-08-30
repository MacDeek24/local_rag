from pydantic import BaseModel

class image_question(BaseModel):
    prompt: str
    conversation_id: str
    