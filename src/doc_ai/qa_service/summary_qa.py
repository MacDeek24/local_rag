from src.doc_ai.qa_service.rag_qa import rag_pipeline

def summary_docai_qa(doc_id):
    question = "Summarize the document"
    result = rag_pipeline(question, doc_id)
    return result