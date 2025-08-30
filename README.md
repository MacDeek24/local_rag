# Project Overview

This project consists of two main AI services built with FastAPI:

1. **Document AI Service**  
   A service that processes documents (PDF, DOCX, TXT), extracts text and metadata, and provides question-answering capabilities using a Retrieval-Augmented Generation (RAG) pipeline.

2. **AI Tutor Service**  
   A conversational AI service that allows users to create conversations, ask questions, and receive AI-generated responses.

---

# Project Structure

- `main.py`  
  The main FastAPI application entry point. It initializes both Document AI and AI Tutor services, sets up routes, and middleware.

- `src/doc_ai/`  
  Contains the Document AI service implementation:
  - `service/`  
    Core document processing logic including PDF processing, text extraction, document conversion, and question answering pipelines.
  - `qa_service/`  
    Implements RAG-based question answering and summary generation.
  - `db/`  
    Database initialization and SQLite APIs for storing documents, conversations, and vectors.
  - `dto/`  
    Data transfer objects and payload validation.
  - `custom_retriever/`  
    Custom retriever implementation for vector search.
  - `config/`  
    Configuration and environment settings.
  - `utils/`  
    Utility functions such as file handling.

- `src/ai_tutor/`  
  Contains the AI Tutor service implementation:
  - `db/`  
    Database models and session management for conversations and messages.
  - `models/`  
    Pydantic models for request and response validation.
  - `services/`  
    Chat service handling conversation creation, message addition, and interaction with the Ollama language model API.

---

# Document AI Service Workflow

1. **Document Upload**  
   Users upload documents via `/api/v1/docai-microservice/create`. Supported formats are PDF, DOCX, and TXT.

2. **Document Processing**  
   - PDFs are processed page-by-page: pages are converted to images, OCR is performed, and text is extracted.
   - DOCX files are converted to PDF before processing.
   - TXT files are processed directly.
   Extracted text is split into chunks and stored as vectors in a vector database.

3. **Question Answering**  
   Users can ask questions related to documents via `/api/v1/docai-microservice`. The RAG pipeline uses a custom SQLite retriever and the Ollama language model to generate answers.

4. **Additional Features**  
   - Generate summaries of documents.
   - Fetch document details and conversation history.
   - Rename or delete documents and associated conversations.

---

# AI Tutor Service Workflow

1. **Conversation Management**  
   Users can create, list, retrieve, and delete conversations via API endpoints under `/api/v1/ai-chat`.

2. **Messaging**  
   Users send messages to a conversation. The service sends the conversation context to the Ollama language model API and stores the assistant's response.

---

# Key Files and Their Purpose

- `main.py`  
  Application entry point, route definitions for both services.

- `src/doc_ai/service/process_document.py`  
  Handles document type detection and delegates processing.

- `src/doc_ai/service/pdf_process.py`  
  Processes PDF documents: converts pages to images, extracts text, builds documents, and inserts vectors.

- `src/doc_ai/qa_service/rag_qa.py`  
  Implements the RAG pipeline for question answering using Langchain and Ollama.

- `src/ai_tutor/services/chat_service.py`  
  Manages AI Tutor conversations and messaging, interacts with Ollama API.

- `src/doc_ai/config/settings.py`  
  Loads environment variables and configures paths and database locations.

---

# Running the Project

1. Install dependencies from `requirements1.txt`:

   ```bash
   pip install -r requirements1.txt
   ```

2. Set up environment variables as per `.env` file or your configuration, including database paths and Ollama model settings.

3. Run the FastAPI application:

   ```bash
   uvicorn main:app --reload
   ```

4. Access the API documentation at `http://localhost:8000/docs`.

---

# Summary

This project provides a powerful combination of document understanding and conversational AI services. The Document AI service enables document ingestion, processing, and question answering, while the AI Tutor service offers a chat interface powered by the Ollama language model.

The modular design allows easy extension and integration of new document types, AI models, and features.

For any questions or contributions, please refer to the source code and API documentation.
