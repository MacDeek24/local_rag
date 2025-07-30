from pydantic import BaseModel
from typing import List

class MessageIn(BaseModel):
    role: str
    content: str

class MessageOut(MessageIn):
    id: int

class ConversationOut(BaseModel):
    id: str
    messages: List[MessageOut]
