"""Core data models for workflow definitions and execution results."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Callable, Mapping

TaskAction = Callable[[], Any]


class TaskStatus(StrEnum):
    """Lifecycle states used while a workflow is running."""

    PENDING = "pending"
    RUNNING = "running"
    RETRY_PENDING = "retry_pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    SKIPPED = "skipped"


class AttemptStatus(StrEnum):
    """Outcome of one concrete task execution attempt."""

    SUCCEEDED = "succeeded"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class Task:
    """A unit of work and its dependency/retry configuration."""

    id: str
    action: TaskAction
    dependencies: tuple[str, ...] = field(default_factory=tuple)
    retries: int = 0

    def __post_init__(self) -> None:
        task_id = self.id.strip()
        if not task_id:
            raise ValueError("Task id must be a non-empty string")
        if task_id != self.id:
            object.__setattr__(self, "id", task_id)
        if not callable(self.action):
            raise TypeError("Task action must be callable")
        if self.retries < 0:
            raise ValueError("Task retries must be zero or greater")

        normalized_dependencies = tuple(self.dependencies)
        if any(not dependency.strip() for dependency in normalized_dependencies):
            raise ValueError("Dependency ids must be non-empty strings")
        if len(set(normalized_dependencies)) != len(normalized_dependencies):
            raise ValueError("Task dependencies must not contain duplicates")
        object.__setattr__(self, "dependencies", normalized_dependencies)


@dataclass(frozen=True, slots=True)
class AttemptRecord:
    """Audit record for one invocation of a task action."""

    task_id: str
    attempt: int
    status: AttemptStatus
    started_at: datetime
    finished_at: datetime
    error: str | None = None


@dataclass(frozen=True, slots=True)
class TaskResult:
    """Final state of a task after workflow execution."""

    task_id: str
    status: TaskStatus
    attempts: int
    output: Any = None
    error: str | None = None

    @property
    def succeeded(self) -> bool:
        return self.status is TaskStatus.SUCCEEDED


@dataclass(frozen=True, slots=True)
class WorkflowResult:
    """Structured result returned after the workflow reaches terminal states."""

    task_results: Mapping[str, TaskResult]
    attempts: tuple[AttemptRecord, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "task_results", MappingProxyType(dict(self.task_results)))

    @property
    def succeeded(self) -> bool:
        return all(result.status is TaskStatus.SUCCEEDED for result in self.task_results.values())

    @property
    def execution_order(self) -> tuple[str, ...]:
        return tuple(f"{record.task_id}#{record.attempt}" for record in self.attempts)

    def for_task(self, task_id: str) -> TaskResult:
        return self.task_results[task_id]
