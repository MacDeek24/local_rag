import sqlite3
import json
from src.doc_ai.config.settings import vector_db_path, VECTOR_TABLE_NAME
import os

def get_document_detail_by_doc_id(doc_id: str):
    try:
        db = sqlite3.connect(vector_db_path)
        cursor = db.cursor()
        cursor.execute(f"SELECT * FROM {VECTOR_TABLE_NAME} WHERE metadata LIKE ?", [f'%{doc_id}%'])
        row = cursor.fetchone()
        
        metedata =row[2]
        try:
            metadata = json.loads(metedata)
        except json.JSONDecodeError:
            raise ValueError(f"Metadata is not valid JSON: {metedata}")
        
      

        file_name = metadata.get("source_path")
        user_id = metadata.get("user_id")
        doc_id = metadata.get("doc_id")
        total_pages = metadata.get("total_pages")
        createdAt=metadata.get("created_at")
        is_readable=metadata.get("is_readable")
        file_extension=metadata.get("file_extension")
        doc_type=metadata.get("type")

        return {
            "success": True,
            "message": "Document fetched successfully",
            "data":{
                "file_name": file_name,
                "user_id": user_id,
                "doc_id": doc_id,
                "total_pages": total_pages, 
                "createdAt": createdAt,
                "is_readable": is_readable,
                "file_extension": file_extension,
                "doc_type": doc_type
            }
            }
        
    except Exception as e:
        raise RuntimeError(f"Error in get_document_detail_by_doc_id for doc_id={doc_id}: {e}")
    finally:
        db.close()


def delete_document_from_vector_db(doc_id: str):
    try:

        db = sqlite3.connect(vector_db_path)
        cursor = db.cursor()

        # Check if the document exists
        cursor.execute(f"SELECT * FROM {VECTOR_TABLE_NAME} WHERE metadata LIKE ?", [f'%{doc_id}%'])
        if not cursor.fetchone():
            raise ValueError("Document not found in vector DB")

        # Delete document row
        cursor.execute(f"DELETE FROM {VECTOR_TABLE_NAME} WHERE metadata LIKE ?", [f'%{doc_id}%'])
        db.commit()
    except Exception as e:
        raise RuntimeError(f"Error deleting document from vector DB: {e}")
    finally:
        db.close()


def fetch_all_documents():
    try:
        conn = sqlite3.connect(vector_db_path)
        cursor = conn.cursor()

        cursor.execute(f"SELECT metadata FROM {VECTOR_TABLE_NAME}")
        rows = cursor.fetchall()

        documents = []
        seen_doc_ids = set()

        for (meta_json,) in rows:
            try:
                metadata = json.loads(meta_json)
                doc_id = metadata.get("doc_id")

                # Skip if doc_id already seen
                if doc_id in seen_doc_ids:
                    continue
                seen_doc_ids.add(doc_id)

                documents.append({
                    "user_id": metadata.get("user_id"),
                    "doc_id": doc_id,
                    "file_name": metadata.get("source_path"),
                    "total_page": metadata.get("total_pages"),
                    "created_at": metadata.get("created_at"),
                    "file_extension": metadata.get("file_extension"),
                    "file_type": metadata.get("type"),
                    "is_readeble": metadata.get("is_readable", False)
                })
            except Exception as e:
                continue  # Skip malformed metadata

        return {
            "message": "Documents fetched successfully",
            "success": True,
            "data": documents
        }

    except Exception as e:
        raise RuntimeError(f"Error fetching documents: {e}")
    finally:
        conn.close()


def get_document_text_by_doc_id(doc_id: str):
     try:
        conn = sqlite3.connect(vector_db_path)
        cursor = conn.cursor()

        cursor.execute(f"SELECT metadata, text FROM {VECTOR_TABLE_NAME} WHERE metadata LIKE ?", [f'%{doc_id}%'])
        rows = cursor.fetchall()

        page_chunks = {}

        for (meta_json, text) in rows:
            try:
                metadata = json.loads(meta_json)
                if metadata.get("doc_id") != doc_id:
                    continue

                page_number = metadata.get("page")
                order = metadata.get("order")

                if page_number is not None and order is not None:
                    if page_number not in page_chunks:
                        page_chunks[page_number] = []
                    page_chunks[page_number].append((order, text.strip() if text else ""))
            except Exception:
                continue  # skip malformed rows

        # Build output by sorting chunks within each page by order
        pages = []
        for page_number in sorted(page_chunks):
            chunks = sorted(page_chunks[page_number], key=lambda x: x[0])
            merged_text = "\n".join([chunk_text for _, chunk_text in chunks])
            pages.append({
                "pageNumber": page_number,
                "pageContent": merged_text
            })

        return {
            "message": "Document fetched successfully",
            "success": True,
            "data":{
                "doc_i  d": doc_id,
                "totalPages": len(pages),
                "pages": pages
        }}
     except Exception as e:
        raise RuntimeError(f"Error in get_document_text_by_doc_id for doc_id={doc_id}: {e}")  
     finally:
        conn.close()  


def rename_document(doc_id: str, new_file_name: str):
    try:
        conn = sqlite3.connect(vector_db_path)
        cursor = conn.cursor()

        # Fetch all rows
        cursor.execute(f"SELECT rowid, metadata FROM {VECTOR_TABLE_NAME}")
        rows = cursor.fetchall()

        for rowid, meta_json in rows:
            try:
                metadata = json.loads(meta_json)

                if metadata.get("doc_id") != doc_id:
                    continue

                old_path = metadata.get("source_path", "")
                if not old_path:
                    continue

                # Get file extension
                _, ext = os.path.splitext(old_path)

                # Reconstruct new source_path
                dir_name = os.path.dirname(old_path)
                new_path = os.path.join(dir_name, f"{new_file_name}{ext}")

                metadata["source_path"] = new_path

                # Update metadata in DB
                updated_meta = json.dumps(metadata)
                cursor.execute(f"UPDATE {VECTOR_TABLE_NAME} SET metadata = ? WHERE rowid = ?", [updated_meta, rowid])

            except Exception:
                continue  # Skip bad rows

        conn.commit()

    except Exception as e:
        raise RuntimeError(f"Error renaming source_path: {e}")

    finally:
        conn.close()