# Agentic RAG Q&A System

A Document Ingestion and Agentic Retrieval-Augmented Generation (RAG) Question-Answering System built with modern technologies and clean architecture principles.

## Features

- **Document Upload**: Support for PDF, TXT, and DOCX files
- **Automatic Processing**: Documents are chunked, embedded, and indexed automatically
- **Semantic Search**: Vector similarity search using QDrant
- **Agentic RAG**: LangGraph-based agent with query analysis, retrieval, grading, and answer generation
- **Streaming Responses**: Real-time answer generation with SSE
- **Citations**: Answers include source citations for verification

## Tech Stack

### Backend
- **FastAPI**: Modern Python web framework
- **LangGraph**: Agent orchestration framework
- **QDrant**: Vector database (in-memory mode)
- **Ollama**: Local LLM and embeddings (llama3.2 + nomic-embed-text)
- **Clean Architecture**: Domain-driven design with clear separation of concerns

### Frontend
- **Next.js 14**: React framework with App Router
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first styling
- **React Query**: Server state management

## Prerequisites

1. **Ollama** installed and running locally
   ```bash
   # Install Ollama (macOS)
   brew install ollama

   # Start Ollama
   ollama serve

   # Pull required models
   ollama pull llama3.2
   ollama pull nomic-embed-text
   ```

2. **Python 3.11+**

3. **Node.js 18+**

## Quick Start

### 1. Clone and Setup

```bash
cd Agentic_RAG

# Copy environment file
cp .env.example backend/.env
```

### 2. Install Backend

```bash
cd backend
pip install -e ".[dev]"
```

### 3. Install Frontend

```bash
cd frontend
npm install
```

### 4. Run the Application

**Terminal 1 - Backend:**
```bash
cd backend
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

### 5. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Project Structure

```
Agentic_RAG/
├── backend/                    # Python FastAPI Backend
│   ├── src/
│   │   ├── api/               # REST API routes
│   │   ├── agents/            # LangGraph agent
│   │   ├── application/       # Use cases & services
│   │   ├── domain/            # Entities & interfaces
│   │   ├── infrastructure/    # Adapters (QDrant, Ollama)
│   │   └── config/            # Settings
│   └── tests/
├── frontend/                   # Next.js Frontend
│   ├── src/
│   │   ├── app/               # App Router pages
│   │   ├── components/        # React components
│   │   ├── lib/               # API client & hooks
│   │   └── types/             # TypeScript types
└── README.md
```

## API Endpoints

### Documents
- `POST /api/v1/documents/upload` - Upload document
- `GET /api/v1/documents` - List documents
- `GET /api/v1/documents/{id}` - Get document
- `DELETE /api/v1/documents/{id}` - Delete document

### Chat
- `POST /api/v1/chat/query` - Submit question
- `POST /api/v1/chat/query/stream` - Stream response

### Health
- `GET /api/v1/health` - Health check
- `GET /api/v1/health/ready` - Readiness check

## LangGraph Agent Architecture

```
START → Query Analyzer → Retriever → Document Grader
                                           ↓
                            ┌──────────────┴──────────────┐
                            ↓                             ↓
                    [Docs Relevant]              [Need More Docs]
                            ↓                             ↓
                    Answer Generator            Query Rewriter
                            ↓                             ↓
                    Hallucination Checker       [Loop to Retriever]
                            ↓
                           END
```

## Configuration

Key environment variables (see `.env.example`):

```bash
# Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
OLLAMA_LLM_MODEL=llama3.2

# QDrant
QDRANT_MODE=memory
QDRANT_COLLECTION_NAME=documents

# Processing
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
```

## Development

```bash
# Run backend tests
cd backend && pytest -v

# Run linting
cd backend && ruff check src

# Run frontend linting
cd frontend && npm run lint
```

## Architecture Highlights

- **Clean Architecture**: Clear separation between domain, application, and infrastructure layers
- **Dependency Injection**: Container-based DI for testability
- **Interface Segregation**: Well-defined ports/adapters pattern
- **Error Handling**: Domain exceptions with global middleware
- **Modular Design**: Components are easy to extend and test

## License

MIT
