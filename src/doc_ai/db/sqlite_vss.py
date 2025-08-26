from langchain_community.vectorstores import SQLiteVSS

import os
from langchain_core.documents import Document
from src.doc_ai.config.settings import  (vector_db_path, VECTOR_TABLE_NAME)
import sqlite3
import uuid
from src.doc_ai.db.database_init import User
import json
from langchain_community.embeddings import LlamafileEmbeddings
from src.doc_ai.db.session_manage import get_user_db_session


embedding_function = LlamafileEmbeddings(base_url="http://localhost:8081")

def insert_vector(documents):
    try:
        texts = [doc.page_content for doc in documents]    
        metadatas = [doc.metadata for doc in documents]   

        db = SQLiteVSS.from_texts(
            texts=texts,
            embedding=embedding_function,
            metadatas=metadatas,                
            table=VECTOR_TABLE_NAME,
            db_file=vector_db_path,
        )
        return db
    except Exception as e:
        raise RuntimeError(f"Error inserting vector: {str(e)}")


def db_connection():
    try:
        connection = SQLiteVSS.create_connection(db_file=vector_db_path)
        db = SQLiteVSS(table=VECTOR_TABLE_NAME, embedding=embedding_function, connection=connection)
        return db
    except Exception as e:
        raise RuntimeError(f"Error in db_connection: {e}")


def fetch_user_id() -> str:
    try:
        session = next(get_user_db_session())
        user = session.query(User).first()

        if user:
            user_id = user.user_id
        else:
            user_id = str(uuid.uuid4())
            new_user = User(user_id=user_id)
            session.add(new_user)
            session.commit()

        session.close()
        return user_id
    except Exception as e:
        raise RuntimeError(f"Error in fetch_user_id: {e}")


def get_document_count_by_user_id(user_id: str) -> int:
    try:
        conn = sqlite3.connect(vector_db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM document WHERE metadata LIKE ?", [f'%{user_id}%'])
        count = cursor.fetchone()[0]

        conn.close()
        return count

    except Exception as e:
        raise RuntimeError(f"Error in get_document_count_by_user_id for user_id={user_id}: {e}")


def fetch_max_order(doc_id: str):
    try:
        db = sqlite3.connect(vector_db_path)
        cursor = db.cursor()
        cursor.execute("SELECT metadata FROM document WHERE metadata LIKE ?", [f'%{doc_id}%'])
        rows = cursor.fetchall()
     
        max_order = -1
        for (meta_json,) in rows:
            try:
                metadata = json.loads(meta_json)
                if metadata.get("doc_id") == doc_id:
                    order_val = metadata.get("order", -1)
                    if isinstance(order_val, int) and order_val > max_order:
                        max_order = order_val
            except Exception:
                continue    
        if max_order is None:
            max_order = 0
        return max_order
    except Exception as e:
        raise RuntimeError(f"Error fetching max order: {e}")
    finally:
        db.close()