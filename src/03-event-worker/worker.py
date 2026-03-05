from __future__ import annotations

import asyncio
import contextlib
from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Any
import logging

sys.path.append(str(Path(__file__).resolve().parents[1]))
from shared.config import settings


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


@dataclass(slots=True)
class QueuedTask:
    idempotency_key: str
    payload: dict[str, Any]
    max_retries: int = 3


class WorkerState:
    def __init__(self) -> None:
        self.processed_keys: set[str] = set()
        self.attempts: dict[str, int] = {}


async def process_task(task: QueuedTask, state: WorkerState) -> None:
    attempt = state.attempts.get(task.idempotency_key, 0) + 1
    state.attempts[task.idempotency_key] = attempt

    fail_once = bool(task.payload.get("fail_once", False))
    if fail_once and attempt == 1:
        raise RuntimeError("Simulated transient failure")

    await asyncio.sleep(0.1)
    state.processed_keys.add(task.idempotency_key)
    logging.info("Processed task key=%s attempt=%d", task.idempotency_key, attempt)


async def worker_loop(queue: asyncio.Queue[QueuedTask], state: WorkerState) -> None:
    while True:
        task = await queue.get()
        key = task.idempotency_key

        if key in state.processed_keys:
            logging.info("Skipping duplicate task key=%s (idempotent)", key)
            queue.task_done()
            continue

        try:
            await process_task(task, state)
        except Exception as exc:
            attempts = state.attempts.get(key, 0)
            if attempts < task.max_retries:
                logging.warning(
                    "Retrying task key=%s attempt=%d/%d error=%s",
                    key,
                    attempts,
                    task.max_retries,
                    exc,
                )
                await asyncio.sleep(settings.worker_poll_seconds)
                await queue.put(task)
            else:
                logging.error("Task key=%s failed after %d attempts", key, attempts)
        finally:
            queue.task_done()


async def seed_queue(queue: asyncio.Queue[QueuedTask]) -> None:
    tasks = [
        QueuedTask(idempotency_key="task-1", payload={"kind": "email"}),
        QueuedTask(idempotency_key="task-2", payload={"kind": "summary", "fail_once": True}),
        QueuedTask(idempotency_key="task-1", payload={"kind": "email-duplicate"}),
        QueuedTask(idempotency_key="task-3", payload={"kind": "metrics"}),
    ]
    for task in tasks:
        await queue.put(task)


async def main() -> None:
    queue: asyncio.Queue[QueuedTask] = asyncio.Queue()
    state = WorkerState()

    await seed_queue(queue)

    worker = asyncio.create_task(worker_loop(queue, state))
    await queue.join()

    worker.cancel()
    with contextlib.suppress(asyncio.CancelledError):
        await worker

    logging.info("Done. processed=%s attempts=%s", sorted(state.processed_keys), state.attempts)


if __name__ == "__main__":
    asyncio.run(main())
