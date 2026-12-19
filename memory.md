# Pengunie Health — Project Memory

## Working agreement

- **Stack:** Python, Flask (API), Pydantic (schemas and validation)
- **Frontend:** React (Vite + TypeScript), Tailwind CSS, shadcn/ui, in `frontend/` at the repo root
- **How we work:** Claude gives the code structure and ticket-style tasks ("Implement X", "Add Y"). It does not write the code. I write the code myself.
- **Pace:** one step at a time. Finish and verify each ticket before starting the next.
- **Topic docs:** when a topic or ticket is finished, Claude writes `docs/<TICKET-ID>-<slug>.md` (why we use it, alternatives, commands, interview questions with answers) and adds a link to the "Learning notes" table in `README.md`. Only after that does Claude say the topic is done and give the commit commands.

---

## 1. Product overview

**Product name:** Pengunie Health

**Vision:** One trusted place for individuals to organize, understand and manage their personal health information.

### Problem statement

Medical information is scattered across PDFs, hospitals, laboratories, prescriptions and personal records. Users often struggle to:

- Find previous medical reports.
- Understand medical terminology.
- Compare results across different dates.
- Track their health history.
- Prepare relevant questions for doctors.

### Proposed solution

A secure personal health record platform with structured health data, historical tracking, report explanations and an AI-powered assistant. Users upload their own reports.

---

## 2. AI engineering: key concepts to observe

### 2.1 Document processing and chunking (current focus)

| Strategy | How it works | When useful |
|---|---|---|
| Fixed-size | Split after a fixed number of characters/tokens | Simple documents |
| Overlapping | Adjacent chunks share some content | Preserve context |
| Recursive character | Split by paragraphs, then sentences, then characters | General-purpose RAG |
| Sentence-based | Split at sentence boundaries | Preserve complete thoughts |
| Semantic | Split when meaning or topic changes | Topic-oriented documents |
| Structure-aware | Split using headings, sections, tables | PDFs, reports, manuals |
| Parent-child | Retrieve small chunks, provide larger parent context | Detailed answers |
| Agentic chunking | Use an LLM to decide meaningful boundaries | Complex documents; higher cost |

**For Pengunie, compare fixed-size, recursive and structure-aware chunking first.**

Questions:
- [ ] Why do we need chunking?
- [ ] What happens if chunks are too small?
- [ ] What happens if chunks are too large?
- [ ] How do chunk size and overlap affect retrieval?
- [ ] Should we split tables differently from paragraphs?
- [ ] How do we preserve page numbers and source references?
- [ ] How do we avoid splitting a lab result from its reference range?
- [ ] When should we use parent-child chunking instead of fixed-size chunking?

### 2.2 Embeddings and vector databases

Concepts:
- What embeddings are and how text becomes a numerical vector
- Dense vs sparse embeddings
- Embedding dimensions and model selection
- Cosine similarity, dot product and Euclidean distance
- Similarity vs distance
- Vector indexing: HNSW and IVFFlat
- Metadata filtering
- Embedding model versioning
- Re-embedding when models change

Questions:
- [ ] Why use a vector database instead of PostgreSQL text search?
- [ ] When should we use full-text search instead of vector search?
- [ ] What happens when the embedding model changes?
- [ ] How do we retrieve only documents belonging to a particular user?
- [ ] How do we combine semantic similarity and metadata filters?

### 2.3 RAG architecture

Concepts:
- Basic RAG pipeline
- Query transformation
- Query expansion
- Hybrid search
- Metadata filtering
- Reranking
- Context compression
- Multi-query retrieval
- Parent-document retrieval
- Citation and source attribution
- Context window management

Questions:
- [ ] Why does RAG sometimes retrieve the wrong chunk?
- [ ] What is the difference between retrieval accuracy and answer accuracy?
- [ ] Why might top-5 retrieval be worse than top-3?
- [ ] What is reranking, and why is it needed?
- [ ] How do we handle questions requiring multiple documents?
- [ ] How do we prevent the model from answering beyond the retrieved context?

### 2.4 Data modelling for AI applications

Concepts:
- Relational data modelling
- Document-oriented data modelling
- Vector data modelling
- Knowledge graphs
- Conversation history
- Agent state
- Feature stores and labelled datasets
- Metadata and provenance
- Temporal data modelling
- Data versioning

Questions:
- [ ] What should be stored in PostgreSQL columns vs JSONB?
- [ ] Should embeddings and original text live in the same table?
- [ ] How do we represent one health test observed on multiple dates?
- [ ] How do we distinguish historical data from the latest value?
- [ ] How do we trace an AI-generated answer to its source?
- [ ] How do we handle corrections and duplicate uploads?

### 2.5 LangChain and LangGraph

LangChain concepts:
- Model integrations
- Prompt templates
- Structured outputs
- Retrievers
- Vector stores
- Document loaders
- Chains and runnable pipelines
- Tool calling

