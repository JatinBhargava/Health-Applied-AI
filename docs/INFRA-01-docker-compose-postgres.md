# INFRA-01: Local PostgreSQL with Docker Compose

**Status:** Done (2026-12-01)
**Files:** [`docker-compose.yml`](../docker-compose.yml), [`.env.example`](../.env.example)

---

## What we built

One command, `docker compose up -d`, starts a PostgreSQL 17 database with the pgvector extension available. Its data survives restarts, and its passwords live in `.env`, never in git.

```
your Mac                              Docker
─────────────────────────             ──────────────────────────────────
Flask app (uv run)  ──localhost:5433──▶  container: pengunie-health-db
psql / DB client                         image: pgvector/pgvector:pg17
                                         port 5432 inside the container
                                         data ──▶ named volume "pgdata"
```

Flask runs directly on the Mac for now, which makes debugging easy. Only the database runs in a container.

---

## Why we use each piece

### Docker Compose
- **One file describes the whole local environment.** A new contributor runs `docker compose up -d` and gets the same database version and settings, without installing Postgres themselves.
- **Disposable.** `docker compose down -v` wipes everything; `up` starts fresh. Useful when testing migrations.
- **Room to grow.** Later services (Qdrant in BE-06b, the Flask app, a worker) are added as more entries under `services:`.

### The `pgvector/pgvector:pg17` image
- This is still **PostgreSQL**: the official image with the pgvector extension already compiled in.
- **One database for both relational data and vectors.** Users, documents, lab values and embeddings sit side by side.
- **Filtering by user is plain SQL.** In a health app, search must only ever return the current user's chunks. With pgvector, `WHERE user_id = ...` and joins to `documents` are part of the same query as the vector search.
- **Transactions.** A document row and its chunk embeddings can be written together, so a crash never leaves half a document.
- **Keyword search built in** (`tsvector`), so hybrid search doesn't need a second system.
- **Scale fits.** One person's reports produce thousands of chunks, and pgvector's HNSW index handles millions.

### Pinning the tag to `pg17`
- `pg17` means "the newest build of Postgres 17". `docker compose pull` brings bug fixes (17.x) that are safe on existing data.
- We avoid `latest` because a **new major version cannot read the old version's data files**. An ordinary pull could break the database until a dump and restore or `pg_upgrade` is done.
- A stricter option is a tag such as `0.8.x-pg17`, which pins the pgvector version too. That makes benchmarks reproducible.
- The `CREATED` date in `docker images` is when the image was **built**, not when you pulled it. An image a couple of months old is normal.

### Named volume (`pgdata`)
- Containers are disposable, but data must not be. The volume lives outside the container, so `docker compose down` keeps the data and only `down -v` deletes it.
- A **named volume** (managed by Docker) is used rather than a **bind mount** (a folder in the repo). It avoids file-permission problems on macOS and keeps database files out of the project folder.

### Healthcheck (`pg_isready`)
- "Container is running" is not the same as "Postgres accepts connections". The healthcheck tells Docker when the database is actually ready.
- Later, another service can wait for it with `depends_on: { db: { condition: service_healthy } }`.

### `.env` and `${VAR}` interpolation
- Compose automatically reads `.env` from the same folder and fills in `${POSTGRES_USER}` and the other variables.
- `${POSTGRES_PORT:-5433}` means "use the variable if it's set, otherwise 5433".
- `.env` is git-ignored. `.env.example` is committed with placeholder values so others know which variables to set.
- **Important:** the `POSTGRES_*` variables only take effect the **first time**, while the volume is empty. Changing the password later requires `down -v`, which deletes the data, or an `ALTER USER` command.

### Host port 5433
- Port 5432 on the Mac may already be in use by a locally installed Postgres or another project's container. Mapping `5433:5432` avoids the clash.
- From the Mac: `localhost:5433`. From another container in the same compose file: `db:5432`, because the service name is its hostname.

### Why no Dockerfile
- A Dockerfile builds **your own** image. Here a ready-made image is enough. A Dockerfile comes later, when the Flask app is containerised.
- pgvector is **enabled** with `CREATE EXTENSION vector;` in an Alembic migration (BE-06), not with an init script, so the setup is saved in the migration history.

---

## Alternatives we considered

### Other ways to run Postgres locally

| Option | Pros | Cons |
|---|---|---|
| **Docker Compose** (chosen) | Same everywhere, disposable, multi-service | Needs Docker running |
| Homebrew `postgresql@17` | No Docker, native speed | pgvector installed separately; versions vary per machine |
| Postgres.app | Simple macOS app | macOS only, harder to reproduce |
| Managed cloud database (Neon, Supabase, RDS) | Nothing to run locally | Needs internet, costs, slower feedback |

### Other Postgres images

