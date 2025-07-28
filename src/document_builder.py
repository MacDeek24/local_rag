from langchain.schema import Document

def build_document(text,document_metadata):
    document =[]
    document_object = Document(
        page_content=text,
        metadata={
            "page_num": document_metadata.page_num,
            "doc_id": document_metadata.doc_id,
            "user_id": document_metadata.user_id,
            "is_readable": document_metadata.is_readable,
            "source_path": document_metadata.source_path,
            "file_extension": document_metadata.file_extension,
            "doc_type": document_metadata.doc_type,
            "total_pages": document_metadata.total_pages
        },
    )
    document.append(document_object)
    return document
    