LangGraph concepts:
- Nodes and edges
- Graph state
- Conditional routing
- Agent loops
- Checkpointing
- Short-term and long-term memory
- Human-in-the-loop
- Multi-agent orchestration

Questions:
- [ ] Why use LangChain instead of direct API calls?
- [ ] When is a simple chain sufficient?
- [ ] When do we need LangGraph?
- [ ] How does state move between nodes?
- [ ] How do we prevent an infinite agent loop?
- [ ] How do we resume a failed workflow?

### 2.6 AI agents and tool calling

Concepts:
- Function calling
- Tool schemas
- Tool selection
- Agent loop
- Planning and execution
- Tool-result validation
- Retry and timeout
- Human approval
- Idempotency
- Permissions and access control

Questions:
- [ ] Who decides which tool to execute?
- [ ] Can an LLM directly execute a database query?
- [ ] How do we validate tool arguments?
- [ ] What happens when a tool fails?
- [ ] How do we limit the number of tool calls?
- [ ] How do we prevent unauthorized data access?
- [ ] When should an agent ask a human instead of continuing?

### 2.7 MCP (Model Context Protocol)

Concepts:
- MCP client and server
- Tools, resources and prompts
- Tool discovery
- Transport mechanisms
- Authentication and authorization
- MCP vs function calling
- MCP vs REST APIs

Questions:
- [ ] Why do we need MCP if function calling already exists?
- [ ] How does an MCP client discover tools?
- [ ] Can one MCP server serve multiple AI clients?
- [ ] How do we control which tools an agent can access?

### 2.8 ML and deep learning foundations

Concepts:
- Linear algebra and vectors
- Probability and statistics
- Calculus and gradients
- Loss functions
- Gradient descent
- Backpropagation
- Neural networks
- Activation functions
- Softmax
- Attention mechanism
- Transformers
- Tokenization
- Fine-tuning
- Classification and regression
- Clustering
- Model evaluation

Questions:
- [ ] What does a neural network actually learn?
- [ ] Why do we need activation functions?
- [ ] What is the difference between softmax and sigmoid?
- [ ] How does backpropagation work?
- [ ] Why does attention help transformers?
- [ ] What is the difference between training and inference?
- [ ] When should we fine-tune instead of using RAG?

### 2.9 AI evaluation and observability

Concepts:
- Retrieval Recall@K
- Mean Reciprocal Rank (MRR)
- Precision@K
- Answer correctness
- Faithfulness / groundedness
- Citation accuracy
- Context relevance
- Latency and token consumption
- Cost per request
- Tracing
- Regression testing
- Human evaluation

Questions:
- [ ] How do we know if a RAG system is improving?
- [ ] How do we identify whether a failure comes from retrieval or generation?
- [ ] How do we test an LLM when output is nondeterministic?
- [ ] How do we evaluate an agent that uses multiple tools?
- [ ] How do we trace a request across multiple steps?

### 2.10 Security and reliability

Concepts:
- Prompt injection
- Data leakage
- PII protection
- Tenant isolation
- Output validation
- Hallucination mitigation
- Rate limiting
- Retries and exponential backoff
- Timeouts
- Circuit breakers
- Fallback models
- Audit trails
- Human approval

Questions:
- [ ] Can a document contain malicious instructions?
- [ ] Can retrieved content override system instructions?
- [ ] How do we prevent one user's data from appearing in another user's answer?
- [ ] What happens if the LLM provider is unavailable?
- [ ] How do we prevent repeated execution of the same tool action?

### 2.11 Health AI safety (additional study)

- Hallucination detection and mitigation
- Structured output validation
- Grounded generation
- Source attribution and provenance
- Confidence calibration and uncertainty
- Human review workflows
- Prompt injection and untrusted documents
- Fail-safe design
- Clinical safety boundaries
- Auditability and reproducibility

---

## 3. ML, NLP and DL track

The product work above is mostly AI engineering (using pre-trained models). This track adds tickets where I build, train and evaluate models myself.

### 3.1 Features that use ML, NLP and DL

| Feature | Area | What to build |
|---|---|---|
| Document type classifier (lab report / prescription / discharge summary / imaging) | ML → DL → LLM | Same task three ways: TF-IDF + logistic regression, fine-tuned small transformer, zero-shot LLM. Compare accuracy, cost, latency. |
| Lab value extraction (test, value, unit, reference range) | NLP | Regex rules → spaCy NER → fine-tuned token classification |
| Test name normalisation ("Hb", "Haemoglobin", "HGB") | NLP + embeddings | String similarity vs embedding similarity; clustering name variants |
| Abnormal-value flagging | Classic ML | Rules vs trained classifier; precision/recall when false negatives are costly |
| Trends over time | Stats / regression | Linear regression, rate of change, confidence intervals |
| Embeddings and retrieval | DL (applied) | Cosine similarity by hand, PCA/UMAP visualisation, later fine-tune an embedding model |
| Reranker | DL | Cross-encoder vs bi-encoder |
| Foundations (backprop, softmax, attention) | DL theory | From scratch in NumPy, then PyTorch, on project data |

