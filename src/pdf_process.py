import fitz
from src.pdf_image_converter import pdf_page_to_image
from src.document_builder import build_document
from src.split_document import split_document
from src.image_ocr import extract_text
from db.sqlite_vss import insert_vector,fetch_user_id
from dto.payload_validation import DocumentMetadata
import uuid


def pdf_document_process(file_path, doc_name, source_path, file_extension):
    doc = fitz.open(file_path)
    total_pages = len(doc)

    doc_id = str(uuid.uuid4())
    user_id= fetch_user_id()
    for pag_number in range(total_pages):
        iamge_path = pdf_page_to_image(doc, pag_number, doc_name)
        text = extract_text(iamge_path)

        document_metadata = DocumentMetadata(
            page_num=pag_number,
            is_readable=True,
            doc_id=doc_id,
            user_id=user_id,
            source_path=source_path,
            file_extension=file_extension,
            doc_type="PDF",
            total_pages=total_pages,
        )
        document = build_document(text, document_metadata)

        document = split_document(document, iamge_path)
   
        insert_vector(document)
      
    return {
        "source_path": source_path,
        "doc_id": doc_id,
        "user_id": user_id,
        "file_extension": file_extension,
        "total_pages": total_pages,
        "message": "Document Processed Successfully",
        "success": True,
    }
