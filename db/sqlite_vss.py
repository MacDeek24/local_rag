from langchain_community.vectorstores import SQLiteVSS
from langchain_ollama import OllamaEmbeddings
import os
from langchain_core.documents import Document
import sqlite3
import json

embedding_function= OllamaEmbeddings(model="nomic-embed-text")

db_dir = "./database"
db_path = os.path.join(db_dir, "vss.db")

def insert_vector(documents):
    texts = [doc.page_content for doc in documents]    
    metadatas = [doc.metadata for doc in documents]   

    os.makedirs(db_dir, exist_ok=True)

    db = SQLiteVSS.from_texts(
        texts=texts,
        embedding=embedding_function,
        metadatas=metadatas,                
        table="document",
        db_file=db_path,
    )
    return db


def db_connection():
    connection = SQLiteVSS.create_connection(db_file=db_path)
    db = SQLiteVSS(table="document", embedding=embedding_function, connection=connection)
    return db



def get_documents_by_doc_id(doc_id: str) -> list[Document]:
    """
    Fetch documents from the raw SQLite table where metadata['doc_id'] == doc_id.
    """
    db_path = os.path.join("./database", "vss.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT text, metadata FROM document")
    rows = cursor.fetchall()

    result_docs = []
    doc_len= len(rows)
    for text, metadata_json in rows:
        try:
            metadata = json.loads(metadata_json)
            if metadata.get("doc_id") == doc_id:
                result_docs.append(Document(page_content=text, metadata=metadata))
        except json.JSONDecodeError:
            continue  # skip rows with invalid metadata

    conn.close()
    return result_docs, doc_len
