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
├── .env                        # Root environment variables
├── .gitignore
├── Makefile                    # Build & run commands
├── README.md
│
├── backend/                    # Python FastAPI Backend
│   ├── .env                    # Backend environment config
│   ├── pyproject.toml          # Python dependencies
│   ├── qdrant_data/            # Vector database storage
│   ├── src/
│   │   ├── main.py             # Application entry point
│   │   ├── config/
│   │   │   └── settings.py     # Configuration management
│   │   ├── agents/             # LangGraph Agent System
│   │   │   ├── graph.py        # Agent graph definition
│   │   │   ├── state.py        # Agent state management
│   │   │   ├── edges/
│   │   │   │   └── routing.py  # Conditional edge routing
│   │   │   └── nodes/
│   │   │       ├── answer_generator.py    # Generate final answers
│   │   │       ├── document_grader.py     # Grade document relevance
│   │   │       ├── hallucination_checker.py # Verify answer accuracy
│   │   │       ├── query_analyzer.py      # Analyze user queries
│   │   │       ├── query_rewriter.py      # Rewrite queries for better retrieval
│   │   │       └── retriever.py           # Retrieve relevant documents
│   │   ├── api/                # REST API Layer
│   │   │   ├── dependencies.py # Dependency injection
│   │   │   ├── middleware/
│   │   │   │   └── error_handler.py
│   │   │   ├── routes/
│   │   │   │   ├── chat.py     # Chat/query endpoints
│   │   │   │   ├── documents.py # Document management
│   │   │   │   └── health.py   # Health checks
│   │   │   └── schemas/        # Pydantic models
│   │   ├── application/        # Application Layer (Use Cases)
│   │   │   ├── dto/            # Data Transfer Objects
│   │   │   ├── services/
│   │   │   │   └── chunking_service.py
│   │   │   └── use_cases/
│   │   │       ├── delete_document.py
│   │   │       ├── ingest_document.py
│   │   │       ├── list_documents.py
│   │   │       └── query_documents.py
│   │   ├── domain/             # Domain Layer (Core Business Logic)
│   │   │   ├── entities/
│   │   │   │   ├── chunk.py    # Document chunk entity
│   │   │   │   └── document.py # Document entity
│   │   │   ├── exceptions/
│   │   │   │   └── domain_exceptions.py
│   │   │   └── interfaces/     # Port definitions
│   │   │       ├── document_parser.py
│   │   │       ├── document_repository.py
│   │   │       ├── embedding_service.py
│   │   │       ├── llm_service.py
│   │   │       └── vector_store.py
│   │   └── infrastructure/     # Infrastructure Layer (Adapters)
│   │       ├── container.py    # DI container setup
│   │       ├── document_processing/
│   │       │   ├── docx_parser.py
│   │       │   ├── parser_factory.py
│   │       │   ├── pdf_parser.py
│   │       │   └── txt_parser.py
│   │       ├── external_services/
│   │       │   ├── ollama_embedding_service.py
│   │       │   └── ollama_llm_service.py
│   │       └── persistence/
│   │           ├── in_memory_document_repo.py
│   │           └── qdrant_vector_store.py
│   └── tests/
│       └── conftest.py
│
└── frontend/                   # Next.js Frontend
    ├── .env                    # Frontend environment config
    ├── package.json
    ├── tailwind.config.ts
    ├── tsconfig.json
    └── src/
        ├── app/                # Next.js App Router
        │   ├── layout.tsx      # Root layout
        │   ├── page.tsx        # Home page
        │   ├── providers.tsx   # React Query provider
        │   ├── globals.css     # Global styles
        │   ├── chat/
        │   │   └── page.tsx    # Chat interface page
        │   └── documents/
        │       └── page.tsx    # Document management page
        ├── components/
        │   ├── chat/
        │   │   ├── ChatInterface.tsx
        │   │   ├── CitationCard.tsx
        │   │   └── MessageBubble.tsx
        │   ├── documents/
        │   │   ├── DocumentList.tsx
        │   │   └── DocumentUploader.tsx
        │   └── ui/             # Reusable UI components
        │       ├── Button.tsx
        │       ├── Card.tsx
        │       ├── Input.tsx
        │       └── LoadingSpinner.tsx
        ├── lib/
        │   ├── api/
        │   │   ├── chat.ts     # Chat API client
        │   │   ├── client.ts   # Base API client
        │   │   └── documents.ts # Documents API client
        │   └── hooks/
        │       ├── useChat.ts  # Chat state hook
        │       └── useDocuments.ts # Documents state hook
        └── types/
            └── index.ts        # TypeScript type definitions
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

