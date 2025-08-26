from src.doc_ai.qa_service.rag_qa import rag_pipeline
from src.doc_ai.conversation.docai_conversation import get_conversation_id
import uuid
def summary_docai_qa(doc_id):
    try:
        question = "Summarize the document"
        conversation_id = get_conversation_id(doc_id)
        result = rag_pipeline(question, doc_id, conversation_id,question_type="SUMMARY")
        return result
    except Exception as e:
        raise RuntimeError(f"Error in summary_docai_qa: {e}")