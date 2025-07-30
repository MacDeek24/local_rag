from src.doc_ai.db.sqlite_vss import db_path
import sqlite3
from langchain.chains.retrieval_qa.base import RetrievalQA
from langchain_ollama import ChatOllama
from langchain.prompts import PromptTemplate
from src.doc_ai.custom_retriever.sqlite_retriever import SqliteRetriever


def rag_pipeline(question,doc_id):
    try:
        conn=sqlite3.connect(db_path)

        prompt_template = """
            Use the following pieces of context to answer the question at the end. If you don't know the answer, just say that you don't know, don't try to make up an answer.

            {context}

            Question: {question}
            Helpful Answer:
            """
        RAG_PROMPT = PromptTemplate(
            template=prompt_template, input_variables=["context", "question"]
        )

        llm = ChatOllama(
            model="gemma3",
            temperature=0.8,
            num_predict=256,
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

        page_no = source_metadata.get("page", "Unknown page")

        return {
            "success": True,
            "message": "Q&A successful.",
            "data":{
                "answer": answer,
                "page_no": page_no
            }
        }

    except Exception as e:
        raise RuntimeError(f"Error in rag_pipeline: {e}")