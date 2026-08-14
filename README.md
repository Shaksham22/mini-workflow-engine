# mini-workflow-engine

`mini-workflow-engine` is a small dependency-aware workflow execution library for Python. It provides a compact API for defining tasks, expressing dependencies, retrying transient failures, and inspecting a structured record of what happened during a run.

The project is intentionally synchronous and local. It is aimed at small automation jobs, build-style pipelines, and applications that need predictable dependency ordering without introducing a distributed task system.

## Features

- Unique task IDs and explicit task dependencies
- Dependency validation before execution
- Dependency-cycle detection
- Configurable retry counts per task
- Per-attempt execution records
- Succeeded, failed, and skipped terminal task states
- Deterministic ordering when multiple tasks are runnable
- Structured `WorkflowResult` and `TaskResult` objects
- Standard-library runtime with `pytest` used for tests

## Requirements

- Python 3.12 or newer
- [`uv`](https://docs.astral.sh/uv/)

## Installation

Clone the repository and synchronize the project environment:

```bash
git clone https://github.com/YOUR_USERNAME/mini-workflow-engine.git
cd mini-workflow-engine
uv sync
```

## Basic usage

```python
from mini_workflow_engine import Task, Workflow


def fetch_data() -> str:
    return "raw-data"


def transform_data() -> str:
    return "transformed-data"


workflow = Workflow()
workflow.add_task(Task(id="fetch", action=fetch_data, retries=1))
workflow.add_task(
    Task(
        id="transform",
        action=transform_data,
        dependencies=("fetch",),
    )
)

result = workflow.run()

print(result.succeeded)
print(result.execution_order)
print(result.for_task("transform").status)
```

Task actions are zero-argument callables. Their return values are stored on the corresponding `TaskResult.output` value.

## Dependencies

A task can depend on one or more other task IDs:

```python
Task(
    id="package",
    action=package_artifact,
    dependencies=("compile", "assets"),
)
```

The workflow validates dependency references before it begins. Unknown task IDs raise `UnknownDependencyError`, while dependency cycles raise `DependencyCycleError`.

If a dependency fails permanently, downstream tasks that can no longer run are reported with the `skipped` status rather than being executed.

## Retries

`retries` specifies how many additional attempts are allowed after the first failure:

```python
Task(
    id="unstable-step",
    action=unstable_step,
    retries=2,
)
```

With `retries=2`, the task can be invoked up to three times. Every invocation is captured as an `AttemptRecord` in the workflow result.

## Result reporting

`Workflow.run()` returns a `WorkflowResult` containing:

- `task_results`: final result for every task
- `attempts`: ordered records for every actual invocation
- `succeeded`: whether every task succeeded
- `execution_order`: convenience view such as `("fetch#1", "transform#1")`

A task result includes its final status, attempt count, output, and most recent error text when applicable.

## Demo

Run the bundled successful workflow:

```bash
uv run python -m mini_workflow_engine.demo
```

The demo prints each task as it runs followed by final task statuses and the observed execution order.

## Tests

Run the complete test suite with:

```bash
uv run python -m pytest -v
```

The tests cover workflow validation, scheduling order, retry handling, permanent failures, downstream skips, and structured results.

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for local setup and testing instructions. Bug fixes should include regression coverage that demonstrates the reported behavior and protects against recurrence.

## License

This project is available under the MIT License. See [LICENSE](LICENSE).
