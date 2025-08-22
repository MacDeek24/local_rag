from src.doc_ai.service.structured_text_parser import (split_into_pages,split_into_paragraphs)
from src.doc_ai.dto.payload_validation import DocumentMetadata, DocumentPayload
from src.doc_ai.service.document_builder import build_document
from src.doc_ai.service.split_document import split_document
from src.doc_ai.db.sqlite_vss import insert_vector

def process_text_file(payload: DocumentPayload,vector_db):
    try:
        file_path = payload.file_path
        doc_name = payload.doc_name
        source_path = payload.source_path
        file_extension = payload.file_extension
        doc_id = payload.doc_id
        user_id = payload.user_id

        doc_type = "Document"

        with open(file_path, "r", encoding="utf-8") as file:
            raw_text = file.read().strip().replace("\n", " ")
            paragraphs = split_into_paragraphs(raw_text)
            pages = split_into_pages(paragraphs)
            total_pages = len(pages)

        if total_pages == 0:
            raise ValueError("The text file is empty or unreadable.")

        print("Total pages:", total_pages)
        for page_num, page_paragraphs in enumerate(pages):
            print(page_num)
            page_no = page_num + 1
            text = " ".join(page_paragraphs).strip()
            is_readable = text != ""

            document_metadata = DocumentMetadata(
                page_num=page_no,
                doc_id=doc_id,
                user_id=user_id,
                is_readable=is_readable,
                source_path=source_path,
                file_extension=file_extension,
                doc_type=doc_type,
                total_pages=total_pages,
            )
            
            documents = build_document(text,document_metadata)
            documents = split_document(documents, doc_id, page_no,vector_db)
            insert_vector(documents)
            

        return {
            "source_path": source_path,
            "doc_id": doc_id,
            "user_id": user_id,
            "file_extension": file_extension,
            "total_pages": total_pages,
            "message": "Document Processed Successfully",
            "success": True,
        }
    except Exception as e:
        raise RuntimeError(f"Error processing text file: {str(e)}")