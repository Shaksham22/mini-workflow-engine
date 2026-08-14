from mini_workflow_engine import AttemptStatus, Task, TaskStatus, Workflow


def test_multiple_independent_tasks_use_deterministic_order() -> None:
    events: list[str] = []
    workflow = Workflow(
        [
            Task(id="charlie", action=lambda: events.append("charlie")),
            Task(id="alpha", action=lambda: events.append("alpha")),
            Task(id="bravo", action=lambda: events.append("bravo")),
        ]
    )

    result = workflow.run()

    assert result.succeeded is True
    assert events == ["alpha", "bravo", "charlie"]
    assert result.execution_order == ("alpha#1", "bravo#1", "charlie#1")


def test_runnable_task_waits_for_all_dependencies() -> None:
    events: list[str] = []
    workflow = Workflow(
        [
            Task(id="a", action=lambda: events.append("a")),
            Task(id="b", action=lambda: events.append("b")),
            Task(
                id="c",
                action=lambda: events.append("c"),
                dependencies=("a", "b"),
            ),
        ]
    )

    workflow.run()

    assert events == ["a", "b", "c"]


def test_dependent_task_waits_for_parent_retry_to_succeed() -> None:
    events: list[str] = []
    parent_attempts = 0

    def parent() -> str:
        nonlocal parent_attempts
        parent_attempts += 1
        events.append(f"parent#{parent_attempts}")
        if parent_attempts == 1:
            raise RuntimeError("temporary failure")
        return "ok"

    def child() -> None:
        events.append("child#1")

    result = Workflow(
        [
            Task(id="parent", action=parent, retries=1),
            Task(id="child", action=child, dependencies=("parent",)),
        ]
    ).run()

    assert events == ["parent#1", "parent#2", "child#1"]
    assert result.execution_order == ("parent#1", "parent#2", "child#1")
    assert result.for_task("parent").status is TaskStatus.SUCCEEDED
    assert result.for_task("child").status is TaskStatus.SUCCEEDED
    assert [record.status for record in result.attempts] == [
        AttemptStatus.FAILED,
        AttemptStatus.SUCCEEDED,
        AttemptStatus.SUCCEEDED,
    ]
