from pydantic import BaseModel

class QARequest(BaseModel):
    question: str
    doc_id: str
    conversation_id: str

class GenQARequest(BaseModel):
    question: str

class SummaryRequest(BaseModel):
    doc_id: str

class DeleteRequest(BaseModel):
    doc_id: str

class ReaderRequest(BaseModel):
    doc_id: str

class RenameTitleRequest(BaseModel):
    doc_id: str
    title: str