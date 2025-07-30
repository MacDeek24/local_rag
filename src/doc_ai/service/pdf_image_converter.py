import os
import numpy as np
from PIL import Image
from src.doc_ai.config.settings import IMAGE_FOLDER

def pdf_page_to_image(doc, page_number,doc_name):
    try:
        page = doc.load_page(page_number)
        pix = page.get_pixmap(dpi=300)
        img_data = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)

        image = Image.fromarray(img_data)
        img_path = os.path.join(IMAGE_FOLDER, f"{doc_name}_page_{page_number + 1}.jpg")
        image.save(img_path, "JPEG")

        return img_path
    except Exception as e:
        raise RuntimeError(f"Error converting page {page_number} to image: {e}")
