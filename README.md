## Deployed Backend Base URL:

https://rag-pdf-chatbot-backend-6ath.onrender.com/docs

# RAG PDF Chatbot Backend

A production-style FastAPI backend for a multi-user Retrieval-Augmented Generation (RAG) chatbot.

This backend allows users to:
- Authenticate securely using JWT
- Upload PDFs and text documents
- Store embeddings in Pinecone
- Chat with uploaded documents using OpenAI
- Stream AI responses in real-time
- Persist chat history and sessions
- Store uploaded files in Firebase Storage

---

# Live API Documentation

Swagger Docs:

```text
https://rag-pdf-chatbot-backend-6ath.onrender.com/docs
```

---

# Features

## Authentication
- JWT-based authentication
- Secure password hashing using `pbkdf2_sha256`
- Login & Signup APIs

## RAG Pipeline
- PDF ingestion
- Text chunking
- OpenAI embeddings
- Pinecone vector database
- Similarity search retrieval

## Chat System
- Context-aware document chat
- Streaming responses
- Persistent chat history
- Multi-session conversations

## File Uploads
- PDF upload support
- Firebase Storage integration
- Background PDF processing
- Upload status tracking

## Database
- SQLAlchemy ORM
- User management
- Chat session storage
- Message persistence
- Upload tracking

## Logging
- Centralized structured logging

---

# Tech Stack

| Technology | Usage |
|---|---|
| FastAPI | Backend framework |
| OpenAI | LLM + embeddings |
| Pinecone | Vector database |
| Firebase Storage | PDF storage |
| SQLAlchemy | ORM |
| LangChain | RAG orchestration |
| PyMuPDF | PDF parsing |
| JWT | Authentication |
| Render | Deployment |

---

# Project Structure

```text
app/
├── auth/
│   └── auth.py
│
├── core/
│   ├── deps.py
│   └── logger.py
│
├── db/
│   ├── database.py
│   └── models.py
│
├── routes/
│   ├── auth.py
│   ├── chat.py
│   └── upload.py
│
├── schemas/
│   └── chat_schema.py
│
├── services/
│   ├── chat_history_service.py
│   ├── firebase_service.py
│   ├── pinecone_service.py
│   ├── rag_service.py
│   └── session_service.py
│
├── vectorstore/
└── main.py
```

---

# System Architecture

```text
User
  ↓
FastAPI Routes
  ↓
Services Layer
  ↓
--------------------------------
| OpenAI                    |
| Pinecone Vector Database  |
| Firebase Storage          |
| SQL Database              |
--------------------------------
```

---

# Authentication Flow

```text
Signup/Login
    ↓
Password Hashing
    ↓
JWT Token Creation
    ↓
Protected Routes
```

---

# RAG Pipeline Flow

```text
PDF Upload
    ↓
PyMuPDF Loader
    ↓
Text Chunking
    ↓
OpenAI Embeddings
    ↓
Pinecone Storage
    ↓
Similarity Search
    ↓
LLM Response
```

---

# Vector Database Structure

Each document chunk is stored in Pinecone as:

```json
{
  "id": "vector-id",
  "values": [0.12, -0.45, 0.88],
  "metadata": {
    "text": "document chunk",
    "source": "uploaded_pdf.pdf",
    "page": 1
  },
  "namespace": "user_id"
}
```

---

# Environment Variables

Create a `.env` file in the root directory.

```env
OPENAI_API_KEY=your_openai_key
PINECONE_API_KEY=your_pinecone_key
DATABASE_URL=your_database_url
SECRET_KEY=your_secret_key
FIREBASE_BUCKET=your_bucket_name
```

---

# Installation

## Clone Repository

```bash
git clone <your_repo_url>
cd backend
```

## Create Virtual Environment

```bash
python -m venv venv
```

## Activate Environment

### Windows

```bash
venv\Scripts\activate
```

### Linux/Mac

```bash
source venv/bin/activate
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Run Server

```bash
uvicorn app.main:app --reload
```

Server will run on:

```text
http://127.0.0.1:8000
```

Swagger docs:

```text
http://127.0.0.1:8000/docs
```

---

# API Endpoints

## Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/signup` | Create user |
| POST | `/auth/login` | Login user |

---

## Chat

| Method | Endpoint | Description |
|---|---|---|
| POST | `/chat` | Normal chat |
| POST | `/chat/stream` | Streaming chat |

---

## Upload

| Method | Endpoint | Description |
|---|---|---|
| POST | `/upload` | Upload text |
| POST | `/upload/pdf` | Upload PDF |
| GET | `/upload/status/{upload_id}` | Check upload status |

---

# Example Login Request

```json
POST /auth/login

{
  "username": "john",
  "password": "123456"
}
```

---

# Example Chat Request

```json
POST /chat

{
  "question": "What is AI?"
}
```

---

# Multi-User Isolation

Each user's vectors are isolated using Pinecone namespaces.

Example:

```python
namespace=user_id
```

This ensures:
- Secure retrieval
- User-specific embeddings
- Multi-tenant architecture

---

# Production Features

- JWT Authentication
- Structured Logging
- Streaming Responses
- Background Tasks
- Pinecone Vector Search
- Firebase File Storage
- Multi-user Support
- Persistent Chat History
- Scalable Service Architecture

---

# Future Improvements

- Alembic migrations
- Docker support
- Kubernetes deployment
- Redis caching
- Async SQLAlchemy
- Rate limiting
- API versioning
- Role-based access control
- File metadata filtering

---


