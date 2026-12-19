# BE-01: App factory, config and health endpoint

**Status:** Done (2026-12-01)
**Files:** [`config.py`](../src/health_ai/config.py), [`app.py`](../src/health_ai/app.py), [`api/health.py`](../src/health_ai/api/health.py), [`schemas/common.py`](../src/health_ai/schemas/common.py), [`tests/conftest.py`](../src/tests/conftest.py), [`tests/unit/test_health.py`](../src/tests/unit/test_health.py), [`pyproject.toml`](../pyproject.toml)

---

## What we built

The skeleton every later ticket plugs into: typed settings from the environment, a function that builds the Flask app, one JSON endpoint, and tests that run without a server or a real `.env`.

```
.env / environment ──▶ Settings (pydantic-settings, APP_ prefix)
                              │
                              ▼
                 create_app(settings=None) ──▶ Flask app
                              │                 ├─ config["SECRET_KEY"]
                              │                 ├─ extensions["settings"]
                              │                 └─ blueprint "health" at /api
                              ▼
GET /api/health ──▶ health() ──▶ HealthResponse ──▶ {"status": "ok", "app_name": ..., "environment": ...}
```

```bash
uv run flask --app health_ai.app:create_app run --debug --port 8000   # run the dev server
uv run flask --app health_ai.app:create_app routes                    # list routes
curl -i http://127.0.0.1:8000/api/health                              # call the endpoint
uv run pytest -v                                                      # run tests
uv run ruff check src && uv run ruff format src                       # lint and format
```

Port 8000 is used because macOS AirPlay Receiver already listens on port 5000, Flask's default.

---

## Why we use each piece

### Step 1: `Settings` with pydantic-settings
- **One typed object for all configuration.** Values come from environment variables or `.env`, are converted to the right types, and are checked at startup. A missing `APP_SECRET_KEY` fails immediately with a clear `ValidationError`, not later inside a request.
- **`env_prefix="APP_"`.** Only `APP_*` variables are read, so `APP_ENVIRONMENT` can't clash with variables like `ENVIRONMENT` or `DEBUG` that other tools set. `extra="ignore"` lets `.env` also hold variables for other tools, such as the `POSTGRES_*` ones Docker Compose uses.
- **`Literal["dev", "test", "prod"]`.** A typo such as `APP_ENVIRONMENT=prdo` is rejected, instead of quietly running with the wrong behaviour.
- **`SecretStr` for the secret key.** Its `repr` and `str` print `'**********'`, so the key doesn't leak into logs, tracebacks or debug output. You must call `.get_secret_value()` to read it, which makes every real use deliberate and easy to search for.
- **`@lru_cache` on `get_settings()`.** The environment is read once, and every caller gets the same object. Tests skip the cache by building their own `Settings`.

### Step 2: the app factory `create_app()`
- **A function that builds the app, rather than a global `app = Flask(...)`.** Each call returns a fresh, independent app. Tests can build one per test with different settings, and nothing runs at import time.
- **`settings: Settings | None = None`.** The Flask CLI calls the factory with no arguments, so it falls back to `get_settings()`. Tests pass their own settings. This is a small form of **dependency injection**.
- **`SECRET_KEY` gets the real string.** Flask signs session cookies with it. Passing the `SecretStr` object would set the key to the literal text `'**********'`, and sessions would break without any error.
- **`app.testing = True` when `environment == "test"`.** Errors then reach the test instead of being turned into a 500 page, which makes failures easier to read.
- **`app.extensions["settings"]`.** `extensions` is the dict Flask provides for extensions to store their state. Storing the settings there lets any request handler read them through `current_app`, with no import of a global.

### Step 3: health endpoint with a Blueprint and a Pydantic response
- **Blueprint.** A group of routes built on its own and attached inside the factory with `register_blueprint`. Every feature (documents, chat) will get its own Blueprint in `api/`. The `url_prefix=settings.api_prefix` adds `/api` in one place.
- **`@bp.get("/health")` is what makes a function a route.** Without the decorator the function exists, but Flask never learns about it, and the URL returns 404. `flask routes` shows what is really registered.
- **`current_app`.** A proxy for the app handling the current request. The Blueprint can read settings without importing `create_app`, which would cause a circular import.
- **`HealthResponse` (Pydantic) for the response body.** The shape of the JSON is defined once, with types, and the handler can't return a misspelled field. Returning `model_dump()` (a dict) lets Flask turn it into JSON with status 200.
- **Health vs readiness.** This is a *liveness* check: "is the process up?" A *readiness* check ("can it reach Postgres?") comes in BE-02, once the app talks to the database.
- **Empty `__init__.py` files** make `api/`, `schemas/` and `tests/` ordinary packages. Without them Python treats the folders as namespace packages, which works but confuses some tools.

