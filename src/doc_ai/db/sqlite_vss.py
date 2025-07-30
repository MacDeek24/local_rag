from langchain_community.vectorstores import SQLiteVSS
from langchain_ollama import OllamaEmbeddings
import os
from langchain_core.documents import Document
from src.doc_ai.config.settings import DB_DIR, VECTOR_DB, USER_DB, CONVERSATION_DB
import sqlite3
import uuid
from sqlalchemy import create_engine
from src.doc_ai.db.database_models import Base,user_base, User
from sqlalchemy.orm import sessionmaker
import json

embedding_function= OllamaEmbeddings(model="nomic-embed-text")

os.makedirs(DB_DIR, exist_ok=True)
# vecrtor database
db_path = os.path.join(DB_DIR, VECTOR_DB)
# user database
user_db_path=os.path.join(DB_DIR, USER_DB)
# conversation database
conversation_db_path = os.path.join(DB_DIR, CONVERSATION_DB)

vector_enine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
user_engine = create_engine(f"sqlite:///{user_db_path}", connect_args={"check_same_thread": False})
conversation_engine = create_engine(f"sqlite:///{conversation_db_path}", connect_args={"check_same_thread": False})

ConversationSessionLocal = sessionmaker(bind=conversation_engine, autocommit=False, autoflush=False)
SessionLocal = sessionmaker(bind=user_engine)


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
        user_base.metadata.create_all(user_engine)
    except Exception as e:
        raise RuntimeError(f"Error in user_init_db: {e}")


def fetch_user_id() -> str:
    try:
        user_init_db()
        session = SessionLocal()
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


def conversation_init_db():
    try:
        Base.metadata.create_all(conversation_engine)
    except Exception as e:
        raise RuntimeError(f"Error in conversation_init_db: {e}")


def get_document_detail_by_doc_id(doc_id: str):
    try:
        db = sqlite3.connect(db_path)
        cursor = db.cursor()
        cursor.execute("SELECT * FROM document WHERE metadata LIKE ?", [f'%{doc_id}%'])
        row = cursor.fetchone()
        
        metedata =row[2]
        try:
            metadata = json.loads(metedata)
        except json.JSONDecodeError:
            raise ValueError(f"Metadata is not valid JSON: {metedata}")
        
      

        file_name = metadata.get("source_path")  # your example JSON uses "source_path", not "file_name"
        user_id = metadata.get("user_id")
        doc_id = metadata.get("doc_id")
        total_pages = metadata.get("total_pages")
        createdAt=metadata.get("created_at")
        is_readable=metadata.get("is_readable")
        file_extension=metadata.get("file_extension")
        doc_type=metadata.get("type")

        return {
            "success": True,
            "message": "Document fetched successfully",
            "data":{
                "file_name": file_name,
                "user_id": user_id,
                "doc_id": doc_id,
                "total_pages": total_pages, 
                "createdAt": createdAt,
                "is_readable": is_readable,
                "file_extension": file_extension,
                "doc_type": doc_type
            }
            }
        
    except Exception as e:
        raise RuntimeError(f"Error in get_document_detail_by_doc_id for doc_id={doc_id}: {e}")
