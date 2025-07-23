import os
import subprocess
from config.settings import DOCUMENT_FOLDER


def convert_doc_to_pdf(input_file):
    try:
        dir_name, file_name = os.path.split(input_file)
        base_name, _ = os.path.splitext(file_name)
        output_dir=DOCUMENT_FOLDER
   
        output_file =  f"{base_name}.pdf"
        subprocess.run(["libreoffice", "--headless", "--convert-to", "pdf", input_file, "--outdir", output_dir])
        
        return os.path.join(output_dir, output_file)
    except Exception as e:
        raise RuntimeError(f"Error in convert doc to pdf:{e}")
