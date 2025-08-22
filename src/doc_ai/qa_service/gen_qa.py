from langchain.chains.retrieval_qa.base import RetrievalQA
from langchain_community.vectorstores import SQLiteVSS
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from src.doc_ai.db.sqlite_vss import get_document_count_by_user_id, fetch_user_id
from src.doc_ai.config.settings import LLAMAFILE_MODEL, LLAMAFILE_URL, VECTOR_TABLE_NAME
from langchain_community.embeddings import LlamafileEmbeddings
from src.doc_ai.conversation.docai_conversation import add_docai_message
import sqlite3
import sqlite_vss
import uuid

embedder = LlamafileEmbeddings()

def gen_qa_pipeline(question, db_connection, user_db,conversation_db,vector_db):
    # try:
    conversation_id=str(uuid.uuid4())

    db_connection.row_factory = sqlite3.Row
    db_connection.enable_load_extension(True)
    sqlite_vss.load(db_connection)
    db_connection.enable_load_extension(False)
    db= SQLiteVSS(table=VECTOR_TABLE_NAME, connection=db_connection, embedding=embedder)
    user_id=fetch_user_id(user_db)
    prompt_template = """
        Use the following pieces of context to answer the question at the end. If you don't know the answer, just say that you don't know, don't try to make up an answer.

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
        model=LLAMAFILE_MODEL,
    )
    k=get_document_count_by_user_id(user_id,vector_db)

    retriever = db.as_retriever(
        search_type="similarity", 
        search_kwargs={ 
            "k": k,})

    print(k)
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        return_source_documents=True,
        chain_type_kwargs={"prompt": RAG_PROMPT},
    )

    result = qa_chain.invoke({"query": question})

    answer=result["result"]
    source_documents=result["source_documents"]
    
    first_doc = source_documents[0]
    if isinstance(first_doc, dict):
        metadata = first_doc.get("metadata", {})
    else:
        metadata = first_doc.metadata
    
    file_name = metadata.get("source", "Unknown file")
    page_no = metadata.get("page", "Unknown page")

    doc_ids = []
    for doc in source_documents:
        if isinstance(doc, dict):
            metadata = doc.get("metadata", {})
        else:
            metadata = doc.metadata

        doc_id = metadata.get("doc_id")
        if doc_id and doc_id not in doc_ids:
            doc_ids.append(doc_id)
            if len(doc_ids) >= 3: 
                break
        add_docai_message(conversation_id, answer, question, "GENQA", conversation_db)
    return {
        "success": True,
        "message": "Q&A successful.",
        "data": {
            "answer": answer,
            "doc_ids": doc_ids,
            "file_name": file_name,
            "page_no": page_no,
            "user_id": user_id,
            "question": question,
        }
    }

    # except Exception as e:
    #    raise RuntimeError(f"Error in gen_qa_pipeline: {e}")