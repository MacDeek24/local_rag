from fastapi import FastAPI, UploadFile, File, Depends, status
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
# Document AI
from src.doc_ai.service.process_document import document_provider
from src.doc_ai.utils.file_utils import save_uploaded_pdf,delete_folder
from src.doc_ai.qa_service.rag_qa import rag_pipeline
from src.doc_ai.qa_service.gen_qa import gen_qa_pipeline
from src.doc_ai.qa_service.summary_qa import summary_docai_qa
from src.doc_ai.db.database_init import docai_init_db
from src.doc_ai.db.sqlite_vss import db_connection
from src.doc_ai.db.sqlite_apis import (get_document_detail_by_doc_id, delete_document_from_vector_db,
                                       fetch_all_documents, get_document_text_by_doc_id,
                                       rename_document)
from src.doc_ai.conversation.docai_conversation import (create_docai_conversation,
                                                  get_conversation_history_by_doc_id,
                                                  delete_conversations_and_messages_by_doc_id)
from src.doc_ai.model.api_model import (QARequest, GenQARequest, SummaryRequest,
                                        DeleteRequest, ReaderRequest, RenameTitleRequest )
from src.doc_ai.db.session_manage import get_conversation_db_session, get_user_db_session
# ai tutor
from src.ai_tutor.db.dependencies import get_db
from src.ai_tutor.db.sqlite_db import init_db
from src.ai_tutor.models.model import MessageIn, MessageOut, ConversationOut
from sqlalchemy.orm import Session
from typing import List
from src.ai_tutor.services.chat_service import (create_conversation, list_conversations,
                                            get_conversation, add_message, delete_conversation)

tag_metadata =[
    {
    "name": "Document AI",
    "description": "Document AI is a service that provides answers to questions about documents.",
    },
    {
    "name": "AI Tutor",
    "description": "AI Tutor is a service that provides answers to questions.",
    },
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
vector_db= db_connection()
conversation_db = next(get_conversation_db_session())
user_db = next(get_user_db_session())
@app.post("/api/v1/docai-microservice/create", tags=["Document AI"])
async def insert_pdf(file: UploadFile = File(...)):
    try:
        try:
            content = await file.read()
        except Exception as e:
            raise FileNotFoundError("File not found")
        file_path = save_uploaded_pdf(content, file.filename)    
        result = document_provider(file_path,user_db,vector_db)
        doc_id= result["data"]["doc_id"]
        conversation_id = create_docai_conversation(doc_id, conversation_db)
        result["data"]["conversation_id"] = conversation_id
        return result
    
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False}
    finally:
        delete_folder()

@app.post("/api/v1/docai-microservice", tags=["Document AI"])
async def qa(QARequest: QARequest):
    try:
        conversation_id = QARequest.conversation_id
        question = QARequest.question
        doc_id = QARequest.doc_id
        result = rag_pipeline(question,doc_id, vector_db,conversation_id,conversation_db)
        return result
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False
            }
    
@app.post("/api/v1/docai-microservice/gen-qa", tags=["Document AI"])
async def gen_qa(request: GenQARequest ):
    try:
        question= request.question
        result = gen_qa_pipeline(question, vector_db,user_db,conversation_db,vector_db)
        return result
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False
            }

@app.post("/api/v1/docai-microservice/summary", tags=["Document AI"])
async def get_summary(request: SummaryRequest):
    try:
        doc_id= request.doc_id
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
        return get_document_detail_by_doc_id(id,vector_db)
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False
            }

@app.get("/api/v1/docai-microservice/get-chat/{conversation_id}", tags=["Document AI"])
def fetch_doc_conversation(conversation_id: str):
    try:
        return get_conversation_history_by_doc_id(conversation_id, conversation_db)
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False
            }

@app.post("/api/v1/docai-microservice/delete", tags=["Document AI"])
async def delete_docai_document(request: DeleteRequest):
    try:
        doc_id= request.doc_id
        delete_document_from_vector_db(doc_id,vector_db)
        delete_conversations_and_messages_by_doc_id(doc_id, conversation_db)
        return {"success": True, "message": "Document deleted successfully"}
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False
            }
    
@app.post("/api/v1/docai-microservice/fetch-docs/", tags=["Document AI"])
async def fetch_documents():
    try:
        return fetch_all_documents(vector_db)
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False
            }


@app.post("/api/v1/docai-microservice/reader", tags=["Document AI"])
async def get_reader(request: ReaderRequest):
    try:
        doc_id= request.doc_id
        return get_document_text_by_doc_id(doc_id,vector_db)
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False
            }

@app.put("/api/v1/docai-microservice/rename-title", tags=["Document AI"])
async def rename_title(request: RenameTitleRequest):
    try:
        doc_id= request.doc_id
        title= request.title
        rename_document(doc_id, title, vector_db)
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




if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)