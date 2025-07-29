import re
from datetime import datetime
from langchain.schema import Document
from dto.payload_validation import DocumentMetadata
from zoneinfo import ZoneInfo


sentences_per_paragraph = 5
paragraphs_per_page = 10


def split_into_paragraphs(text):
    try:
        sentences = re.split(r'(?<=[.?!])\s+(?=[A-Z"])', text)
        paragraphs = []
        for i in range(0, len(sentences), sentences_per_paragraph):
            paragraph = " ".join(sentences[i : i + sentences_per_paragraph])
            paragraphs.append(paragraph.strip())
        return paragraphs
    except Exception as e:
        raise RuntimeError(f"Error in split_into_paragraphs: {e}")


def split_into_pages(paragraphs):
    try:
        pages = []
        for i in range(0, len(paragraphs), paragraphs_per_page):
            page = paragraphs[i : i + paragraphs_per_page]
            pages.append(page)
        return pages
    except Exception as e:
        raise RuntimeError(f"Error in split_into_pages: {e}")
