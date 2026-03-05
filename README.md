# Agentic Architecture Demos (Python 3.14+)

Concise, runnable demos for a Udemy course:
- `src/01-agent-gateway/main.py`: FastAPI gateway with a mock agent endpoint
- `src/02-mcp-tool-server/server.py`: MCP tool server (FastMCP) with tools and resource
- `src/03-event-worker/worker.py`: Async event-driven worker with retries and idempotency
- `src/shared/config.py`: Shared env-based configuration via `pydantic-settings`

## Setup

```bash
python -m venv .venv
```

### Windows (PowerShell)

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### macOS/Linux

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

### 1) Agent Gateway (FastAPI)

```bash
fastapi dev src/01-agent-gateway/main.py --host 127.0.0.1 --port 8000
```

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Agent query:

```bash
curl -X POST http://127.0.0.1:8000/agent/query \
  -H "Content-Type: application/json" \
  -d "{\"user_id\":\"u-123\",\"prompt\":\"Design a retry policy\"}"
```

### 2) MCP Tool Server (streamable-http transport)

```bash
python src/02-mcp-tool-server/server.py
```

Default endpoint:
- `http://127.0.0.1:8001/mcp`

### 3) Event Worker

```bash
python src/03-event-worker/worker.py
```

## Environment Variables (optional)

```bash
AGENT_DEMO_ENV=dev
AGENT_DEMO_AGENT_NAME=mock-architect
AGENT_DEMO_MCP_HOST=127.0.0.1
AGENT_DEMO_MCP_PORT=8001
AGENT_DEMO_MCP_PATH=/mcp
AGENT_DEMO_WORKER_POLL_SECONDS=0.5
```

## Why this matters for agentic architecture

- Separates concerns across gateway, tool server, and worker, mirroring real production boundaries.
- Demonstrates tool-based extension via MCP without coupling business logic to a single API.
- Shows resilient async processing with retry and idempotency, critical for agent workflows.
- Uses typed config and contracts so components stay composable, testable, and easier to evolve.
