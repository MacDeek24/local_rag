import os
from config.settings import DOCUMENT_FOLDER, IMAGE_FOLDER
import shutil

directory=[DOCUMENT_FOLDER,IMAGE_FOLDER]
def ensure_document_folder():
    for folder in directory:
        if not os.path.exists(folder):
            os.makedirs(folder)

def save_uploaded_pdf(file_content: bytes, filename: str):
    ensure_document_folder()
    base_filename = filename.replace(" ", "_")

    file_path = os.path.join(DOCUMENT_FOLDER, base_filename)

    with open(file_path, "wb") as f:
        f.write(file_content)

    return file_path

def delete_folder():
    for folder in directory:
        if os.path.exists(folder):
            shutil.rmtree(folder)