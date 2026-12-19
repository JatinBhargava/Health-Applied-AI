# Pengunie Health

Personal health record app with AI: upload medical reports, get plain-language explanations, track lab results over time, and ask questions answered with citations from your own documents.

> Learning project, built ticket by ticket. Synthetic data only; no real patient data.

## Stack

- **Backend:** Python 3.12, Flask, Pydantic, `uv`
- **Database:** PostgreSQL 17 + pgvector (Docker Compose)
- **AI:** embeddings, hybrid retrieval, RAG with citations
- **ML/NLP:** scikit-learn, spaCy, PyTorch / Hugging Face
- **Frontend (planned):** React + Vite + TypeScript, Tailwind, shadcn/ui

## Getting started

```bash
cp .env.example .env          # then set a real password
docker compose up -d          # start PostgreSQL + pgvector
docker compose ps             # wait for (healthy)
uv sync                       # install Python dependencies

# run the API on http://127.0.0.1:8000 (port 5000 is taken by macOS AirPlay)
uv run flask --app health_ai.app:create_app run --debug --port 8000
curl http://127.0.0.1:8000/api/health

uv run pytest -v              # run tests
```

## Learning notes

One doc per completed topic: why we chose each tool, the alternatives, and interview questions.

| Topic | Doc |
|---|---|
| Git, `.gitignore` and `.gitkeep` | [docs/SETUP-git-and-gitignore.md](docs/SETUP-git-and-gitignore.md) |
| INFRA-01: Local PostgreSQL with Docker Compose | [docs/INFRA-01-docker-compose-postgres.md](docs/INFRA-01-docker-compose-postgres.md) |
| BE-01: App factory, config and health endpoint | [docs/BE-01-app-factory-config-health.md](docs/BE-01-app-factory-config-health.md) |
