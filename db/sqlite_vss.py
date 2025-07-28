from langchain_community.vectorstores import SQLiteVSS
from langchain_ollama import OllamaEmbeddings
import os
from langchain_core.documents import Document
import sqlite3
import uuid

embedding_function= OllamaEmbeddings(model="nomic-embed-text")

db_dir = "./database"
db_path = os.path.join(db_dir, "vss.db")
user_db_path=os.path.join("./database", "user.db")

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


def user_init_db():
    
    conn = sqlite3.connect(user_db_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id TEXT PRIMARY KEY
        )
    """)
    conn.commit()
    conn.close()

def fetch_user_id() -> str:
    user_init_db()
    conn = sqlite3.connect(user_db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT user_id FROM users LIMIT 1")
    row = cursor.fetchone()

    if row:
        user_id = row[0]
        print(f"[INFO] Found existing user_id: {user_id}")
    else:
        user_id = str(uuid.uuid4())
        cursor.execute("INSERT INTO users (user_id) VALUES (?)", (user_id,))
        conn.commit()
        print(f"[INFO] Created new user_id: {user_id}")

    conn.close()
    return user_id

def get_document_count_by_user_id(user_id: str) -> int:
    db_path = os.path.join("./database", "vss.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM document WHERE metadata LIKE ?", [f'%{user_id}%'])
    count = cursor.fetchone()[0]

    conn.close()
    return count

