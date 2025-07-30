from langchain.schema import Document
from datetime import datetime
from zoneinfo import ZoneInfo
from src.doc_ai.dto.payload_validation import DocumentMetadata

def build_document(text:str,document_metadata:DocumentMetadata):
    try:
        timestamp = datetime.now(ZoneInfo("Asia/Kolkata")).isoformat()
        document =[]
        document_object = Document(
            page_content=text,
            metadata={
                "page": document_metadata.page_num,
                "created_at": timestamp,
                "doc_id": document_metadata.doc_id,
                "user_id": document_metadata.user_id,
                "is_readable": document_metadata.is_readable,
                "source_path": document_metadata.source_path,
                "file_extension": document_metadata.file_extension,
                "type": document_metadata.doc_type,
                "total_pages": document_metadata.total_pages
            },
        )
        document.append(document_object)
        return document
    except Exception as e:
        raise ValueError(f"Error building document: {str(e)}")
    