from langchain_community.vectorstores import SQLiteVSS

import os
from langchain_core.documents import Document
from src.doc_ai.config.settings import  (vector_db_path, VECTOR_TABLE_NAME)
import sqlite3
import uuid
from src.doc_ai.db.database_init import User
import json
from langchain_ollama import OllamaEmbeddings
from langchain_community.embeddings import LlamafileEmbeddings

embedder = LlamafileEmbeddings()

def insert_vector(documents):
    try:
        texts = [doc.page_content for doc in documents]    
        metadatas = [doc.metadata for doc in documents]   

        db = SQLiteVSS.from_texts(
            texts=texts,
            embedding=embedder,
            metadatas=metadatas,                
            table=VECTOR_TABLE_NAME,
            db_file=vector_db_path,
        )
        return db
    except Exception as e:
        raise RuntimeError(f"Error inserting vector: {str(e)}")


def db_connection():
    try:
        db=sqlite3.connect(vector_db_path)
        return db
    except Exception as e:
        raise RuntimeError(f"Error in db_connection: {e}")
    


def fetch_user_id(session) -> str:
    try:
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


def get_document_count_by_user_id(user_id: str,conn) -> int:
    try:
        cursor = conn.cursor()

        cursor.execute(f"SELECT COUNT(*) FROM {VECTOR_TABLE_NAME} WHERE metadata LIKE ?", [f'%{user_id}%'])
        count = cursor.fetchone()[0]
        return count

    except Exception as e:
        raise RuntimeError(f"Error in get_document_count_by_user_id for user_id={user_id}: {e}")


def fetch_max_order(doc_id: str,db):
    try:
        cursor = db.cursor()
        cursor.execute(f"SELECT metadata FROM {VECTOR_TABLE_NAME} WHERE metadata LIKE ?", [f'%{doc_id}%'])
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

