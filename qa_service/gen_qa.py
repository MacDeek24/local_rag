from langchain.chains.retrieval_qa.base import RetrievalQA
from langchain_ollama import ChatOllama
from langchain.prompts import PromptTemplate
from db.sqlite_vss import db_connection, get_document_count_by_user_id, fetch_user_id


def gen_qa_pipeline(question):
    db=db_connection()
    user_id=fetch_user_id()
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
    k=get_document_count_by_user_id(user_id)

    print("k : ",k)

    retriever = db.as_retriever(
        search_type="similarity", 
        search_kwargs={ 
            "k": k,})

    
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        return_source_documents=True,
        chain_type_kwargs={"prompt": RAG_PROMPT},
    )

    result = qa_chain.invoke({"query": question})

    return result
