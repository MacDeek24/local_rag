from langchain_community.vectorstores import SQLiteVSS
from langchain_ollama import OllamaEmbeddings
import os

embedding_function= OllamaEmbeddings(model="nomic-embed-text")

def insert_vector(documents):
    texts = [doc.page_content for doc in documents]    
    metadatas = [doc.metadata for doc in documents]   

    db_dir = "./database"
    os.makedirs(db_dir, exist_ok=True)

    db_path = os.path.join(db_dir, "vss.db")

    db = SQLiteVSS.from_texts(
        texts=texts,
        embedding=embedding_function,
        metadatas=metadatas,                
        table="document",
        db_file=db_path,
    )
    return db


def db_connection():
    db_dir = "./database"
    db_path = os.path.join(db_dir, "vss.db")
    connection = SQLiteVSS.create_connection(db_file=db_path)
    db = SQLiteVSS(
    table="document", embedding=embedding_function, connection=connection)
    return db