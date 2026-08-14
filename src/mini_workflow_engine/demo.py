"""Small runnable demonstration of a successful workflow."""

from __future__ import annotations

from .models import Task
from .workflow import Workflow


def main() -> None:
    events: list[str] = []

    def prepare() -> str:
        events.append("prepare")
        print("prepare: loading input")
        return "input-ready"

    def transform() -> str:
        events.append("transform")
        print("transform: processing input")
        return "transformed"

    def publish() -> str:
        events.append("publish")
        print("publish: writing output")
        return "published"

    workflow = Workflow(
        [
            Task(id="prepare", action=prepare),
            Task(id="transform", action=transform, dependencies=("prepare",)),
            Task(id="publish", action=publish, dependencies=("transform",)),
        ]
    )

    result = workflow.run()
    print()
    print(f"Workflow succeeded: {result.succeeded}")
    print(f"Execution order: {' -> '.join(events)}")
    for task_id, task_result in result.task_results.items():
        print(
            f"{task_id}: status={task_result.status.value}, "
            f"attempts={task_result.attempts}"
        )


if __name__ == "__main__":
    main()
