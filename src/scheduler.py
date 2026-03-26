"""
Scheduler for running speedtest at regular intervals using APScheduler.
Handles job scheduling, execution, and error recovery.
"""
import logging
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

logger = logging.getLogger(__name__)


class SpeedtestScheduler:
    """Manages background scheduler for speedtest jobs."""

    def __init__(self, interval_minutes: int = 60):
        """
        Initialize scheduler.

        Args:
            interval_minutes: Number of minutes between speedtest runs
        """
        self.interval_minutes = interval_minutes
        self.scheduler = BackgroundScheduler()
        self.job = None

    def start(self, job_func, *args):
        """
        Start the scheduler with a job function.

        Args:
            job_func: Callable to run at scheduled intervals
            *args: Arguments to pass to job function
        """
        try:
            if self.scheduler.running:
                logger.warning("Scheduler already running")
                return

            # Add job with interval trigger
            self.job = self.scheduler.add_job(
                func=job_func,
                trigger=IntervalTrigger(minutes=self.interval_minutes),
                args=args,
                id="speedtest_job",
                name="Speedtest Runner",
                misfire_grace_time=60,  # Grace period for missed jobs
                coalesce=True,  # Combine multiple missed runs into one
                max_instances=1,  # Only one instance at a time
            )

            self.scheduler.start()
            logger.info(
                f"Scheduler started with interval {self.interval_minutes} minutes"
            )

        except Exception as e:
            logger.error(f"Failed to start scheduler: {e}")
            raise

    def stop(self):
        """Stop the scheduler gracefully."""
        try:
            if self.scheduler.running:
                self.scheduler.shutdown(wait=True)
                logger.info("Scheduler stopped")
        except Exception as e:
            logger.error(f"Error stopping scheduler: {e}")

    def add_listener(self, callback):
        """
        Add event listener to scheduler.

        Args:
            callback: Function to call on scheduler events
        """
        try:
            self.scheduler.add_listener(callback)
        except Exception as e:
            logger.error(f"Failed to add listener: {e}")

    def get_next_run_time(self):
        """
        Get the next scheduled run time.

        Returns:
            datetime or None if job not scheduled
        """
        if self.job:
            return self.job.next_run_time
        return None

    def get_job_stats(self):
        """
        Get statistics about the scheduled job.

        Returns:
            Dictionary with job information
        """
        if self.job:
            return {
                "name": self.job.name,
                "id": self.job.id,
                "trigger": str(self.job.trigger),
                "next_run_time": self.job.next_run_time,
                "last_run_time": getattr(self.job, "last_run_time", None),
            }
        return {}

    def reschedule(self, interval_minutes: int):
        """
        Reschedule the job with a new interval.

        Args:
            interval_minutes: New interval in minutes
        """
        try:
            if self.job:
                self.job.reschedule(trigger=IntervalTrigger(minutes=interval_minutes))
                self.interval_minutes = interval_minutes
                logger.info(f"Job rescheduled with interval {interval_minutes} minutes")
        except Exception as e:
            logger.error(f"Failed to reschedule job: {e}")
