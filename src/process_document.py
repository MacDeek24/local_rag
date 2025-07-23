import os
from src.pdf_process import pdf_document_process

from src.convert_to_pdf import convert_doc_to_pdf

def document_provider(file_path):
    source_path = os.path.basename(file_path)
    doc_name, file_ext = os.path.splitext(source_path)
    file_extension = file_ext.lstrip(".").lower()

    if file_extension == "pdf":
        return pdf_document_process(file_path,doc_name,source_path,file_extension)
    
    elif file_extension in ["doc", "docx"]:
        file_path = convert_doc_to_pdf(file_path)
        return pdf_document_process(file_path,doc_name,source_path,file_extension)