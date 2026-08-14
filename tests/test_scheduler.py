from mini_workflow_engine import Task, Workflow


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
