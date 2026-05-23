# RAGStack

A production-style Retrieval-Augmented Generation application with document ingestion, vector search, and conversational AI.

## Architecture

```
ragstack/
├── backend/               # FastAPI application
│   ├── app/
│   │   ├── api/           # Route handlers (auth, documents, chat, admin)
│   │   ├── core/          # Config, authentication
│   │   ├── models/        # Pydantic schemas
│   │   ├── services/      # Business logic (ingest, embeddings, chat, vectorstore)
│   │   └── integrations/  # External connectors (Google Drive, ServiceNow, Confluence)
│   └── requirements.txt
├── frontend/              # Next.js 14 application
│   └── src/
│       ├── app/           # Pages (chat, files, admin)
│       ├── components/    # Shared UI components
│       ├── lib/           # API client
│       └── types/         # TypeScript types
└── README.md
```

## Stack

| Layer       | Technology                        |
|-------------|-----------------------------------|
| Frontend    | Next.js 14, TypeScript, Tailwind  |
| Backend     | FastAPI, Python 3.11+             |
| Vector DB   | LanceDB                          |
| Embeddings  | sentence-transformers             |
| LLM         | OpenAI (configurable)             |
| Auth        | JWT (passlib + python-jose)       |

## Features

- **Document ingestion** — Upload PDF, DOCX, TXT, or Markdown files. Each file is chunked, embedded, and stored in LanceDB.
- **RAG chat** — Ask questions against your knowledge base. Answers include source citations with relevance scores.
- **File management** — View all ingested documents, check status, delete, or re-index from the dashboard.
- **Admin settings** — Configure LLM provider, API keys, embedding model, chunk size, retrieval parameters.
- **Integration connectors** — Pluggable architecture for Google Drive, ServiceNow, and Confluence (stubs included).

## Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- An OpenAI API key (for the LLM — embedding runs locally)

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`. Docs at `/docs`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The UI will be available at `http://localhost:3000`. API calls are proxied to the backend via Next.js rewrites.

## Usage

1. Open `http://localhost:3000` and sign in with `admin` / `admin`.
2. Go to **Admin** → set your OpenAI API key and preferred model.
3. Go to **Files** → upload documents (PDF, DOCX, TXT, MD).
4. Go to **Chat** → ask questions against your knowledge base.

## API Endpoints

| Method | Path                          | Description              | Auth     |
|--------|-------------------------------|--------------------------|----------|
| POST   | `/api/auth/login`             | Get JWT token            | Public   |
| GET    | `/api/documents/`             | List all documents       | User     |
| POST   | `/api/documents/upload`       | Upload & ingest a file   | User     |
| DELETE | `/api/documents/{id}`         | Delete a document        | User     |
| POST   | `/api/documents/{id}/reindex` | Re-index a document      | User     |
| POST   | `/api/chat/`                  | Send a chat query        | User     |
| GET    | `/api/admin/settings`         | Get runtime settings     | Admin    |
| PUT    | `/api/admin/settings`         | Update runtime settings  | Admin    |
| GET    | `/api/admin/integrations`     | List available connectors| Admin    |
| POST   | `/api/admin/integrations/sync`| Trigger connector sync   | Admin    |

## Integrations

Three connector stubs are included under `backend/app/integrations/`:

- **Google Drive** — Sync files from a Drive folder (requires service account credentials)
- **ServiceNow** — Pull knowledge-base articles via the Table API
- **Confluence** — Sync pages from a Confluence space

Each connector implements the `BaseConnector` interface. To add a new integration, create a new file in `integrations/`, implement `validate_config` and `fetch_documents`, and register it in `registry.py`.

## Configuration

Runtime settings are stored in `backend/data/settings.json` and can be changed through the Admin UI or the settings API. Available options:

| Setting          | Default           | Description                       |
|------------------|-------------------|-----------------------------------|
| `llm_provider`   | `openai`          | LLM provider                     |
| `api_key`        | —                 | Provider API key                  |
| `chat_model`     | `gpt-4o-mini`     | Chat completion model             |
| `embedding_model`| `all-MiniLM-L6-v2`| Sentence-transformer model       |
| `chunk_size`     | `512`             | Text chunk size (characters)      |
| `chunk_overlap`  | `50`              | Overlap between chunks            |
| `top_k`          | `5`               | Number of chunks to retrieve      |
| `temperature`    | `0.3`             | LLM temperature                   |

## License

MIT
