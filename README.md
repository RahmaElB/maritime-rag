# MaritimeRAG

A production-ready Retrieval-Augmented Generation (RAG) system for maritime operations intelligence, built on real-world experience with AIS data pipelines and vessel traffic management systems.

The system indexes domain knowledge — AIS operational guides, port regulations, incident logs, and environmental standards — and answers natural language queries with source attribution and relevance scores.

---

## Why This Project

During my research internship at Fintraffic, I worked extensively with AIS data streams and ship ETA prediction pipelines. I noticed that domain knowledge for maritime systems — port regulations, VTS procedures, ice class requirements, HELCOM environmental rules — is fragmented across dozens of documents and not easily queryable.

This project applies modern RAG architecture to solve that problem: making maritime operational knowledge instantly accessible through natural language, while citing the source for every claim.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                          FastAPI Service                         │
│                                                                  │
│  POST /api/v1/ingest          POST /api/v1/query                │
│        │                              │                          │
│        ▼                              ▼                          │
│  ┌──────────────┐           ┌─────────────────┐                 │
│  │ Doc Loader   │           │   RAG Engine    │                 │
│  │ + Chunker    │           │                 │                 │
│  └──────┬───────┘           │ 1. Embed query  │                 │
│         │                   │ 2. Vector search│                 │
│         ▼                   │ 3. Build prompt │                 │
│  ┌──────────────┐           │ 4. Call LLM     │                 │
│  │  ChromaDB    │◄──────────│ 5. Return +     │                 │
│  │ (persistent) │           │    sources      │                 │
│  └──────────────┘           └────────┬────────┘                 │
│                                      │                          │
│                                      ▼                          │
│                             ┌─────────────────┐                 │
│                             │  OpenAI API     │                 │
│                             │  gpt-4o-mini    │                 │
│                             │  text-embed-3   │                 │
│                             └─────────────────┘                 │
└─────────────────────────────────────────────────────────────────┘
```

**Tech stack:**
- **FastAPI** — async REST API with auto-generated OpenAPI docs
- **ChromaDB** — persistent vector store with cosine similarity (HNSW index)
- **OpenAI** — `text-embedding-3-small` for embeddings, `gpt-4o-mini` for generation
- **LangChain** — prompt management and chain abstractions
- **Docker** — multi-stage build, non-root user, health checks
- **Pydantic v2** — strict request/response validation
- **Tenacity** — retry logic with exponential backoff on LLM calls
- **Loguru** — structured logging with rotation

---

## Getting Started

### Prerequisites

- Docker and Docker Compose, **or** Python 3.11+
- An OpenAI API key ([get one here](https://platform.openai.com/api-keys))

### 1. Clone and configure

```bash
git clone https://github.com/RahmaElB/maritime-rag.git
cd maritime-rag

cp .env.example .env
# Edit .env and set your OPENAI_API_KEY
```

### 2a. Run with Docker (recommended)

```bash
docker compose up --build
```

The service starts at `http://localhost:8000`. On first run, the vector store is empty — proceed to step 3.

### 2b. Run locally (without Docker)

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

uvicorn app.main:app --reload
```

### 3. Ingest documents

```bash
# Via API
curl -X POST http://localhost:8000/api/v1/ingest \
  -H "Content-Type: application/json" \
  -d '{"source_dir": "./data/sample", "reset_collection": false}'

# Or via script (no server needed)
python scripts/ingest.py --source-dir ./data/sample
```

### 4. Query the knowledge base

```bash
# Via API
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What causes ETA delays at the Port of Helsinki in winter?"}'

# Interactive CLI
python scripts/query.py
```

### 5. Explore the API docs

Open `http://localhost:8000/docs` for the interactive Swagger UI.

---

## API Reference

### `POST /api/v1/ingest`

Load and index documents into the vector store.

```json
Request:
{
  "source_dir": "./data/sample",
  "reset_collection": false
}

Response (201):
{
  "status": "success",
  "documents_processed": 4,
  "chunks_stored": 187,
  "collection_name": "maritime_docs"
}
```

### `POST /api/v1/query`

Query the knowledge base with a natural language question.

```json
Request:
{
  "question": "What are the ice class requirements for vessels entering Finnish ports in winter?",
  "top_k": 5
}

Response (200):
{
  "question": "What are the ice class requirements...",
  "answer": "Finnish ports apply the Finnish-Swedish Ice Class system...",
  "sources": [
    {
      "content": "Finnish-Swedish Ice Class system applies to vessels...",
      "source": "data/sample/ais_operations_guide.md",
      "page": 3,
      "relevance_score": 0.921
    }
  ],
  "model_used": "gpt-4o-mini",
  "total_tokens": 482
}
```

