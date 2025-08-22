import os
from fastapi import HTTPException
from src.doc_ai.service.pdf_process import pdf_document_process
from src.doc_ai.service.convert_to_pdf import convert_doc_to_pdf
from src.doc_ai.service.text_file_processor import process_text_file
from src.doc_ai.dto.payload_validation import DocumentPayload
from src.doc_ai.db.sqlite_vss import fetch_user_id
import uuid

def document_provider(file_path, user_db,vector_db):
    try:
        source_path = os.path.basename(file_path)
        doc_name, file_ext = os.path.splitext(source_path)
        file_extension = file_ext.lstrip(".").lower()
        
        doc_id = str(uuid.uuid4())
        user_id= fetch_user_id(user_db)

        payload= DocumentPayload(
            file_path=file_path,
            doc_name=doc_name,
            source_path=source_path,
            file_extension=file_extension,
            doc_id=doc_id,
            user_id=user_id
        )


        if file_extension == "pdf":
            return pdf_document_process(payload,vector_db)
        
        elif file_extension in ["doc", "docx"]:
            file_path = convert_doc_to_pdf(file_path)
            return pdf_document_process(payload,vector_db)
        
        elif file_extension == "txt":
            return process_text_file(payload,vector_db)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format")

    except Exception as e:
        raise RuntimeError(f"Error in document_provider: {e}")