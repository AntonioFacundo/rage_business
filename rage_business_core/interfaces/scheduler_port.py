"""Scheduler/cron port. No implementation."""

from typing import Protocol, Optional, Callable, Any, Dict, List
from dataclasses import dataclass
from rage_business_core.core_types.result import Result


@dataclass(frozen=True)
class ScheduledJob:
    """Represents a scheduled job."""

    job_id: str
    name: str
    schedule: str  # cron expression or interval description
    enabled: bool = True
    last_run: Optional[str] = None
    next_run: Optional[str] = None


class SchedulerPort(Protocol):
    """Contract for task scheduling. Implementations in platform/outgoing.

    Required methods:
        - schedule_cron(job_id, cron_expression, task) -> Result[ScheduledJob, str]
        - schedule_interval(job_id, seconds, task) -> Result[ScheduledJob, str]
        - schedule_once(job_id, delay_seconds, task) -> Result[ScheduledJob, str]
        - cancel(job_id) -> Result[bool, str]
        - list_jobs() -> Result[List[ScheduledJob], str]
        - start() -> Result[bool, str]
        - stop() -> Result[bool, str]
    """

    def schedule_cron(self, job_id: str, cron_expression: str, task: Callable[[], None]) -> Result[ScheduledJob, str]:
        """Schedule a task with cron expression (e.g. '0 6 * * *' for 6 AM daily)."""
        raise NotImplementedError(f"{type(self).__name__} must implement schedule_cron(job_id, cron, task)")

    def schedule_interval(self, job_id: str, seconds: int, task: Callable[[], None]) -> Result[ScheduledJob, str]:
        """Schedule a task to repeat every N seconds."""
        raise NotImplementedError(f"{type(self).__name__} must implement schedule_interval(job_id, seconds, task)")

    def schedule_once(self, job_id: str, delay_seconds: int, task: Callable[[], None]) -> Result[ScheduledJob, str]:
        """Schedule a one-time task after delay."""
        raise NotImplementedError(f"{type(self).__name__} must implement schedule_once(job_id, delay, task)")

    def cancel(self, job_id: str) -> Result[bool, str]:
        """Cancel a scheduled job."""
        raise NotImplementedError(f"{type(self).__name__} must implement cancel(job_id)")

    def list_jobs(self) -> Result[List[ScheduledJob], str]:
        """List all scheduled jobs."""
        raise NotImplementedError(f"{type(self).__name__} must implement list_jobs()")

    def start(self) -> Result[bool, str]:
        """Start the scheduler."""
        raise NotImplementedError(f"{type(self).__name__} must implement start()")

    def stop(self) -> Result[bool, str]:
        """Stop the scheduler."""
        raise NotImplementedError(f"{type(self).__name__} must implement stop()")
