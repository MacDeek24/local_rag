import dotenv
import os

dotenv.load_dotenv()
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DOCUMENT_FOLDER = os.path.join(BASE_DIR, "Document")
IMAGE_FOLDER = os.path.join(BASE_DIR, "Image")

DB_DIR = os.getenv("DB_DIR")
VECTOR_DB = os.getenv("VECTOR_DB")
USER_DB = os.getenv("USER_DB")
CONVERSATION_DB=os.getenv("CONVERSATION_DB")


os.makedirs(DB_DIR, exist_ok=True)
vector_db_path = os.path.join(DB_DIR, VECTOR_DB)
user_db_path=os.path.join(DB_DIR, USER_DB)
conversation_db_path = os.path.join(DB_DIR, CONVERSATION_DB)


LLAMAFILE_URL = os.getenv("LLAMAFILE_URL", "http://localhost:8080")
LLAMAFILE_MODEL = os.getenv("LLAMAFILE_MODEL")

VECTOR_TABLE_NAME = os.getenv("VECTOR_TABLE_NAME", "document")
