import os
import subprocess
from config.settings import DOCUMENT_FOLDER
import docx2pdf

def convert_doc_to_pdf(input_file):
    try:
        dir_name, file_name = os.path.split(input_file)
        base_name, _ = os.path.splitext(file_name)
        output_dir=DOCUMENT_FOLDER

        output_file =  f"{base_name}.pdf"   
        docx2pdf.convert(input_file, output_dir)
   
        return os.path.join(output_dir, output_file)
    except Exception as e:
        raise RuntimeError(f"Error in convert doc to pdf:{e}")
