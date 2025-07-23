from langchain.text_splitter import RecursiveCharacterTextSplitter

def split_document(documents,iamge_path):
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=2000, chunk_overlap=100)
    split_documents = text_splitter.split_documents(documents)
    return split_documents