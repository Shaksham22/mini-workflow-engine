from mini_workflow_engine import Task, Workflow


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
