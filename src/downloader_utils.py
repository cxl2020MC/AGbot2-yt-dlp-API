import asyncio
from dataclasses import dataclass
from enum import StrEnum
from typing import Any
from uuid import UUID, uuid7

import pydantic
from yt_dlp import YoutubeDL

ydl = YoutubeDL()
tasks: dict[UUID, Task] = {}


class Status(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    FAILED = "failed"


class Task(pydantic.BaseModel):
    task_id: UUID = pydantic.Field(default_factory=uuid7)
    url: str
    status: Status = Status.PENDING
    task: asyncio.Task[Any] | None = None


def extract_info(url: str):
    info = ydl.extract_info(url, download=False)
    return info


def sanitize_info(url: str):
    info = ydl.extract_info(url)
    return ydl.sanitize_info(info)


def create_task(url: str):
    task_id = uuid7()
    tasks[task_id] = Task(url=url, status=Status.PENDING)
    return task_id


def get_task(task_id: UUID):
    task = tasks.get(task_id)
    if task is None:
        raise ValueError(f"Task with ID {task_id} not found.")
    return task
