from pydantic import BaseModel
from typing import Optional

class DocumentMetadata(BaseModel):
    page_num: int
    doc_id: str
    user_id: str
    is_readable: bool
    source_path: Optional[str]
    file_extension: str
    doc_type: str
    total_pages: Optional[int]

class DocumentPayload(BaseModel):
    file_path: str
    doc_name: str
    source_path: str
    file_extension: str
    doc_id: str
    user_id: str
    