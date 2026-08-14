"""Dependency graph validation."""

from __future__ import annotations

from collections.abc import Mapping

from .exceptions import DependencyCycleError, UnknownDependencyError
from .models import Task


def validate_dependencies(tasks: Mapping[str, Task]) -> None:
    """Validate that all dependency references point at registered tasks."""

    known_ids = set(tasks)
    for task in tasks.values():
        for dependency_id in task.dependencies:
            if dependency_id not in known_ids:
                raise UnknownDependencyError(
                    f"Task {task.id!r} depends on unknown task {dependency_id!r}"
                )


def validate_acyclic(tasks: Mapping[str, Task]) -> None:
    """Raise when the dependency graph contains a cycle."""

    visiting: set[str] = set()
    visited: set[str] = set()
    path: list[str] = []

    def visit(task_id: str) -> None:
        if task_id in visited:
            return
        if task_id in visiting:
            cycle_start = path.index(task_id)
            cycle = path[cycle_start:] + [task_id]
            raise DependencyCycleError(
                "Dependency cycle detected: " + " -> ".join(cycle)
            )

        visiting.add(task_id)
        path.append(task_id)
        for dependency_id in tasks[task_id].dependencies:
            visit(dependency_id)
        path.pop()
        visiting.remove(task_id)
        visited.add(task_id)

    for task_id in sorted(tasks):
        visit(task_id)


def validate_workflow(tasks: Mapping[str, Task]) -> None:
    """Run all dependency graph validation checks."""

    validate_dependencies(tasks)
    validate_acyclic(tasks)
