# Tutorial 06: Adding Cron Jobs / Scheduled Tasks

## When to Use Cron Jobs

- Periodic cleanup (delete expired tokens daily)
- Report generation (nightly sales summary)
- Data synchronization (sync inventory every hour)
- Retry failed operations (process failed payments every 15 min)

## Option A: APScheduler (Recommended for Python)

### Step 1: Install

```bash
pip install apscheduler
```

### Step 2: Create Scheduler Adapter

```python
# infrastructure/outgoing/apscheduler_adapter.py

from typing import Callable, List
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from rage_business_core.core_types.result import Result
from rage_business_core.interfaces.scheduler_port import ScheduledJob


class APSchedulerAdapter:
    """APScheduler implementation of SchedulerPort."""

    def __init__(self):
        self._scheduler = BackgroundScheduler()
        self._jobs = {}

    def schedule_cron(self, job_id: str, cron_expression: str, task: Callable) -> Result:
        try:
            # Parse cron expression: "minute hour day month weekday"
            parts = cron_expression.split()
            trigger = CronTrigger(
                minute=parts[0] if len(parts) > 0 else "*",
                hour=parts[1] if len(parts) > 1 else "*",
                day=parts[2] if len(parts) > 2 else "*",
                month=parts[3] if len(parts) > 3 else "*",
                day_of_week=parts[4] if len(parts) > 4 else "*",
            )
            self._scheduler.add_job(task, trigger, id=job_id, replace_existing=True)
            job = ScheduledJob(job_id=job_id, name=job_id, schedule=cron_expression)
            self._jobs[job_id] = job
            return Result.ok(job)
        except Exception as e:
            return Result.err(str(e))

    def schedule_interval(self, job_id: str, seconds: int, task: Callable) -> Result:
        try:
            trigger = IntervalTrigger(seconds=seconds)
            self._scheduler.add_job(task, trigger, id=job_id, replace_existing=True)
            job = ScheduledJob(job_id=job_id, name=job_id, schedule=f"every {seconds}s")
            self._jobs[job_id] = job
            return Result.ok(job)
        except Exception as e:
            return Result.err(str(e))

    def cancel(self, job_id: str) -> Result:
        try:
            self._scheduler.remove_job(job_id)
            self._jobs.pop(job_id, None)
            return Result.ok(True)
        except Exception as e:
            return Result.err(str(e))

    def list_jobs(self) -> Result:
        return Result.ok(list(self._jobs.values()))

    def start(self) -> Result:
        try:
            self._scheduler.start()
            return Result.ok(True)
        except Exception as e:
            return Result.err(str(e))

    def stop(self) -> Result:
        try:
            self._scheduler.shutdown()
            return Result.ok(True)
        except Exception as e:
            return Result.err(str(e))
```

### Step 3: Create Cron Incoming Adapter

```python
# infrastructure/incoming/scheduled_tasks.py

from kernel.container import get_container


def setup_scheduled_tasks(scheduler):
    """Register all scheduled tasks."""
    container = get_container()

    def process_pending_orders():
        """Run every 15 minutes."""
        use_case = container.get_process_orders_use_case()
        result = use_case.execute()
        if result.is_err():
            print(f"[CRON ERROR] process_pending_orders: {result.unwrap_err()}")

    def daily_cleanup():
        """Run at 3 AM daily."""
        use_case = container.get_cleanup_use_case()
        result = use_case.execute()
        if result.is_ok():
            print(f"[CRON] Cleanup complete: {result.unwrap()}")

    scheduler.schedule_interval("process_orders", 900, process_pending_orders)
    scheduler.schedule_cron("daily_cleanup", "0 3 * * *", daily_cleanup)
```

### Step 4: Start Scheduler

```python
# In your app startup (app.py or main.py)
from infrastructure.outgoing.apscheduler_adapter import APSchedulerAdapter
from infrastructure.incoming.scheduled_tasks import setup_scheduled_tasks

scheduler = APSchedulerAdapter()
setup_scheduled_tasks(scheduler)
scheduler.start()
```

## Option B: Celery Beat

For distributed task scheduling across multiple workers.

```bash
pip install celery redis
```

## Testing Cron Jobs

During development, use `MockScheduler` from the framework:

```python
from rage_business_core.mocks import MockScheduler

scheduler = MockScheduler()
setup_scheduled_tasks(scheduler)

# Execute all scheduled tasks immediately
scheduler.run_all()

# Or run a specific job
scheduler.run_job("process_orders")
```

## Key Points

- Cron jobs are incoming adapters (they trigger use cases)
- During testing, `MockScheduler.run_all()` executes everything immediately
- The scheduler adapter is an outgoing adapter (manages scheduling infrastructure)
- Use cases don't know they're being called by a cron job
