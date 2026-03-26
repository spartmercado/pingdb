"""
Main entry point for PingDB application.
Initializes components and runs the application.
"""
import logging
import logging.handlers
import signal
import sys
from pathlib import Path

from .config import config
from .database import Database
from .database_handler import DatabaseHandler
from .speedtest_runner import SpeedtestRunner
from .scheduler import SpeedtestScheduler
from .app import create_app


def setup_logging():
    """Configure logging for the application."""
    log_level = getattr(logging, config.LOG_LEVEL.upper(), logging.INFO)

    # Create logs directory
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    console_handler.setFormatter(console_formatter)

    # File handler (rotating)
    file_handler = logging.handlers.RotatingFileHandler(
        logs_dir / "pingdb.log",
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5,
    )
    file_handler.setLevel(log_level)
    file_formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    file_handler.setFormatter(file_formatter)

    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)

    return logging.getLogger(__name__)


logger = setup_logging()


class PingDBApp:
    """Main application class."""

    def __init__(self):
        """Initialize application components."""
        self.logger = logger
        self.db = Database(config.DB_PATH)
        self.db_handler = DatabaseHandler(self.db)
        self.speedtest_runner = SpeedtestRunner(
            server_id=config.SPEEDTEST_SERVER_ID,
            api_key=config.SPEEDTEST_API_KEY,
        )
        self.scheduler = SpeedtestScheduler(interval_minutes=config.SPEEDTEST_INTERVAL_MINUTES)
        self.flask_app = None
        self._running = False

    def speedtest_job(self):
        """Job function for scheduled speedtest runs."""
        try:
            self.logger.info("Running scheduled speedtest...")
            result = self.speedtest_runner.run()

            if result:
                row_id = self.db_handler.insert_result(result)
                self.logger.info(f"Speedtest result saved to database (ID: {row_id})")
            else:
                self.logger.warning("Speedtest failed or returned no result")

        except Exception as e:
            self.logger.error(f"Error in speedtest job: {e}", exc_info=True)

    def scheduler_listener(self, event):
        """Event listener for scheduler events."""
        # Different event types have different attributes
        if hasattr(event, 'exception') and event.exception:
            self.logger.error(f"Job failed: {event.exception}")
        else:
            self.logger.debug(f"Job event: {event.job_id if hasattr(event, 'job_id') else 'unknown'}")

    def run_speedtest_now(self):
        """Run speedtest immediately (useful for startup)."""
        self.logger.info("Running initial speedtest...")
        self.speedtest_job()

    def initialize_flask(self):
        """Initialize Flask application."""
        try:
            self.flask_app = create_app(self.db, self.db_handler)
            self.logger.info("Flask app initialized")
        except Exception as e:
            self.logger.error(f"Failed to initialize Flask app: {e}")
            raise

    def start(self, run_speedtest_on_startup: bool = True):
        """
        Start the application.

        Args:
            run_speedtest_on_startup: Whether to run speedtest immediately on startup
        """
        try:
            self._running = True
            self.logger.info("Starting PingDB application...")
            self.logger.info(f"Configuration: {config}")

            # Run initial speedtest if requested
            if run_speedtest_on_startup:
                self.run_speedtest_now()

            # Initialize Flask
            self.initialize_flask()

            # Start scheduler
            self.scheduler.add_listener(self.scheduler_listener)
            self.scheduler.start(self.speedtest_job)

            # Setup signal handlers
            signal.signal(signal.SIGINT, self._signal_handler)
            signal.signal(signal.SIGTERM, self._signal_handler)

            self.logger.info("PingDB started successfully")

            # Run Flask development server
            self.logger.info(
                f"Starting Flask server at http://{config.FLASK_HOST}:{config.FLASK_PORT}"
            )
            self.flask_app.run(
                host=config.FLASK_HOST,
                port=config.FLASK_PORT,
                debug=config.FLASK_DEBUG,
                use_reloader=False,  # Don't reload, managed by scheduler
            )

        except Exception as e:
            self.logger.error(f"Failed to start application: {e}", exc_info=True)
            self.stop()
            sys.exit(1)

    def stop(self):
        """Stop the application gracefully."""
        if not self._running:
            return

        self.logger.info("Stopping PingDB application...")
        self._running = False

        try:
            self.scheduler.stop()
            self.logger.info("PingDB stopped")
        except Exception as e:
            self.logger.error(f"Error during shutdown: {e}")

    def _signal_handler(self, sig, frame):
        """Handle system signals (SIGINT, SIGTERM)."""
        self.logger.info(f"Received signal {sig}, shutting down...")
        self.stop()
        sys.exit(0)


def main():
    """Main entry point for the application."""
    app = PingDBApp()
    try:
        app.start(run_speedtest_on_startup=True)
    except KeyboardInterrupt:
        logger.info("Received keyboard interrupt")
        app.stop()
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
