from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from src.process_document import document_provider
from utils.file_utils import save_uploaded_pdf,delete_folder
from qa_service.rag_qa import rag_pipeline
app = FastAPI()


@app.post("/ingest-pdf")
async def ingest_pdf(file: UploadFile = File(...)):
    try:
        content = await file.read()
        file_path = save_uploaded_pdf(content, file.filename)    
        result = document_provider(file_path)
        return result
    
    except Exception as e:
        raise HTTPException(status_code=400, detail="Error ingesting PDF")
    finally:
        delete_folder()


@app.get("/QA")
async def qa(question: str):
    result = rag_pipeline(question)
    return result