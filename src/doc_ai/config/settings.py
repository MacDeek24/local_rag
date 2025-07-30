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

