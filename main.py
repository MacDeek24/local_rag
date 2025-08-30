from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from src.doc_ai.utils.file_utils import save_uploaded_pdf,delete_folder
# Document AI
from src.doc_ai.service.process_document import document_provider
from src.doc_ai.utils.file_utils import save_uploaded_pdf,delete_folder
from src.doc_ai.qa_service.rag_qa import rag_pipeline
from src.doc_ai.qa_service.gen_qa import gen_qa_pipeline
from src.doc_ai.qa_service.summary_qa import summary_docai_qa
from src.doc_ai.db.database_init import docai_init_db
from src.doc_ai.db.sqlite_apis import (get_document_detail_by_doc_id, delete_document_from_vector_db,
                                       fetch_all_documents, get_document_text_by_doc_id,
                                       rename_document)
from src.doc_ai.conversation.docai_conversation import (create_docai_conversation, add_docai_message,
                                                  get_conversation_history_by_doc_id,
                                                  delete_conversations_and_messages_by_doc_id)

# ai tutor
from src.ai_tutor.db.dependencies import get_db
from src.ai_tutor.db.sqlite_db import init_db
from src.ai_tutor.models.model import MessageIn, MessageOut, ConversationOut
from sqlalchemy.orm import Session
from typing import List
from src.ai_tutor.services.chat_service import (create_conversation, list_conversations,
                                            get_conversation, add_message, delete_conversation)


# smart eye
from src.smart_eye.utils.smart_eye_utils import save_uploaded_image
from src.smart_eye.service.image_description import describe_image
from src.smart_eye.service.iamge_process import process_image
from src.smart_eye.models.response_model import image_question
from src.smart_eye.qa_process.ask_question import ask_questions_pipeline
from src.smart_eye.db.crud import delete_conversation_by_id, get_all_conversations, get_all_messages_by_conversation_id

tag_metadata =[
    {
    "name": "Document AI",
    "description": "Document AI is a service that provides answers to questions about documents.",
    },
    {
    "name": "AI Tutor",
    "description": "AI Tutor is a service that provides answers to questions.",
    },
    {
    "name": "Smart Eye",
    "description": "Smart Eye is a service that provides image description.",
    }
    ]


init_db()
docai_init_db()
app = FastAPI(openapi_tags=tag_metadata)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =============Document AI=============
@app.post("/api/v1/docai-microservice/create", tags=["Document AI"])
async def insert_pdf(file: UploadFile = File(...)):
    try:
        try:
            content = await file.read()
        except Exception as e:
            raise FileNotFoundError("File not found")
        file_path = save_uploaded_pdf(content, file.filename)    
        result = document_provider(file_path)
        doc_id= result["data"]["doc_id"]
        conversation_id = create_docai_conversation(doc_id)
        result["data"]["conversation_id"] = conversation_id
        return result
    
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False}
    finally:
        delete_folder()

@app.get("/api/v1/docai-microservice", tags=["Document AI"])
async def qa(question: str, doc_id: str, conversation_id: str):
    try:
        result = rag_pipeline(question, doc_id)
        message= result["data"]["answer"]
        add_docai_message(conversation_id, message, question, "ASKQUESTION")
        result["data"]["conversation_id"] = conversation_id
        return result
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False
            }
    
@app.get("/api/v1/docai-microservice/gen-qa", tags=["Document AI"])
async def gen_qa(question: str,conversation_id: str):
    try:
        result = gen_qa_pipeline(question)
        message= result["data"]["answer"]
        add_docai_message(conversation_id, message, question, "GENQA")
        result["data"]["conversation_id"] = conversation_id
        return result
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False
            }

@app.get("/api/v1/docai-microservice/summary", tags=["Document AI"])
async def get_summary(doc_id: str):
    try:
        return summary_docai_qa(doc_id)
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False
            }

@app.get("/api/v1/docai-microservice/get-docai/{id}",tags=["Document AI"])
async def get_document_detail(id: str):
    try:
        return get_document_detail_by_doc_id(id)
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False
            }

