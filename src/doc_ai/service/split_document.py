from langchain.text_splitter import RecursiveCharacterTextSplitter

def split_document(documents):
    try:
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=2000, chunk_overlap=100)
        split_documents = text_splitter.split_documents(documents)
        return split_documents
    except Exception as e:
        raise RuntimeError(f"Error in split_document: {e}")
        