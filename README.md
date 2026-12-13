# EC2 Local Orchestrator

REST API in development for the simulation, state control, and basic orchestration of AWS EC2-style instances. Built with a decoupled layered architecture in Python, relational persistence in SQLite, and containerized deployment on Linux.

## Architecture and Project Structure

```text
ec2-orchestrator/
├── app/
│   ├── __init__.py       # Application package initialization
│   └── models.py         # Domain layer: business rules, entities, and exceptions
├── sandbox.py            # Unit/manual testing script for the domain layer
├── requirements.txt      # Project dependencies (FastAPI, Uvicorn)
├── .gitignore            # Exclusion of virtual environments, cache, and local databases
└── README.md             # Technical documentation and development status
```

## Development Progress

* [x] **Phase 1: Domain Layer & OOP**
  * Modeling of the `EC2Instance` entity with internal state protection (`stopped` / `running`) and CPU load validation (`0-100%`).
  * Implementation of `EC2Cluster` with $O(1)$ in-memory indexing using typed dictionaries (`dict[str, EC2Instance]`).
  * Semantic exception handling (`RuntimeError` for state conflicts, `ValueError` for invalid or duplicate data, `KeyError` for non-existent resources).
  * Clean object serialization via `.to_dict()`.

* [ ] **Phase 2: Transport & Persistence Layer** *(In progress)*
  * Exposing REST endpoints with FastAPI and ASGI server Uvicorn.
  * Mapping domain exceptions to HTTP status codes (`400`, `404`, `409`).
  * Persistence of instances and states in SQLite.

* [ ] **Phase 3: Containerization & Deployment**
  * Packaging into a Docker image on a Linux environment (WSL2).
  * Configuring persistent volumes for SQLite.

## Implemented Business Rules (`app/models.py`)

| Operation | Behavior / Constraint | Exception on Failure |
| :--- | :--- | :--- |
| `start()` | Changes status to `running` and assigns a base CPU load (`5%`). | N/A *(Idempotent)* |
| `stop()` | Changes status to `stopped` and resets CPU to `0%`. | N/A *(Idempotent)* |
| `assign_load(pct)` | Updates the CPU percentage only if the instance is `running` and `0 <= pct <= 100`. | `RuntimeError` / `ValueError` |
| `register(inst)` | Registers an instance in the cluster avoiding `instance_id` collisions. | `ValueError` |
| `get(id)` | Retrieves an active or stopped instance by its unique identifier. | `KeyError` |

## Local Installation and Execution

1. **Clone the repository:**
   ```bash
   git clone <YOUR_REPOSITORY_URL>
   cd ec2-orchestrator
   ```

2. **Create and activate the virtual environment:**
   ```bash
   python -m venv venv

   # On Windows:
   .\venv\Scripts\activate

   # On Linux / macOS:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run domain layer tests:**
   ```bash
   python sandbox.py
   ```