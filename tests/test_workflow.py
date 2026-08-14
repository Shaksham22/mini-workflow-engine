from mini_workflow_engine import Task, TaskStatus, Workflow, WorkflowResult


def test_simple_successful_workflow_returns_structured_result() -> None:
    workflow = Workflow()
    workflow.add_task(Task(id="hello", action=lambda: "world"))

    result = workflow.run()

    assert isinstance(result, WorkflowResult)
    assert result.succeeded is True
    assert result.for_task("hello").status is TaskStatus.SUCCEEDED
    assert result.for_task("hello").output == "world"
    assert result.execution_order == ("hello#1",)


def test_dependency_ordering() -> None:
    events: list[str] = []
    workflow = Workflow(
        [
            Task(id="package", action=lambda: events.append("package"), dependencies=("build",)),
            Task(id="build", action=lambda: events.append("build"), dependencies=("fetch",)),
            Task(id="fetch", action=lambda: events.append("fetch")),
        ]
    )

    result = workflow.run()

    assert result.succeeded is True
    assert events == ["fetch", "build", "package"]


def test_workflow_iteration_is_sorted_by_task_id() -> None:
    workflow = Workflow(
        [
            Task(id="zeta", action=lambda: None),
            Task(id="alpha", action=lambda: None),
        ]
    )

    assert [task.id for task in workflow] == ["alpha", "zeta"]
    assert len(workflow) == 2
