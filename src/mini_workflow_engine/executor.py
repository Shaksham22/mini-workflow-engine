"""Workflow execution and retry handling."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Any

from .models import (
    AttemptRecord,
    AttemptStatus,
    Task,
    TaskResult,
    TaskStatus,
    WorkflowResult,
)
from .scheduler import Scheduler


class Executor:
    """Execute a validated set of tasks to completion."""

    def __init__(self, tasks: Mapping[str, Task]) -> None:
        self._tasks = dict(tasks)
        self._scheduler = Scheduler(self._tasks)

    def run(self) -> WorkflowResult:
        states = {task_id: TaskStatus.PENDING for task_id in self._tasks}
        attempt_counts = {task_id: 0 for task_id in self._tasks}
        outputs: dict[str, Any] = {}
        errors: dict[str, str | None] = {task_id: None for task_id in self._tasks}
        attempts: list[AttemptRecord] = []

        while not self._scheduler.terminal(states):
            self._apply_dependency_skips(states, errors)
            if self._scheduler.terminal(states):
                break

            task_id = self._scheduler.next_task(states)
            if task_id is None:
                raise RuntimeError("No runnable task found for a non-terminal workflow")

            task = self._tasks[task_id]
            attempt_counts[task_id] += 1
            attempt_number = attempt_counts[task_id]
            states[task_id] = TaskStatus.RUNNING
            started_at = datetime.now(UTC)

            try:
                output = task.action()
            except Exception as exc:  # noqa: BLE001 - task failures are workflow data
                finished_at = datetime.now(UTC)
                error = f"{type(exc).__name__}: {exc}"
                errors[task_id] = error
                attempts.append(
                    AttemptRecord(
                        task_id=task_id,
                        attempt=attempt_number,
                        status=AttemptStatus.FAILED,
                        started_at=started_at,
                        finished_at=finished_at,
                        error=error,
                    )
                )
                if attempt_number <= task.retries:
                    states[task_id] = TaskStatus.RETRY_PENDING
                else:
                    states[task_id] = TaskStatus.FAILED
            else:
                finished_at = datetime.now(UTC)
                outputs[task_id] = output
                errors[task_id] = None
                states[task_id] = TaskStatus.SUCCEEDED
                attempts.append(
                    AttemptRecord(
                        task_id=task_id,
                        attempt=attempt_number,
                        status=AttemptStatus.SUCCEEDED,
                        started_at=started_at,
                        finished_at=finished_at,
                    )
                )

        task_results = {
            task_id: TaskResult(
                task_id=task_id,
                status=states[task_id],
                attempts=attempt_counts[task_id],
                output=outputs.get(task_id),
                error=errors[task_id],
            )
            for task_id in sorted(self._tasks)
        }
        return WorkflowResult(task_results=task_results, attempts=tuple(attempts))

    def _apply_dependency_skips(
        self,
        states: dict[str, TaskStatus],
        errors: dict[str, str | None],
    ) -> None:
        """Propagate dependency failures through pending downstream tasks."""

        while True:
            task_ids = self._scheduler.tasks_to_skip(states)
            if not task_ids:
                return
            for task_id in task_ids:
                failed_dependencies = [
                    dependency_id
                    for dependency_id in self._tasks[task_id].dependencies
                    if states[dependency_id]
                    in {TaskStatus.FAILED, TaskStatus.SKIPPED}
                ]
                states[task_id] = TaskStatus.SKIPPED
                errors[task_id] = (
                    "Blocked by failed dependency: " + ", ".join(failed_dependencies)
                )
