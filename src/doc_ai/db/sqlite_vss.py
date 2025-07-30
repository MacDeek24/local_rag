from langchain_community.vectorstores import SQLiteVSS
from langchain_ollama import OllamaEmbeddings
import os
from langchain_core.documents import Document
from src.doc_ai.config.settings import DB_DIR, VECTOR_DB, USER_DB
import sqlite3
import uuid


embedding_function= OllamaEmbeddings(model="nomic-embed-text")


os.makedirs(DB_DIR, exist_ok=True)
db_path = os.path.join(DB_DIR, VECTOR_DB)
user_db_path=os.path.join(DB_DIR, USER_DB)

def insert_vector(documents):
    try:
        texts = [doc.page_content for doc in documents]    
        metadatas = [doc.metadata for doc in documents]   

        db = SQLiteVSS.from_texts(
            texts=texts,
            embedding=embedding_function,
            metadatas=metadatas,                
            table="document",
            db_file=db_path,
        )
        return db
    except Exception as e:
        raise RuntimeError(f"Error inserting vector: {str(e)}")

def db_connection():
    try:
        connection = SQLiteVSS.create_connection(db_file=db_path)
        db = SQLiteVSS(table="document", embedding=embedding_function, connection=connection)
        return db
    except Exception as e:
        raise RuntimeError(f"Error in db_connection: {e}")


def user_init_db():
    try:
        conn = sqlite3.connect(user_db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY
            )
        """)
        conn.commit()
        conn.close()
    except Exception as e:
        raise RuntimeError(f"Error in user_init_db: {e}")

def fetch_user_id() -> str:
    try:
        user_init_db()
        conn = sqlite3.connect(user_db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT user_id FROM users LIMIT 1")
        row = cursor.fetchone()

        if row:
            user_id = row[0]
        else:
            user_id = str(uuid.uuid4())
            cursor.execute("INSERT INTO users (user_id) VALUES (?)", (user_id,))
            conn.commit()

        conn.close()
        return user_id
    except Exception as e:
        raise RuntimeError(f"Error in fetch_user_id: {e}")

def get_document_count_by_user_id(user_id: str) -> int:
    db_path = os.path.join("./database", VECTOR_DB)

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM document WHERE metadata LIKE ?", [f'%{user_id}%'])
        count = cursor.fetchone()[0]

        conn.close()
        return count

    except Exception as e:
        raise RuntimeError(f"Error in get_document_count_by_user_id for user_id={user_id}: {e}")

