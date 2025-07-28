from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from src.process_document import document_provider
from utils.file_utils import save_uploaded_pdf,delete_folder
from qa_service.rag_qa import rag_pipeline
from qa_service.gen_qa import gen_qa_pipeline
import time

app = FastAPI()


@app.post("/ingest-pdf")
async def ingest_pdf(file: UploadFile = File(...)):
    try:
        start_time = time.time()
        content = await file.read()
        file_path = save_uploaded_pdf(content, file.filename)    
        result = document_provider(file_path)
        end_time = time.time()
        print(f"Time taken: {end_time - start_time:.2f} seconds")
        return result
    
    except Exception as e:
        raise HTTPException(status_code=400, detail="Error ingesting PDF")
    finally:
        delete_folder()


@app.get("/QA")
async def qa(question: str, doc_id: str):
    start_time = time.time()
    result = rag_pipeline(question, doc_id)
    end_time = time.time()
    print(f"Time taken: {end_time - start_time:.2f} seconds")
    return result

@app.get("/gen-qa")
async def gen_qa(question: str):
    start_time = time.time()
    result = gen_qa_pipeline(question)
    end_time = time.time()
    print(f"Time taken: {end_time - start_time:.2f} seconds")
    return result


