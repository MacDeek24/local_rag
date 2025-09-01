import fitz
from src.doc_ai.service.pdf_image_converter import pdf_page_to_image
from src.doc_ai.service.document_builder import build_document
from src.doc_ai.service.split_document import split_document
from src.doc_ai.service.image_ocr import extract_text
from src.doc_ai.db.sqlite_vss import insert_vector
from src.doc_ai.dto.payload_validation import DocumentMetadata, DocumentPayload
from src.doc_ai.service.image_description import describe_image_accessibly

def pdf_document_process(payload: DocumentPayload):
    try:
        file_path = payload.file_path
        doc_name = payload.doc_name
        source_path = payload.source_path
        file_extension = payload.file_extension
        doc_id = payload.doc_id
        user_id = payload.user_id

        doc = fitz.open(file_path)
        total_pages = len(doc)

        for pag_num in range(total_pages):
            iamge_path = pdf_page_to_image(doc, pag_num, doc_name)
            # text = extract_text(iamge_path)
            text = describe_image_accessibly(iamge_path)
            print("text:",text)
            is_readable = text != None
            pag_number = pag_num + 1
            document_metadata = DocumentMetadata(
                page_num=pag_number,
                is_readable=is_readable,
                doc_id=doc_id,
                user_id=user_id,
                source_path=source_path,
                file_extension=file_extension,
                doc_type="Document",
                total_pages=total_pages,
            )
            document = build_document(text, document_metadata)

            document = split_document(document, doc_id, pag_number)
            insert_vector(document)
    
        
        return {
            "message": "Document Processed Successfully",
            "success": True,
            "data":{

                "source_path": source_path,
                "doc_id": doc_id,
                "user_id": user_id,
                "file_extension": file_extension,
                "total_pages": total_pages,
                "doc_type": "Document"
                }
        }

    except Exception as e:
        raise RuntimeError(f"Error in pdf_document_process: {e}")