### 3.2 Structure additions

```
src/health_ai/ml/      # product ML: features/, training/, inference/, registry.py
labs/                  # learning exercises (from-scratch), not product code
artifacts/             # trained model files (gitignored)
data/labelled/         # training/test sets with labels
```

Rules:
- Training is separate from inference. Training saves to `artifacts/`; the Flask app only loads and predicts.
- `labs/` is separate from `src/`. From-scratch code is for understanding; the product uses scikit-learn / PyTorch / Hugging Face.

### 3.3 Data

- No real patient data. Use synthetic reports (fake values) for extraction and classification.
- Public medical text datasets (e.g. MTSamples) for classification. Skip credentialed clinical datasets (MIMIC) for now.

### 3.4 Combined roadmap

| # | Ticket | Area |
|---|---|---|
| BE-01 | App factory, config, health endpoint | Backend |
| INFRA-01 | docker compose: Postgres (`pgvector/pgvector:pg17`) with volume, healthcheck, `.env` | Infra |
| BE-02 | PostgreSQL + SQLAlchemy + Alembic, User and Document models | Backend |
| BE-03 | PDF upload endpoint with Pydantic validation | Backend |
| BE-04 | PDF text extraction with page numbers | Backend |
| ML-01 | Document classifier: TF-IDF + logistic regression | Classic ML |
| BE-05 | Chunking comparison: fixed vs recursive vs structure-aware | NLP |
| ML-02 | Lab value extraction: rules → spaCy NER | NLP |
| BE-06 | Embeddings + pgvector | DL (applied) |
| BE-06b | Experiment: pgvector vs Qdrant on the same chunks | AI engineering |
| LAB-01 | Neural net from scratch on the classifier data | DL theory |
| ML-03 | Fine-tune a small transformer classifier | DL |
| BE-07 | RAG answer with citations | AI engineering |
| later | Reranker, trends, agents, evals, safety | |
| FE-01 | Scaffold frontend (deferred) | Frontend |

#### BE-06b: pgvector vs Qdrant experiment (after BE-06)

**Goal:** Answer, from your own measurements, "Why use a vector database instead of PostgreSQL?" (section 2.2). Experiment code only. The product stays on pgvector unless the results say otherwise.

**Files:** `src/notebooks/` or `src/scripts/` for the experiment, `docker-compose.yml` (add a `qdrant` service; `qdrant/qdrant` image, pinned tag, named volume), `src/evals/results/` for the write-up.

**Tasks**
1. Add Qdrant to compose. Leave pgvector untouched.
2. Load the **same** chunks and embeddings from BE-06 into a Qdrant collection, with `user_id` and `document_id` as payload.
3. Run the same query set against both, always filtered to one user. Use the BE-06 HNSW index on the pgvector side.
4. Measure query latency (p50/p95), top-k overlap between the two, and recall against an exact (no index) search.
5. Compare the code: how much extra work does keeping Qdrant in sync with Postgres take when a document is deleted?

**Done when**
- [ ] Both stores return results for the same 20+ queries
- [ ] A results table with latency, overlap and recall is saved
- [ ] A short write-up: which you'd use for Pengunie Health and why, with the deletion/sync problem covered
- [ ] The section 2.2 question is answered and ticked

**Concepts:** HNSW parameters (`m`, `ef_construction`, `ef_search`), payload/metadata filtering, approximate vs exact search, recall, dual-write consistency.

---

## 4. Progress log

| Date | Ticket | Status | Notes |
|---|---|---|---|
| 2026-11-29 | Project memory created | Done | |
| 2026-12-01 | Frontend stack chosen | Done | React + Vite + TS, Tailwind, shadcn/ui |
| 2026-12-01 | FE-01 Scaffold frontend | Deferred | Backend first |
| 2026-12-01 | BE-01 App factory, config, health endpoint | Done | `Settings` (APP_ prefix, SecretStr), `create_app`, `GET /api/health` Blueprint + `HealthResponse`, 4 pytest unit tests in src/tests/unit; doc: docs/BE-01-app-factory-config-health.md |
| 2026-12-01 | INFRA-01 docker compose Postgres | Done | pgvector image, host port 5433; healthy; doc: docs/INFRA-01-docker-compose-postgres.md |
| 2026-12-01 | SETUP Git, .gitignore, .gitkeep | Done | doc: docs/SETUP-git-and-gitignore.md |
| 2026-12-01 | BE-06b pgvector vs Qdrant | Added to roadmap | Do after BE-06 |