| Image | What it adds |
|---|---|
| `postgres:17` (official) | Nothing; pgvector needs a custom Dockerfile |
| **`pgvector/pgvector:pg17`** (chosen) | pgvector |
| `paradedb/paradedb` | pgvector + `pg_search` (BM25 keyword ranking) |
| `timescale/timescaledb-ha` | pgvector + pgvectorscale + TimescaleDB time series; heavier |
| `supabase/postgres` | Many extensions, tuned for the Supabase platform |

### Dedicated vector databases

| Option | Notes |
|---|---|
| Qdrant | Rust, fast, strong filtering. **Compared hands-on in BE-06b** |
| Chroma | Easiest in Python; mostly for prototypes |
| Weaviate | Built-in hybrid search and modules |
| Milvus | Built for billions of vectors; many containers |

**When a dedicated vector database wins:** tens of millions of vectors or more, heavy filtered search under high traffic, or advanced features such as quantization and multi-vector search.
**The cost:** two databases to keep in sync. Every insert or delete must happen in both.

---

## Commands

| Command | What it does |
|---|---|
| `docker compose up -d` | Start in the background |
| `docker compose ps` | Status; look for `(healthy)` |
| `docker compose logs -f db` | Follow database logs |
| `docker compose exec db psql -U pengunie -d pengunie_health` | Open a SQL shell |
| `docker compose config` | Check the file and show it with variables filled in |
| `docker compose pull` | Update the image within the pinned tag |
| `docker compose down` | Stop and remove the container; **data kept** |
| `docker compose down -v` | Same, but **deletes the data volume** |

---

## Interview questions

<details>
<summary><b>1. What's the difference between an image and a container?</b></summary>

An image is a read-only template: filesystem plus metadata. A container is a running instance of an image with its own writable layer. Many containers can run from one image. Deleting a container loses its writable layer, which is why databases need volumes.
</details>

<details>
<summary><b>2. Why does the database need a volume?</b></summary>

A container's writable layer is deleted with the container. A volume stores data outside the container's lifecycle, so you can recreate or upgrade the container and keep the data.
</details>

<details>
<summary><b>3. Named volume vs bind mount?</b></summary>

A named volume is managed by Docker, portable, and has no host-path or permission issues. Use it for database data. A bind mount maps a specific host folder into the container. Use it for source code during development (live reload) or config files you edit.
</details>

<details>
<summary><b>4. What does <code>"5433:5432"</code> mean?</b></summary>

`HOST:CONTAINER`. Port 5433 on the host forwards to port 5432 inside the container. Containers on the same compose network don't use the host port. They connect directly to `db:5432`.
</details>

<details>
<summary><b>5. How do two containers in one compose file find each other?</b></summary>

Compose creates a default network, and each service name becomes a DNS hostname on it. The app container connects to `db:5432`, not `localhost`. Inside a container, `localhost` means that container itself.
</details>

<details>
<summary><b>6. Does <code>depends_on</code> wait for the database to be ready?</b></summary>

Not by default. It only controls start order. To wait until the database accepts connections, add a healthcheck and use `condition: service_healthy`. Apps should still retry connections, because databases can restart.
</details>

<details>
<summary><b>7. Why not use the <code>latest</code> tag?</b></summary>

It isn't reproducible: two machines can get different versions. For databases it is dangerous, because a major version upgrade can't read the old data directory. Pin a major version, or a full version for strict reproducibility.
</details>

<details>
<summary><b>8. How do you keep secrets out of a compose file?</b></summary>

Use `${VAR}` interpolation from a git-ignored `.env`, and commit a `.env.example` with placeholder values. In production, use Docker secrets, or a secrets manager such as AWS Secrets Manager or Vault, rather than plain environment variables.
</details>

<details>
<summary><b>9. You changed <code>POSTGRES_PASSWORD</code> in <code>.env</code> but the old password still works. Why?</b></summary>

The official Postgres image only runs initialisation (creating the user, password and database) when the data directory is empty. The existing volume already holds the old setup. Fix it with `ALTER USER ... PASSWORD ...`, or wipe the data with `down -v`.
</details>

<details>
<summary><b>10. Why pgvector instead of a dedicated vector database for this app?</b></summary>

The data is relational (users → documents → chunks). Per-user filtering is a security requirement, and SQL handles it in the same query as the vector search. Transactions keep documents and embeddings consistent. At our scale, thousands to millions of vectors, pgvector with HNSW performs well. A dedicated vector database adds a second system to keep in sync for little gain until the scale is much larger.
</details>

<details>
<summary><b>11. How would you upgrade from Postgres 17 to 18?</b></summary>

Major versions have incompatible data files. Options: `pg_dump` from 17 and restore into a fresh 18 container, or run `pg_upgrade`. Back up first. Also check image-specific changes: Postgres 18 images moved the data path, so the volume mounts at `/var/lib/postgresql`.
</details>

<details>
<summary><b>12. Docker Compose vs Kubernetes?</b></summary>

Compose runs several containers on one machine and is ideal for local development and small deployments. Kubernetes orchestrates containers across many machines, with scheduling, self-healing, scaling and rolling updates. It's far more to operate.
</details>
