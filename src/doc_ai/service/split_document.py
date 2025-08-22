from langchain.text_splitter import RecursiveCharacterTextSplitter
from src.doc_ai.db.sqlite_vss import fetch_max_order
def split_document(documents, doc_id, pag_number,vector_db):
    try:
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=2000, chunk_overlap=100)
        split_documents = text_splitter.split_documents(documents)

        if pag_number == 1:
            start_order = 0
        else:
            start_order = fetch_max_order(doc_id,vector_db)
        for order, doc in enumerate(split_documents, start= start_order + 1):
            doc.metadata["order"] = order
        return split_documents
    except Exception as e:
        raise RuntimeError(f"Error in split_document: {e}")
        