from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import os
import shutil
from langchain.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.prompts import PromptTemplate
from langchain_ollama.llms import OllamaLLM
from langchain_ollama import ChatOllama
from langchain.chains.retrieval_qa.base import RetrievalQA

from db import insert_vector, db_connection

app = FastAPI()


@app.post("/ingest-pdf")
async def ingest_pdf(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    # Save uploaded file to a temporary location
    temp_file_path = f"/tmp/{file.filename}"
    with open(temp_file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        print(f"Loading PDF from: {temp_file_path}")
        loader = PyPDFLoader(temp_file_path)
        doc_pages = loader.load()
        print(f"Loaded {len(doc_pages)} pages from PDF.")

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, chunk_overlap=200
        )
        texts = text_splitter.split_documents(doc_pages)
        print(f"Split PDF into {len(texts)} text chunks.")

        # Call your existing vector insertion function
        insrt = insert_vector(texts)

        return {"message": "PDF ingested successfully."}
    finally:
        # Cleanup the temp file
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)


@app.get("/QA")
async def qa(question: str):
    db = db_connection()

    prompt_template = """
        Use the following pieces of context to answer the question at the end. If you don't know the answer, just say that you don't know, don't try to make up an answer.

        {context}

        Question: {question}
        Helpful Answer:
        """
    RAG_PROMPT = PromptTemplate(
        template=prompt_template, input_variables=["context", "question"]
    )

    llm = ChatOllama(
        model="llama3",
        temperature=0.8,
        num_predict=256,
    )

    retriever = db.as_retriever(search_type="similarity", search_kwargs={"k": 5})

    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        return_source_documents=True,
        chain_type_kwargs={"prompt": RAG_PROMPT},
    )

    result = qa_chain.invoke({"query": question}) 

    return result