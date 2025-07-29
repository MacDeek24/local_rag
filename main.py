from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from src.process_document import document_provider
from utils.file_utils import save_uploaded_pdf,delete_folder
from qa_service.rag_qa import rag_pipeline
from qa_service.gen_qa import gen_qa_pipeline


app = FastAPI()

@app.post("/insert-pdf")
async def ingest_pdf(file: UploadFile = File(...)):
    try:
        try:
            content = await file.read()
        except Exception as e:
            raise FileNotFoundError("File not found")
        file_path = save_uploaded_pdf(content, file.filename)    
        result = document_provider(file_path)

        return result
    
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False}
    finally:
        delete_folder()


@app.get("/qa")
async def qa(question: str, doc_id: str):
    try:
        result = rag_pipeline(question, doc_id)
        return result
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False
            }
    
@app.get("/gen-qa")
async def gen_qa(question: str):
    try:
        result = gen_qa_pipeline(question)
        return result
    except Exception as e:
        return {
            "error":str(e),
            "message":"something wrong",
            "success": False
            }


