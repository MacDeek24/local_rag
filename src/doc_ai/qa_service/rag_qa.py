from langchain_openai import ChatOpenAI    
from src.doc_ai.config.settings import LLAMAFILE_MODEL, LLAMAFILE_URL, vector_db_path
from langchain.prompts import PromptTemplate
from src.doc_ai.custom_retriever.sqlite_retriever import SqliteRetriever
from langchain.chains.retrieval_qa.base import RetrievalQA
from src.doc_ai.conversation.docai_conversation import add_docai_message
import sqlite3

def rag_pipeline(question, doc_id,conversation_id,question_type): 
    # try:
    conn= sqlite3.connect(vector_db_path)
    prompt_template = """
        Use the following pieces of context to answer the question at the end. If you don't know the answer, just say that you don't know, don't try to make up an answer.make a short answer.
        {context}

        Question: {question}
        Helpful Answer:
        """
    RAG_PROMPT = PromptTemplate(
        template=prompt_template, input_variables=["context", "question"]
    )
    
    llm = ChatOpenAI(
        base_url=f"{LLAMAFILE_URL}/v1",
        api_key="sk-no-key-required",
        model=LLAMAFILE_MODEL
    )
    retriever = SqliteRetriever(conn=conn,doc_id=doc_id)
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        return_source_documents=True,
        chain_type_kwargs={"prompt": RAG_PROMPT},
    )

    result = qa_chain.invoke({"query": question})
    source_documents = result.get("source_documents")

    answer=result["result"]

    first_doc = source_documents[0]

    source_metadata = (
        first_doc.get("metadata", {})
        if isinstance(first_doc, dict)
        else first_doc.metadata
    )

    doc_id = source_metadata.get("doc_id", "Unknown page")

    add_docai_message(conversation_id, answer, question, question_type)
    
    return {
        "success": True,
        "message": "Q&A successful.",
        "data":{
            "doc_id": doc_id,
            "answer": answer,
            "conversation_id": conversation_id
        }
    }
            
    # except Exception as e:
    #     raise RuntimeError(f"Error in rag_pipeline: {e}")