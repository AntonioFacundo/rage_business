"""Mock scheduler: records jobs and can execute them immediately.

Replace with: apscheduler, celery beat, cron (system), etc.
"""

from typing import Callable, Dict, List, Optional
from rage_business_core.core_types.result import Result
from rage_business_core.interfaces.scheduler_port import ScheduledJob


class MockScheduler:
    """Mock scheduler that records jobs and can execute them on demand.

    Usage:
        scheduler = MockScheduler()
        scheduler.schedule_cron("cleanup", "0 3 * * *", cleanup_task)
        scheduler.schedule_interval("heartbeat", 60, heartbeat_task)

        # Execute all scheduled tasks immediately (for testing)
        scheduler.run_all()
    """

    def __init__(self) -> None:
        self._jobs: Dict[str, tuple] = {}  # job_id -> (ScheduledJob, Callable)
        self._running = False

    def schedule_cron(self, job_id: str, cron_expression: str, task: Callable[[], None]) -> Result:
        """Schedule task with cron expression. Returns Result[ScheduledJob, str]."""
        try:
            job = ScheduledJob(job_id=job_id, name=job_id, schedule=f"cron: {cron_expression}")
            self._jobs[job_id] = (job, task)
            return Result.ok(job)
        except Exception as e:
            return Result.err(str(e))

    def schedule_interval(self, job_id: str, seconds: int, task: Callable[[], None]) -> Result:
        """Schedule repeating task. Returns Result[ScheduledJob, str]."""
        try:
            job = ScheduledJob(job_id=job_id, name=job_id, schedule=f"every {seconds}s")
            self._jobs[job_id] = (job, task)
            return Result.ok(job)
        except Exception as e:
            return Result.err(str(e))

    def schedule_once(self, job_id: str, delay_seconds: int, task: Callable[[], None]) -> Result:
        """Schedule one-time task. Returns Result[ScheduledJob, str]."""
        try:
            job = ScheduledJob(job_id=job_id, name=job_id, schedule=f"once after {delay_seconds}s")
            self._jobs[job_id] = (job, task)
            return Result.ok(job)
        except Exception as e:
            return Result.err(str(e))

    def cancel(self, job_id: str) -> Result:
        """Cancel job. Returns Result[bool, str]."""
        if job_id in self._jobs:
            del self._jobs[job_id]
            return Result.ok(True)
        return Result.err(f"Job '{job_id}' not found")

    def list_jobs(self) -> Result:
        """List all jobs. Returns Result[List[ScheduledJob], str]."""
        jobs = [job for job, _ in self._jobs.values()]
        return Result.ok(jobs)

    def start(self) -> Result:
        """Start scheduler (no-op in mock). Returns Result[bool, str]."""
        self._running = True
        return Result.ok(True)

    def stop(self) -> Result:
        """Stop scheduler (no-op in mock). Returns Result[bool, str]."""
        self._running = False
        return Result.ok(True)

    def run_all(self) -> None:
        """Execute all scheduled tasks immediately (for testing)."""
        for _, task in self._jobs.values():
            task()

    def run_job(self, job_id: str) -> Result:
        """Execute a specific job immediately (for testing). Returns Result[bool, str]."""
        if job_id not in self._jobs:
            return Result.err(f"Job '{job_id}' not found")
        _, task = self._jobs[job_id]
        task()
        return Result.ok(True)
