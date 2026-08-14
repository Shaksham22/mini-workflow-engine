"""Exceptions raised by mini-workflow-engine."""


class WorkflowError(Exception):
    """Base class for workflow configuration and execution errors."""


class DuplicateTaskError(WorkflowError):
    """Raised when two tasks use the same task ID."""


class UnknownDependencyError(WorkflowError):
    """Raised when a task references a dependency that is not registered."""


class DependencyCycleError(WorkflowError):
    """Raised when the dependency graph contains a cycle."""
