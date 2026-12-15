# EC2 Local Orchestrator

REST API for simulating, controlling state, and orchestrating AWS EC2-style instances. Built with a decoupled layered architecture in Python, relational persistence in SQLite, and containerized deployment on Linux.

## Architecture & Project Structure

```text
ec2-orchestrator/
├── app/
│   ├── __init__.py       # Package initialization
│   ├── models.py         # Domain layer: EC2Instance entity, business rules & state validation
│   ├── database.py       # Persistence layer: SQLite connection & parameterized CRUD queries
│   └── main.py           # Transport layer: FastAPI routes, Pydantic schemas & HTTP error mapping
├── sandbox.py            # Local domain testing script
├── requirements.txt      # Project dependencies (FastAPI, Uvicorn)
├── Dockerfile            # Linux container image definition
├── docker-compose.yml    # Service orchestration & persistent volume config
├── .dockerignore         # Docker build context exclusions
├── .gitignore            # Git exclusions (venv, cache, local SQLite DBs)
└── README.md             # Project documentation
```

## Development Progress

- [x] **Phase 1: Domain Layer & OOP**
  - Modeling of the `EC2Instance` entity with internal state protection (`stopped` / `running`) and CPU load validation (`0-100%`).
  - Implementation of `EC2Cluster` with $O(1)$ in-memory indexing using typed dictionaries (`dict[str, EC2Instance]`).
  - Semantic exception handling (`RuntimeError` for state conflicts, `ValueError` for invalid or duplicate data, `KeyError` for non-existent resources).
  - Clean object serialization via `.to_dict()`.

- [x] **Phase 2: Transport & Persistence Layer**
  - Exposing REST endpoints with FastAPI and ASGI server Uvicorn.
  - Mapping domain exceptions to HTTP status codes (`400`, `404`, `409`).
  - Persistence of instances and states in SQLite.

- [x] **Phase 3: Containerization & Deployment**
  - Packaging into a Docker image on a Linux environment (WSL2).
  - Configuring persistent volumes for SQLite via Docker Compose.

## REST API Endpoints (`app/main.py`)

| Method | Endpoint | Description | Status Codes |
| :--- | :--- | :--- | :--- |
| `POST` | `/instances` | Register a new EC2 instance (`stopped` by default) | `201`, `400` |
| `GET` | `/instances` | List all registered instances and their current metrics | `200` |
| `POST` | `/instances/{id}/start` | Start an instance (sets baseline CPU to `5%`) | `200`, `404` |
| `POST` | `/instances/{id}/stop` | Stop an instance (resets CPU to `0%`) | `200`, `404` |
| `PATCH` | `/instances/{id}/cpu` | Assign CPU load (`0-100%`) to a running instance | `200`, `400`, `404`, `409` |

## Domain Business Rules (`app/models.py`)

| Operation | Behavior / Constraint | Exception on Failure |
| :--- | :--- | :--- |
| `start()` | Changes status to `running` and assigns a base CPU load (`5%`). | N/A *(Idempotent)* |
| `stop()` | Changes status to `stopped` and resets CPU to `0%`. | N/A *(Idempotent)* |
| `assign_load(pct)` | Updates the CPU percentage only if the instance is `running` and `0 <= pct <= 100`. | `RuntimeError` / `ValueError` |
| `register(inst)` | Registers an instance in the cluster avoiding `instance_id` collisions. | `ValueError` |
| `get(id)` | Retrieves an active or stopped instance by its unique identifier. | `KeyError` |

## Running with Docker (Recommended)

1. **Clone the repository:**
   ```bash
   git clone <YOUR_REPO_URL>
   cd ec2-orchestrator
   ```

2. **Build and start the containerized service:**
   ```bash
   docker compose up -d --build
   ```

3. **Explore the interactive API docs:**
   Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) in your browser.

## Local Execution (Without Docker)

1. **Create and activate the virtual environment:**
   ```bash
   python -m venv venv

   # On Windows:
   .\venv\Scripts\activate

   # On Linux / macOS:
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the API server or domain tests:**
   ```bash
   # Start FastAPI server
   uvicorn app.main:app --reload

   # Or run domain layer tests
   python sandbox.py
   ```