from src.doc_ai.qa_service.rag_qa import rag_pipeline

def summary_docai_qa(doc_id):
    try:
        question = "Summarize the document"
        result = rag_pipeline(question, doc_id)
        return result
    except Exception as e:
        raise RuntimeError(f"Error in summary_docai_qa: {e}")