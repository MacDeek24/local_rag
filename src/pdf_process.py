import fitz
from src.pdf_image_converter import pdf_page_to_image
from src.document_builder import build_document
from src.split_document import split_document
from db.sqlite_vss import insert_vector
from dto.payload_validation import DocumentMetadata


def pdf_document_process(file_path, doc_name, source_path, file_extension):
    doc = fitz.open(file_path)
    total_pages = len(doc)
    for pag_number in range(total_pages):
        iamge_path = pdf_page_to_image(doc, pag_number, doc_name)
        text = doc.load_page(pag_number).get_text()

        document_metadata = DocumentMetadata(
            page_num=pag_number,
            is_readable=True,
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
        "file_extension": file_extension,
        "total_pages": total_pages,
        "message": "Document Processed Successfully",
        "success": True,
    }
