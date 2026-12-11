# SQL-Driven Document Intelligence System

A SQL-driven document intelligence system that investigates PostgreSQL-based structured pre-filtering as an active retrieval stage in a hybrid RAG pipeline.

> **Academic Prototype Notice**: This is a simulated access-control mechanism for an academic prototype and is not intended to provide production-grade authentication or authorization.

---

## Table of Contents

1. [Project Motivation](#1-project-motivation)
2. [Problem Statement](#2-problem-statement)
3. [Objectives](#3-objectives)
4. [Research Question](#4-research-question)
5. [Architecture](#5-architecture)
6. [PostgreSQL Schema](#6-postgresql-schema)
7. [Role of Advanced SQL](#7-role-of-advanced-sql)
8. [BM25 Lexical Retrieval](#8-bm25-lexical-retrieval)
9. [FAISS Semantic Retrieval](#9-faiss-semantic-retrieval)
10. [Reciprocal Rank Fusion](#10-reciprocal-rank-fusion)
11. [Retrieval-Augmented Generation](#11-retrieval-augmented-generation)
12. [Evidence Grounding](#12-evidence-grounding)
13. [Citation Mechanism](#13-citation-mechanism)
14. [Evaluation Methodology](#14-evaluation-methodology)
15. [Installation](#15-installation)
16. [Configuration](#16-configuration)
17. [Running the Project](#17-running-the-project)
18. [Example Queries](#18-example-queries)
19. [Research Experiments](#19-research-experiments)
20. [Limitations](#20-limitations)
21. [Future Work](#21-future-work)

---

## 1. Project Motivation

Modern organizations produce vast quantities of documents — policies, guidelines, procedures, and standards — that require efficient retrieval and comprehension. Traditional full-text search returns documents but does not answer questions. Conversely, LLM-based chatbots can hallucinate answers without grounding them in actual evidence.

This project addresses the gap by combining **structured database filtering** with **hybrid information retrieval** and **LLM-based generation**, creating a system that is both precise in retrieval and grounded in evidence.

The key innovation is the use of **PostgreSQL as an active retrieval stage** — not merely a storage layer — that reduces the candidate set before hybrid search, hypothesized to improve both retrieval quality and efficiency.

---

## 2. Problem Statement

Given a heterogeneous document collection with structured metadata (departments, types, dates, access levels) and unstructured content:

- How can a system combine structured SQL filtering with lexical and semantic retrieval to improve document question-answering?
- Does PostgreSQL-based pre-filtering measurably improve retrieval quality and/or efficiency compared to hybrid retrieval alone?

---

## 3. Objectives

1. **Design** a multi-stage retrieval pipeline integrating PostgreSQL, BM25, FAISS, and RRF
2. **Implement** structured constraint extraction from natural language queries
3. **Demonstrate** meaningful use of advanced SQL features in the retrieval process
4. **Build** a complete RAG system with evidence grounding and citation generation
5. **Evaluate** the system against baselines using standard IR metrics
6. **Measure** retrieval latency and efficiency across configurations

---

## 4. Research Question

> *"Does PostgreSQL-based structured pre-filtering improve the efficiency and/or retrieval quality of a hybrid RAG system?"*

This question is investigated through controlled experiments comparing four retrieval configurations against a labeled evaluation dataset.

---

## 5. Architecture

```mermaid
graph TD
    A["User Query"] --> B["Query Understanding<br/>(LLM-based Constraint Extraction)"]
    B --> C["Structured Constraints<br/>(department, type, date, etc.)"]
    C --> D["PostgreSQL Advanced SQL Filtering<br/>(Active Retrieval Stage)"]
    D --> E["Eligible Candidate Documents"]

    E --> F["BM25 Lexical Search<br/>(rank_bm25)"]
    E --> G["FAISS Semantic Search<br/>(sentence-transformers)"]

    F --> H["Reciprocal Rank Fusion<br/>(RRF k=60)"]
    G --> H

    H --> I["Top-K Evidence Selection"]
    I --> J["Context Construction"]
    J --> K["LLM Grounded Generation<br/>(OpenAI-compatible API)"]
    K --> L["Grounded Answer + Citations"]
    L --> M["Retrieval Logging<br/>(PostgreSQL)"]

    style D fill:#4CAF50,color:#fff,stroke:#388E3C
    style H fill:#FF9800,color:#fff,stroke:#F57C00
    style K fill:#2196F3,color:#fff,stroke:#1976D2

    subgraph "PostgreSQL"
        D
        M
    end

    subgraph "Hybrid Retrieval"
        F
        G
        H
    end
```

### Pipeline Steps

| Step | Component | Description |
|------|-----------|-------------|
| 1 | Query Understanding | LLM extracts structured constraints from natural language |
| 2 | SQL Filtering | PostgreSQL filters documents by metadata, date, type, access level |
| 3 | BM25 Search | Lexical retrieval on eligible document chunks |
| 4 | FAISS Search | Semantic retrieval with expanded candidate pool |
| 5 | RRF Fusion | Reciprocal Rank Fusion combines BM25 and FAISS rankings |
| 6 | Evidence Selection | Top-K evidence chunks selected |
| 7 | LLM Generation | Grounded answer generated with citations |
| 8 | Logging | Timing, candidates, and metrics recorded |

---

## 6. PostgreSQL Schema

### Entity-Relationship Diagram

```mermaid
erDiagram
    documents ||--o{ document_chunks : "has"
    documents ||--o{ document_tags : "tagged with"
    metadata_tags ||--o{ document_tags : "applied to"
    queries ||--o{ retrieval_logs : "produces"
    queries ||--o{ feedback : "receives"

    documents {
        UUID document_id PK
        VARCHAR title
        VARCHAR document_type
        VARCHAR department
        VARCHAR author
        DATE publication_date
        VARCHAR access_level
        VARCHAR version
        TEXT file_path
        TIMESTAMP created_at
    }

    document_chunks {
        UUID chunk_id PK
        UUID document_id FK
        INT chunk_index
        TEXT content
        INT page_number
        VARCHAR section
        TIMESTAMP created_at
    }

    metadata_tags {
        SERIAL tag_id PK
        VARCHAR tag_name UK
    }

    document_tags {
        UUID document_id PK_FK
        INT tag_id PK_FK
    }

    queries {
        UUID query_id PK
        TEXT query_text
        TIMESTAMP created_at
    }

    retrieval_logs {
        UUID log_id PK
        UUID query_id FK
        FLOAT sql_filter_time
        FLOAT bm25_time
        FLOAT faiss_time
        FLOAT rrf_time
        FLOAT llm_time
        FLOAT total_latency
        INT number_of_candidates
        INT top_k
        TIMESTAMP created_at
    }

    feedback {
        UUID feedback_id PK
        UUID query_id FK
        INT rating
        TEXT comment
        TIMESTAMP created_at
    }
```

### Access Control Hierarchy

| User Access Level | Can Access Documents With |
|-------------------|--------------------------|
| `public` | `public` |
| `internal` | `public`, `internal` |
| `confidential` | `public`, `internal`, `confidential` |
| `restricted` | `public`, `internal`, `confidential`, `restricted` |

---

## 7. Role of Advanced SQL

PostgreSQL is **not merely a storage layer** in this system. It serves as an **active retrieval stage** that:

1. **Filters candidates** before hybrid retrieval using structured metadata
2. **Enforces access control** through SQL WHERE clauses
3. **Provides analytics** via advanced queries

### Advanced SQL Features Demonstrated

| Feature | Usage |
|---------|-------|
| `JOIN` / `INNER JOIN` / `LEFT JOIN` | Linking documents to chunks, tags, and retrieval logs |
| `GROUP BY` + `HAVING` | Document counts by department with minimum thresholds |
| `CASE` | Access level classification and conditional aggregation |
| `CTEs` (WITH) | Complex multi-step analytics queries |
| `Subqueries` | Nested filtering and candidate selection |
| `Aggregate Functions` | COUNT, AVG, SUM for statistics |
| `Window Functions` | ROW_NUMBER, RANK for document ranking |
| `Date Functions` | Date range filtering for temporal queries |
| Composite Indexes | Multi-column indexes for query performance |
| Parameterized Queries | SQL injection prevention |

### Example SQL Filter

For a query like *"Find recent cybersecurity policy documents from the Security department"*:

```sql
SELECT d.document_id, d.title, d.department, d.document_type,
       d.publication_date, d.author
FROM documents d
WHERE d.department = :department
  AND d.document_type = :document_type
  AND d.publication_date >= :start_date
  AND d.access_level = ANY(:allowed_levels)
ORDER BY d.publication_date DESC;
```

All SQL queries use **parameterized binding** — user input is never concatenated into SQL strings.

---

## 8. BM25 Lexical Retrieval

- **Library**: `rank_bm25` (BM25Okapi)
- **Index**: In-memory, rebuilt on startup and after ingestion
- **Tokenization**: Lowercase + whitespace splitting
- **Scope**: Searches only chunks belonging to PostgreSQL-approved documents (when SQL filtering is active)

**Prototype Limitation**: BM25 index is stored in memory and rebuilt entirely when the corpus changes. This is acceptable for the academic prototype scale but would require distributed indexing (e.g., Elasticsearch) for production.

---

## 9. FAISS Semantic Retrieval

- **Embedding Model**: `all-MiniLM-L6-v2` (384-dimensional, runs locally)
- **Index Type**: `IndexFlatIP` (exact inner product search on L2-normalized vectors ≈ cosine similarity)
- **Candidate Pool**: Configurable (default: 50 candidates retrieved, then filtered)

### FAISS + SQL Reconciliation

FAISS retrieves an **expanded candidate pool** (e.g., 50) and then restricts to PostgreSQL-approved document IDs. This avoids the problem where filtering only the final top-K could eliminate relevant candidates.

```
FAISS retrieves top 50 → Filter to SQL-approved doc IDs → Take top K
```

The candidate pool size (`FAISS_CANDIDATE_POOL`) is configurable to balance recall and performance.

---

## 10. Reciprocal Rank Fusion

**Formula:**

```
RRF(d) = Σ 1 / (k + rank_i(d))
```

- **Default k**: 60
- **Input**: BM25 rankings + FAISS rankings
- **Output**: Unified ranking combining lexical and semantic signals

### Edge Case Handling

A chunk appearing in only one retrieval list is scored using **only that list's rank**. The system does **not** discard chunks, assign fake ranks, or throw errors for single-list appearances.

---

## 11. Retrieval-Augmented Generation

The system uses an OpenAI-compatible API for generation. The LLM receives:

1. The original user query
2. Formatted evidence from the top-K retrieved chunks
3. A system prompt enforcing evidence-only answers

---

## 12. Evidence Grounding

The LLM is instructed to:

- Answer **only** using the supplied evidence
- Never invent information
- State when the evidence is insufficient
- Associate every factual claim with a source citation

System prompt excerpt:
> *"You are a document question-answering assistant. Answer the user's question using ONLY the supplied evidence. Do not invent information. If the evidence does not contain enough information, say that the answer cannot be determined from the available documents."*

---

## 13. Citation Mechanism

Evidence is formatted as numbered sources:

```
[Source 1]
Document: Database_Security_Policy.txt
Page: 4
Section: Authentication Requirements
Content: "All database accounts must use multi-factor authentication..."
```

The LLM generates citations in the format `[Source: Document_Name, Page X]` that correspond to actual retrieved evidence. Citations are **never fabricated**.

---

## 14. Evaluation Methodology

### Configurations Compared

| Config | SQL Filter | BM25 | FAISS | RRF | Description |
|--------|-----------|------|-------|-----|-------------|
| A | ✗ | ✓ | ✗ | ✗ | BM25 only |
| B | ✗ | ✗ | ✓ | ✗ | FAISS only |
| C | ✗ | ✓ | ✓ | ✓ | Hybrid (no SQL) |
| D | ✓ | ✓ | ✓ | ✓ | Full system (proposed) |

### Retrieval Metrics

- **Precision@K**: Proportion of top-K results that are relevant
- **Recall@K**: Proportion of relevant documents found in top-K
- **MRR**: Mean Reciprocal Rank — position of first relevant result
- **NDCG@K**: Normalized Discounted Cumulative Gain

Evaluated at K = 3, 5, 10.

### System Metrics

- SQL filtering latency (ms)
- BM25 retrieval latency (ms)
- FAISS retrieval latency (ms)
- RRF fusion latency (ms)
- LLM generation latency (ms)
- End-to-end latency (ms)
- Number of SQL candidates
- Number of retrieved candidates

### Evaluation Dataset

- **40 manually-labeled queries** across 6 query types:
  - Metadata filtering, keyword, semantic, date-based, comparison, summarization
- Each query has ground-truth `relevant_chunk_ids`
- Metrics are computed from **actual retrieval results** against ground truth

> **Note**: Evaluation results are **never fabricated**. If evaluation has not been run, the dashboard displays "Not evaluated yet."

---

## 15. Installation

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- An OpenAI API key (or compatible provider)

### Step 1: Clone and Setup

```bash
cd "d:\ASQL Project"
cd sql-document-intelligence
```

### Step 2: Start PostgreSQL

```bash
docker compose up -d
```

Verify PostgreSQL is running:

```bash
docker compose ps
```

### Step 3: Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Copy environment config
copy .env.example .env
# Edit .env with your API key
```

### Step 4: Frontend Setup

```bash
cd frontend
npm install
```

---

## 16. Configuration

Edit `backend/.env`:

```env
# Database
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/document_intelligence
SYNC_DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/document_intelligence

# LLM
OPENAI_API_KEY=your-key-here
OPENAI_MODEL=gpt-4o-mini
OPENAI_BASE_URL=https://api.openai.com/v1

# Retrieval Configuration
CHUNK_SIZE=500
CHUNK_OVERLAP=100
BM25_TOP_K=20
FAISS_TOP_K=5
FAISS_CANDIDATE_POOL=50
FINAL_TOP_K=5
RRF_K=60

# Embedding
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Storage
UPLOAD_DIR=data/documents
INDEX_DIR=data/indexes
MAX_FILE_SIZE_MB=50
```

---

## 17. Running the Project

### Seed Demo Data

```bash
cd backend
python -m scripts.seed_database
```

### Start Backend

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API documentation: http://localhost:8000/docs

### Start Frontend

```bash
cd frontend
npm run dev
```

Application: http://localhost:5173

---

## 18. Example Queries

| Query | Expected Behavior |
|-------|-------------------|
| "Which documents discuss database security?" | Retrieves DB security policy chunks, generates grounded answer |
| "What policies were published after 2025?" | SQL date filter + hybrid retrieval |
| "Which department has the most documents?" | SQL analytics + LLM summarization |
| "Summarize the authentication requirements in the security policy" | Targeted document retrieval + summarization |
| "Compare the access control recommendations across documents" | Multi-document comparison with citations |

---

## 19. Research Experiments

### Running the Evaluation

1. Navigate to the **Analytics** page in the frontend
2. Click the **Evaluation** tab
3. Click **Run Evaluation**

Or via API:

```bash
curl http://localhost:8000/evaluation
```

### Interpreting Results

The evaluation compares Configuration D (full system with SQL filtering) against three baselines:
- **A** (BM25 only): Tests lexical retrieval alone
- **B** (FAISS only): Tests semantic retrieval alone
- **C** (Hybrid without SQL): Tests if SQL pre-filtering adds value beyond hybrid retrieval

> **Important**: Results reflect **actual system performance**. The proposed system (D) is **not assumed** to outperform baselines. Results are reported as measured.

---

## 20. Limitations

1. **BM25 Scale**: In-memory BM25 index is suitable for thousands of chunks, not millions
2. **FAISS Index**: `IndexFlatIP` performs exact search — approximate methods (IVF, HNSW) would be needed at scale
3. **Access Control**: Simulated via query parameter, not production authentication
4. **Single Machine**: All components run on a single machine
5. **Evaluation Dataset**: 40 queries with manually-labeled relevance judgments — larger datasets would improve statistical significance
6. **LLM Dependency**: Answer quality depends on the chosen LLM model and API availability
7. **Token Counting**: Chunking uses tiktoken which is OpenAI-specific; other models may tokenize differently
8. **Index Rebuild**: BM25 and FAISS indexes are rebuilt entirely on ingestion, not incrementally updated

---

## 21. Future Work

1. **Scalable Retrieval**: Replace in-memory BM25 with Elasticsearch; use FAISS IVF for approximate nearest neighbor search
2. **Production Access Control**: Implement JWT-based authentication with role-based access
3. **Incremental Indexing**: Update BM25 and FAISS indexes incrementally on document ingestion
4. **Query Caching**: Cache frequent queries and their results
5. **Multi-Model Evaluation**: Compare performance across different embedding models and LLMs
6. **User Studies**: Conduct human evaluation of answer quality alongside automated metrics
7. **Larger Evaluation Dataset**: Expand to 200+ queries with inter-annotator agreement
8. **pgvector Integration**: Use PostgreSQL's pgvector extension for in-database vector search
9. **Chunk Quality**: Implement smarter chunking strategies (semantic chunking, topic-based splitting)
10. **Streaming**: Implement streaming LLM responses for better user experience

---

## Technology Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python 3.11+, FastAPI |
| Database | PostgreSQL 16 |
| ORM | SQLAlchemy 2.0 (async) |
| Lexical Search | rank_bm25 |
| Semantic Search | FAISS, sentence-transformers |
| LLM | OpenAI-compatible API |
| Frontend | React 18, Vite, Tailwind CSS 3 |
| Containerization | Docker, Docker Compose |

---

## License

This project is developed for academic purposes.

---

## Project Structure

```
sql-document-intelligence/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration (Pydantic Settings)
│   │   ├── database/            # Models, connection, queries
│   │   ├── ingestion/           # Document parsing, chunking
│   │   ├── retrieval/           # SQL filter, BM25, FAISS, RRF
│   │   ├── llm/                 # Prompts, LLM generation
│   │   ├── evaluation/          # Metrics, experiment runner
│   │   └── api/                 # FastAPI route handlers
│   ├── requirements.txt
│   └── .env.example
├── frontend/                    # React + Vite + Tailwind
├── data/
│   ├── documents/               # Document storage
│   └── indexes/                 # FAISS/BM25 indexes
├── sql/                         # DDL, indexes, analytics queries
├── evaluation/                  # Evaluation dataset
├── scripts/                     # Demo data generation, seeding
├── docker-compose.yml
└── README.md
```