### Step 4: pytest with fixtures and the test client
- **Fixtures** build each test's inputs, matched by argument name: `client` depends on `app`, which depends on `settings`. They live in `src/tests/conftest.py` so both `unit/` and `integration/` can use them.
- **`Settings(_env_file=None, ...)`.** Tests never read the real `.env`, so they pass the same way on any machine and in CI.
- **`app.test_client()`** calls the app directly in the same process, with no server, port or network. The 4 tests run in about 0.03 s.
- **`unit/` vs `integration/`.** These tests need nothing outside the app, so they are unit tests. Tests that need a real Postgres go in `integration/` (from BE-02).
- **`testpaths = ["src/tests"]`** in `pyproject.toml` tells pytest where to look, so `uv run pytest` alone is enough.

---

## Alternatives we considered

### Configuration

| Option | Pros | Cons |
|---|---|---|
| **pydantic-settings** (chosen) | Types, validation, secrets, `.env` support, same library as our schemas | One more dependency |
| `os.environ.get(...)` everywhere | No dependency | No types or validation; config scattered across files; typos fail late |
| `python-dotenv` + a config class | Simple | You write the type conversion and validation yourself |
| Flask `app.config.from_object` / `from_prefixed_env` | Built in | Untyped dict; values aren't validated |
| Dynaconf / Hydra | Layered files, many sources | More than this app needs |

### App structure

| Option | Pros | Cons |
|---|---|---|
| **App factory** (chosen) | One app per test, nothing runs at import time, config injected | Slightly more code than a global |
| Global `app = Flask(__name__)` | Shortest; fine for a demo | Hard to test with different config; tends to cause circular imports |

### Web framework

| Option | Pros | Cons |
|---|---|---|
| **Flask** (chosen) | Small, explicit, widely used; good for learning the pieces | Validation and API docs are added by hand |
| FastAPI | Pydantic built in, async, automatic OpenAPI docs | Hides some of what we want to learn; async adds concepts |
| Django | Batteries included: ORM, admin, auth | Heavy for an API-first app; its own ORM instead of SQLAlchemy |

### Validating responses

| Option | Pros | Cons |
|---|---|---|
| **Pydantic model + `model_dump()`** (chosen) | Explicit and simple | Request validation is wired up by hand |
| Return a plain dict | Least code | No single definition of the response shape |
| flask-smorest / APIFlask / flask-pydantic | Automatic validation and OpenAPI docs | More magic; can add later if needed |

---

## Problems we hit

| Symptom | Cause | Fix |
|---|---|---|
| `curl /api/health` returned 404 | `@bp.get("/health")` decorator was missing, so the Blueprint had no routes | Add the decorator; check with `flask routes` |
| pytest: `collected 0 items` | Test files were created but empty on disk | Put the code in the files that pytest reads; check with `ls -l` |
| `ruff format --check` flagged 3 files | Spacing: 8-space indent, `settings:Settings`, missing final newline | `uv run ruff format src` |

---

## Interview questions

<details>
<summary><b>1. What is the application factory pattern in Flask, and why use it?</b></summary>

A function (`create_app`) that builds and returns a configured Flask app, instead of a module-level global. It lets you create several apps with different configs (one per test, or dev vs prod), avoids side effects at import time, and avoids circular imports, because Blueprints don't need to import a global `app`. Extensions are initialised inside it with `ext.init_app(app)`.
</details>

<details>
<summary><b>2. What is a Blueprint?</b></summary>

A group of routes, error handlers and templates that isn't tied to an app until you call `app.register_blueprint(bp, url_prefix=...)`. It lets you split an app by feature and mount the same group under a prefix. Endpoint names are namespaced: `health.health` is the `health` function in the `health` Blueprint.
</details>

<details>
<summary><b>3. What is <code>current_app</code>, and when does it work?</b></summary>

