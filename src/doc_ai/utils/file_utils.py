import os
from src.doc_ai.config.settings import DOCUMENT_FOLDER, IMAGE_FOLDER
import shutil

directory=[DOCUMENT_FOLDER,IMAGE_FOLDER]
def ensure_document_folder():
    try:
        for folder in directory:
            if not os.path.exists(folder):
                os.makedirs(folder)
    except Exception as e:
        raise RuntimeError(f"Error in ensure_document_folder: {e}")

def save_uploaded_pdf(file_content: bytes, filename: str):
    try:
        print("save_uploaded_pdf")
        ensure_document_folder()
        base_filename = filename.replace(" ", "_")

        file_path = os.path.join(DOCUMENT_FOLDER, base_filename)

        with open(file_path, "wb") as f:
            f.write(file_content)

        return file_path

    except Exception as e:
        raise RuntimeError(f"Error in save_uploaded_pdf: {e}")


def delete_folder():
    try:
        for folder in directory:
            if os.path.exists(folder):
                shutil.rmtree(folder)
    except Exception as e:
        raise RuntimeError(f"Error in delete_folder: {e}")