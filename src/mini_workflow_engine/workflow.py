"""Public workflow definition API."""

from __future__ import annotations

from collections.abc import Iterable, Iterator

from .exceptions import DuplicateTaskError
from .executor import Executor
from .models import Task, WorkflowResult
from .validation import validate_workflow


class Workflow:
    """Mutable workflow definition that can be validated and executed."""

    def __init__(self, tasks: Iterable[Task] | None = None) -> None:
        self._tasks: dict[str, Task] = {}
        if tasks is not None:
            for task in tasks:
                self.add_task(task)

    def add_task(self, task: Task) -> Workflow:
        """Register a task and return ``self`` for convenient chaining."""

        if task.id in self._tasks:
            raise DuplicateTaskError(f"Task id {task.id!r} is already registered")
        self._tasks[task.id] = task
        return self

    def validate(self) -> None:
        """Validate dependency references and graph structure."""

        validate_workflow(self._tasks)

    def run(self) -> WorkflowResult:
        """Validate and execute all registered tasks."""

        self.validate()
        return Executor(self._tasks).run()

    def __len__(self) -> int:
        return len(self._tasks)

    def __iter__(self) -> Iterator[Task]:
        for task_id in sorted(self._tasks):
            yield self._tasks[task_id]