### `GET /api/v1/health`

```json
{
  "status": "ok",
  "version": "1.0.0",
  "vector_store_ready": true,
  "documents_indexed": 187,
  "llm_model": "gpt-4o-mini",
  "embedding_model": "text-embedding-3-small"
}
```

---

## Configuration

All settings are driven by environment variables (see `.env.example`):

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | required | OpenAI API key |
| `LLM_MODEL` | `gpt-4o-mini` | Chat completion model |
| `EMBEDDING_MODEL` | `text-embedding-3-small` | Embedding model |
| `TOP_K_RESULTS` | `5` | Context chunks retrieved per query |
| `CHUNK_SIZE` | `512` | Characters per chunk |
| `CHUNK_OVERLAP` | `64` | Overlap between adjacent chunks |
| `CHROMA_PERSIST_DIR` | `./chroma_db` | Vector store persistence path |
| `TEMPERATURE` | `0.2` | LLM temperature (low = more factual) |

To swap from OpenAI to Azure OpenAI, update `OPENAI_API_KEY` and add `AZURE_OPENAI_ENDPOINT` — the rest of the stack is model-agnostic.

---

## Adding Your Own Documents

Place `.md`, `.txt`, or `.csv` files in any directory and ingest them:

```bash
python scripts/ingest.py --source-dir /path/to/your/docs --reset
```

The loader handles:
- **Markdown (`.md`)** — full document loaded as one unit, then chunked
- **Plain text (`.txt`)** — same as markdown
- **CSV (`.csv`)** — each row converted to human-readable key-value text, suitable for AIS event logs or port call records

---

## Running Tests

```bash
pip install -r requirements.txt
pytest tests/ -v
```

Tests cover the chunking logic, document loader, and API validation layer. The RAG engine and vector store are mocked to avoid requiring API keys in CI.

---

## Project Structure

```
maritime-rag/
├── app/
│   ├── api/
│   │   └── routes.py          # FastAPI endpoint definitions
│   ├── core/
│   │   ├── config.py          # Settings via pydantic-settings
│   │   ├── logging.py         # Loguru configuration
│   │   ├── rag_engine.py      # Retrieval + generation pipeline
│   │   └── vector_store.py    # ChromaDB abstraction
│   ├── ingestion/
│   │   ├── chunker.py         # Text splitting with overlap
│   │   └── loader.py          # Multi-format document loader
│   ├── models/
│   │   └── schemas.py         # Pydantic request/response models
│   └── main.py                # FastAPI app + lifespan
├── data/
│   └── sample/                # Maritime domain knowledge base
│       ├── ais_operations_guide.md
│       ├── port_regulations.md
│       ├── vessel_incidents_2024.md
│       └── helcom_environmental.md
├── scripts/
│   ├── ingest.py              # Standalone ingestion CLI
│   └── query.py               # Interactive query CLI
├── tests/
│   ├── test_api.py
│   ├── test_chunker.py
│   └── test_loader.py
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

---

## Design Decisions

**Why ChromaDB over Pinecone?** ChromaDB runs locally with zero infrastructure cost and persists to disk via Docker volumes. It's production-appropriate for document collections under ~1M chunks, and the switch to Pinecone is a one-class change if scale requires it.

**Why `gpt-4o-mini`?** Best cost-to-performance ratio for factual Q&A over structured domain documents. For more complex multi-hop reasoning, the `LLM_MODEL` env var can be changed to `gpt-4o` without touching the codebase.

**Why `text-embedding-3-small`?** 1536-dimension embeddings at ~6x lower cost than `text-embedding-ada-002`, with better retrieval performance on technical domain text (OpenAI internal evals, 2024).

**Why low temperature (0.2)?** Maritime operations queries need factual accuracy over creativity. The system prompt also instructs the model to refuse to answer if the context is insufficient, rather than hallucinating.

---

## Related Work

This project builds on my research experience at Fintraffic (2024–2025), where I developed the core AIS data pipeline components described in this knowledge base — voyage segmentation, port detection, and route smoothing. The domain documents included here represent real operational knowledge I worked with during that internship.

---

## License

MIT License — see `LICENSE` for details.