A context-local proxy to the app handling the current request or CLI command. It only works inside an application context, which Flask pushes automatically during a request. Outside one (for example at import time or in a background thread) you get `RuntimeError: Working outside of application context`, and you'd use `with app.app_context():`.
</details>

<details>
<summary><b>4. Why <code>SecretStr</code> instead of <code>str</code> for secrets?</b></summary>

It hides the value in `repr`, `str` and error messages (`'**********'`), so secrets don't end up in logs or tracebacks by accident. Reading it requires an explicit `.get_secret_value()`, which makes real uses easy to find in a code review. It doesn't encrypt anything; it only prevents accidental exposure.
</details>

<details>
<summary><b>5. What is Flask's <code>SECRET_KEY</code> used for?</b></summary>

Signing data the server gives to the client and must be able to trust later: the `session` cookie, flash messages, and CSRF tokens (with Flask-WTF). If it leaks, anyone can forge a session. It must be long and random (`secrets.token_urlsafe(32)`), different per environment, and kept out of git.
</details>

<details>
<summary><b>6. How does the app get its configuration in the twelve-factor style?</b></summary>

From environment variables, not files committed to git. The same build runs in dev, test and prod with different environments. Locally `.env` fills in the variables; in production the platform or a secrets manager provides them. `.env.example` documents which variables exist.
</details>

<details>
<summary><b>7. Why cache <code>get_settings()</code> with <code>lru_cache</code>, and what is the catch?</b></summary>

Reading and validating the environment once is enough, and every caller gets the same object. The catch is that changes to the environment after the first call aren't seen, and tests that call `get_settings()` share state. That's why tests build `Settings(...)` directly and pass it to `create_app`. If needed, `get_settings.cache_clear()` resets it.
</details>

<details>
<summary><b>8. Liveness vs readiness checks?</b></summary>

Liveness: "is the process alive?" If it fails, the orchestrator (for example Kubernetes) restarts the container. Readiness: "can it serve traffic right now?" Usually it checks dependencies such as the database. If it fails, the load balancer stops sending traffic but doesn't restart anything. Liveness checks should stay cheap and must not depend on the database; otherwise a database outage restarts every app container.
</details>

<details>
<summary><b>9. How do you test a Flask app without starting a server?</b></summary>

`app.test_client()` returns a client that calls the app's WSGI interface directly in the same process: `client.get("/api/health")` returns a response object with `status_code`, `get_json()` and headers. Pytest fixtures build the app with test settings for each test.
</details>

<details>
<summary><b>10. What does <code>app.testing = True</code> change?</b></summary>

It sets `TESTING`, which turns on `PROPAGATE_EXCEPTIONS`: exceptions reach the test client instead of being turned into a 500 error page, so the test shows the real traceback. Extensions can also read `app.testing` to behave differently in tests.
</details>

<details>
<summary><b>11. What are pytest fixtures and <code>conftest.py</code>?</b></summary>

Fixtures are functions marked `@pytest.fixture` that provide test inputs. Pytest injects them by matching argument names, and fixtures can depend on other fixtures. `conftest.py` holds fixtures shared by every test in its folder and the folders below it, without imports. Scope (`function`, `module`, `session`) controls how often a fixture is rebuilt.
</details>

<details>
<summary><b>12. Unit test vs integration test?</b></summary>

A unit test checks one piece in isolation, with no real external services; it is fast and gives the same result every run. An integration test checks pieces working together with real dependencies such as a database. The health tests are unit tests; tests that hit Postgres (from BE-02) are integration tests.
</details>

<details>
<summary><b>13. Flask vs FastAPI?</b></summary>

Flask is synchronous by default, small and explicit; validation and OpenAPI docs are added with libraries. FastAPI is built on Starlette and Pydantic, supports `async` natively, validates requests from type hints and generates OpenAPI docs automatically. For I/O-heavy APIs with many concurrent requests (such as streaming LLM responses), FastAPI's async model is a common choice; Flask can handle the same load with more worker processes or threads.
</details>

<details>
<summary><b>14. Why does <code>flask --app health_ai.app:create_app</code> work with no arguments?</b></summary>

When `--app` points to a callable, the Flask CLI calls it to get the app. With just `--app health_ai.app`, it also looks for a factory named `create_app` or `make_app`. Because the factory is called with no arguments, every parameter needs a default, which is why `settings` defaults to `None`.
</details>