@app.get("/api/v1/docai-microservice/get-chat/{conversation_id}", tags=["Document AI"])
def fetch_doc_conversation(conversation_id: str):
    try:
        return get_conversation_history_by_doc_id(conversation_id)
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False
            }

@app.delete("/api/v1/docai-microservice/delete", tags=["Document AI"])
async def delete_docai_document(doc_id: str):
    try:
        delete_document_from_vector_db(doc_id)
        delete_conversations_and_messages_by_doc_id(doc_id)
        return {"success": True, "message": "Document deleted successfully"}
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False
            }
    
@app.get("/api/v1/docai-microservice/fetch-doc/", tags=["Document AI"])
async def fetch_documents():
    try:
        return fetch_all_documents()
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False
            }


@app.get("/api/v1/docai-microservice/reader", tags=["Document AI"])
async def get_reader(doc_id: str):
    try:
        return get_document_text_by_doc_id(doc_id)
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False
            }

@app.put("/api/v1/docai-microservice/rename-title", tags=["Document AI"])
async def rename_title(doc_id: str, title: str):
    try:
        rename_document(doc_id, title)
        return {"success": True, "message": "Document renamed successfully"}
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False
            }



# =============ai tutor=============

@app.post("/api/v1/ai-chat/create-conversations", response_model=ConversationOut, status_code=status.HTTP_201_CREATED, tags=["AI Tutor"])
def api_create_conversation(db: Session = Depends(get_db)):
    return create_conversation(db)

@app.get("/api/v1/ai-chat/get-conversations", response_model=List[str], tags=["AI Tutor"])
def api_list_conversations(db: Session = Depends(get_db)):
    return list_conversations(db)

@app.get("/api/v1/ai-chat/get-messages/{conv_id}", response_model=ConversationOut, tags=["AI Tutor"])
def api_get_conversation(conv_id: str, db: Session = Depends(get_db)):
    return get_conversation(conv_id, db)

@app.delete("/api/v1/ai-chat/delete-conversations/{conv_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["AI Tutor"])
def api_delete_conversation(conv_id: str, db: Session = Depends(get_db)):
    return delete_conversation(conv_id, db)

@app.post("/api/v1/ai-chat/ask-question/{conv_id}/messages", response_model=MessageOut,tags=["AI Tutor"])
def api_add_message(conv_id: str, message: MessageIn, db: Session = Depends(get_db)):
    return add_message(conv_id, message, db)

# ================= smart eye =============

ALLOWED_CONTENT_TYPES = ["image/jpeg", "image/png", "image/gif", "image/webp"]


@app.post("/api/v1/smarti/create", tags=["Smart Eye"])
async def create_docai_document(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid file type. Please upload an image ({', '.join(ALLOWED_CONTENT_TYPES)})."
        )
    content = await file.read()
    file_path = save_uploaded_image(content, file.filename)
    result = process_image(file_path)
    return result

@app.post("/api/v1/smati/ask-questions", tags=["Smart Eye"])
async def ask_questions(response: image_question):
    conversation_id = response.conversation_id
    prompt = response.prompt
    result = ask_questions_pipeline(prompt, conversation_id)
    return result


@app.delete("/api/v1/smarti/delete-conversation", tags=["Smart Eye"])
async def delete_conversation(conversation_id: str):
    return delete_conversation_by_id(conversation_id)


@app.get("/api/v1/smarti/get-conversation", tags=["Smart Eye"])
async def get_conversation():
    return get_all_conversations()

@app.get("/api/v1/smarti/get-messages/{conversation_id}", tags=["Smart Eye"])
async def get_messages(conversation_id: str):
    return get_all_messages_by_conversation_id(conversation_id)

@app.post("/api/v1/smarti/curreny", tags=["Smart Eye"])
async def detect_currency(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid file type. Please upload an image ({', '.join(ALLOWED_CONTENT_TYPES)})."
        )
    content = await file.read()
    file_path = save_uploaded_image(content, file.filename)
    prompt="detect a currecy in this image"
    return describe_image(file_path, prompt)


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)