## Roadmap

### High Priority

#### Persistence & Data Storage
- [ ] Persistent document repository (SQLite/PostgreSQL) for document metadata
- [ ] Conversation history storage for multi-turn conversations
- [ ] Query caching to reduce redundant Ollama embedding calls

#### Performance Optimization
- [ ] Batch embedding generation (currently sequential)
- [ ] Async embedding pipeline for parallel chunk processing
- [ ] Connection pooling for Qdrant and database connections

#### Reliability & Error Handling
- [ ] Circuit breaker pattern for Ollama service failures
- [ ] Fallback models when primary LLM fails
- [ ] Graceful degradation with cached/partial results
- [ ] Request retry queue for failed document processing

### Medium Priority

#### Enhanced Search & Retrieval
- [ ] Hybrid search (semantic + keyword/BM25)
- [ ] Multi-query expansion for better recall
- [ ] Metadata filtering (date, document type, tags)
- [ ] Cross-encoder reranking for improved precision

#### Document Management
- [ ] In-browser document preview (PDF/DOCX)
- [ ] Metadata editing (tags, categories, notes)
- [ ] Duplicate document detection
- [ ] Incremental updates without full re-processing
- [ ] Bulk operations (multi-select delete, tag, export)

#### Agent Enhancements
- [ ] Configurable retry limits via settings
- [ ] Execution tracing for debugging agent flows
- [ ] Model parameter control (temperature, top_k, top_p)
- [ ] Custom system prompts per query

#### Analytics & Monitoring
- [ ] Query analytics dashboard
- [ ] Document usage metrics
- [ ] Performance monitoring (latency, accuracy)
- [ ] Token counting and cost estimation

### Nice to Have

#### Advanced Document Processing
- [ ] OCR support for scanned PDFs
- [ ] Table extraction with structure preservation
- [ ] Image analysis (multimodal)
- [ ] Excel/CSV file support
- [ ] Web page ingestion (URL crawling)

#### User Experience
- [ ] Markdown rendering with code blocks
- [ ] Citation expansion (view full source context)
- [ ] Copy to clipboard for answers/citations
- [ ] Answer rating/feedback mechanism
- [ ] Export conversations as PDF/Markdown
- [ ] Dark mode theme

#### Multi-User & Security
- [ ] User authentication (OAuth2/JWT)
- [ ] Multi-tenancy with isolated document spaces
- [ ] Role-based access control (admin, editor, viewer)
- [ ] Document-level permissions
- [ ] Audit logging

#### Advanced RAG Features
- [ ] Knowledge graph integration
- [ ] Agentic web search fallback
- [ ] Multi-document synthesis and comparison
- [ ] Follow-up question suggestions
- [ ] Source confidence scoring

#### Deployment & Operations
- [ ] Docker Compose setup
- [ ] Kubernetes manifests
- [ ] Health dashboard UI
- [ ] Backup/restore functionality
- [ ] Model hot-swapping without restart

### Quick Wins

| Feature | Effort | Impact |
|---------|--------|--------|
| Copy answer to clipboard | Low | Medium |
| Markdown rendering | Low | High |
| Document count on home page | Low | Low |
| Loading skeleton states | Low | Medium |
| Query input history (arrow keys) | Low | Medium |
| Configurable chunk size via UI | Medium | Medium |

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT
