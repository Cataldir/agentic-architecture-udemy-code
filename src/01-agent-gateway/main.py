from __future__ import annotations

from pathlib import Path
import sys
from typing import Any
from uuid import uuid4

from fastapi import FastAPI
from pydantic import BaseModel, Field

sys.path.append(str(Path(__file__).resolve().parents[1]))
from shared.config import settings


class HealthResponse(BaseModel):
    status: str
    service: str
    environment: str


class AgentQueryRequest(BaseModel):
    user_id: str = Field(min_length=1)
    prompt: str = Field(min_length=1)
    context: dict[str, Any] | None = None


class AgentQueryResponse(BaseModel):
    request_id: str
    agent: str
    answer: str
    metadata: dict[str, Any]


app = FastAPI(title="Agent Gateway Demo", version="1.0.0")


async def mock_agent_query(payload: AgentQueryRequest) -> AgentQueryResponse:
    answer = (
        f"[{settings.agent_name}] Suggestion for '{payload.prompt}': "
        "split gateway/tooling/worker concerns, then add observability."
    )
    return AgentQueryResponse(
        request_id=str(uuid4()),
        agent=settings.agent_name,
        answer=answer,
        metadata={
            "user_id": payload.user_id,
            "context_keys": list((payload.context or {}).keys()),
        },
    )


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        service="agent-gateway",
        environment=settings.environment,
    )


@app.post("/agent/query", response_model=AgentQueryResponse)
async def query_agent(payload: AgentQueryRequest) -> AgentQueryResponse:
    return await mock_agent_query(payload)
