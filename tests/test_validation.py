import pytest

from mini_workflow_engine import (
    DependencyCycleError,
    DuplicateTaskError,
    Task,
    UnknownDependencyError,
    Workflow,
)


def test_unknown_dependency_is_rejected() -> None:
    workflow = Workflow(
        [Task(id="build", action=lambda: None, dependencies=("missing",))]
    )

    with pytest.raises(UnknownDependencyError, match="missing"):
        workflow.validate()


def test_duplicate_task_ids_are_rejected() -> None:
    workflow = Workflow([Task(id="same", action=lambda: None)])

    with pytest.raises(DuplicateTaskError, match="same"):
        workflow.add_task(Task(id="same", action=lambda: None))


def test_dependency_cycle_is_rejected() -> None:
    workflow = Workflow(
        [
            Task(id="a", action=lambda: None, dependencies=("c",)),
            Task(id="b", action=lambda: None, dependencies=("a",)),
            Task(id="c", action=lambda: None, dependencies=("b",)),
        ]
    )

    with pytest.raises(DependencyCycleError, match="Dependency cycle detected"):
        workflow.run()


def test_self_dependency_is_a_cycle() -> None:
    workflow = Workflow(
        [Task(id="self", action=lambda: None, dependencies=("self",))]
    )

    with pytest.raises(DependencyCycleError, match="self -> self"):
        workflow.validate()


def test_task_rejects_negative_retries() -> None:
    with pytest.raises(ValueError, match="zero or greater"):
        Task(id="bad", action=lambda: None, retries=-1)
