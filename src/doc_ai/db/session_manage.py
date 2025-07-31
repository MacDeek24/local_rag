from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.doc_ai.config.settings import user_db_path,conversation_db_path

user_engine = create_engine(f"sqlite:///{user_db_path}", connect_args={"check_same_thread": False})
conversation_engine = create_engine(f"sqlite:///{conversation_db_path}", connect_args={"check_same_thread": False})

ConversationSessionLocal = sessionmaker(bind=conversation_engine, autocommit=False, autoflush=False)
SessionLocal = sessionmaker(bind=user_engine)

def get_user_db_session():
    try:
        db = SessionLocal()
        yield db
    finally:
        db.close()


def get_conversation_db_session():
    try:
        db = ConversationSessionLocal()
        yield db
    finally:
        db.close()