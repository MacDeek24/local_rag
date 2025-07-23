from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from src.process_document import document_provider
from utils.file_utils import save_uploaded_pdf,delete_folder
app = FastAPI()


@app.post("/ingest-pdf")
async def ingest_pdf(file: UploadFile = File(...)):
    try:
        content = await file.read()
        file_path = save_uploaded_pdf(content, file.filename)    
        result = document_provider(file_path)
        return result
    
    except Exception as e:
        raise HTTPException(status_code=400, detail="Error ingesting PDF")
    # finally:
    #     delete_folder()


# @app.get("/QA")
# async def qa(question: str):
#     db = db_connection()

#     prompt_template = """
#         Use the following pieces of context to answer the question at the end. If you don't know the answer, just say that you don't know, don't try to make up an answer.

#         {context}

#         Question: {question}
#         Helpful Answer:
#         """
#     RAG_PROMPT = PromptTemplate(
#         template=prompt_template, input_variables=["context", "question"]
#     )

#     llm = ChatOllama(
#         model="llama3",
#         temperature=0.8,
#         num_predict=256,
#     )

#     retriever = db.as_retriever(search_type="similarity", search_kwargs={"k": 5})

#     qa_chain = RetrievalQA.from_chain_type(
#         llm=llm,
#         chain_type="stuff",
#         retriever=retriever,
#         return_source_documents=True,
#         chain_type_kwargs={"prompt": RAG_PROMPT},
#     )

#     result = qa_chain.invoke({"query": question}) 

#     return result