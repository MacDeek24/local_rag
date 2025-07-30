from langchain_core.retrievers import BaseRetriever
from langchain_core.documents import Document
from typing import List, Any
from langchain_core.callbacks import CallbackManagerForRetrieverRun
import json

class SqliteRetriever(BaseRetriever):
    doc_id: str
    conn: Any

    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> List[Document]:
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT text, metadata FROM document WHERE metadata LIKE ?", [f'%{self.doc_id}%'])
            rows = cursor.fetchall()

            documents = [
                Document(page_content=row[0], metadata=json.loads(row[1]))
                for row in rows
            ]

            return documents
        except Exception as e:
            raise RuntimeError(f"Error in _get_relevant_documents: {e}")
