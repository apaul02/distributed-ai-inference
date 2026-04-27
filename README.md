## Core Features

* **Asynchronous I/O**: Built on **FastAPI** and **uvicorn**, utilizing an asynchronous event loop to handle thousands of concurrent requests without blocking.

* **Enterprise Database Layer**: Uses **SQLAlchemy 2.0** with strict **`Mapped` typing and the hyper-fast `asyncpg` Cython driver. Implements advanced connection pooling for the API and synchronous connections for background workers.

* **Distributed Task Queue**: Offloads heavy CPU/GPU ML tasks to completely isolated Celery worker processes, brokered by **Redis**.

* **Real-Time Streaming**: Features native **WebSocket** integration to push live inference updates and token streams directly to the client without polling.

* **Production Armor**: Custom global Rate Limiter backed by async Redis.

* **Blazing Fast Builds**: Dependency management and container resolution powered by Astral's `uv`.

## Quickstart (Docker Compose)

The entire infrastructure (PostgreSQL, Redis, FastAPI, Celery) is containerized and orchestrated via Docker Compose.

#### Prerequisites

* Docker & Docker Compose

#### ingnition

```bash
git clone https://github.com/apaul02/distributed-ai-inference
cd inference-engine

docker compose up --build
```

The API will be available at `http://localhost:8000`

## API Reference

1. **Submit an Inference Job**
Offloads a prompt to the Celery worker queue and returns a tracking UUID instantly.

**Request**:

```bash
curl -X POST [http://127.0.0.1:8000/jobs](http://127.0.0.1:8000/jobs) \\
     -H "Content-Type: application/json" \\
     -d '{"model_name": "llama-3-8b", "prompt": "Explain the mechanics of a black hole."}'
```

**Response (201 Created)**:

```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "model_name": "llama-3-8b",
  "status": "pending",
  "prompt": "Explain the mechanics of a black hole.",
  "result": null,
  "created_at": "2026-04-11T12:00:00Z"
}
```

2. **Stream Results (WebSocket)**:
Opens a persistent two-way pipe to receive the exact millisecond the worker finishes processing.

**Connect via wscat:**

```bash
npx wscat -c ws://127.0.0.1:8000/ws/jobs/123e4567-e89b-12d3-a456-426614174000
```

The server will push JSON updates and gracefully close the connection when status reaches completed.
