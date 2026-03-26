"""
Database initialization and schema management.
Handles SQLite database connection and table creation.
"""
import sqlite3
from pathlib import Path
from contextlib import contextmanager
import logging

logger = logging.getLogger(__name__)


class Database:
    """Manages SQLite database connection and schema."""

    # SQL schema for speedtest results table
    SCHEMA = """
    CREATE TABLE IF NOT EXISTS speedtest_results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL,
        download_mbps REAL NOT NULL,
        upload_mbps REAL NOT NULL,
        ping_ms REAL NOT NULL,
        server_name TEXT,
        server_country TEXT,
        isp TEXT,
        ip_address TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    CREATE INDEX IF NOT EXISTS idx_timestamp 
        ON speedtest_results(timestamp DESC);
    
    CREATE INDEX IF NOT EXISTS idx_created_at 
        ON speedtest_results(created_at DESC);
    """

    def __init__(self, db_path: str):
        """
        Initialize database with path.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _init_schema(self):
        """Initialize database schema on first run."""
        try:
            with self.get_connection() as conn:
                conn.executescript(self.SCHEMA)
                conn.commit()
            logger.info(f"Database initialized at {self.db_path}")
        except sqlite3.Error as e:
            logger.error(f"Failed to initialize database: {e}")
            raise

    @contextmanager
    def get_connection(self):
        """
        Context manager for database connections.

        Yields:
            sqlite3.Connection: Database connection

        Example:
            with db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM speedtest_results")
        """
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        try:
            yield conn
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            conn.rollback()
            raise
        finally:
            conn.close()

    def table_exists(self, table_name: str = "speedtest_results") -> bool:
        """
        Check if a table exists in the database.

        Args:
            table_name: Name of table to check

        Returns:
            bool: True if table exists, False otherwise
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
                    (table_name,),
                )
                return cursor.fetchone() is not None
        except sqlite3.Error as e:
            logger.error(f"Error checking table existence: {e}")
            return False

    def get_row_count(self, table_name: str = "speedtest_results") -> int:
        """
        Get total number of rows in a table.

        Args:
            table_name: Name of table to count

        Returns:
            int: Number of rows
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(f"SELECT COUNT(*) as count FROM {table_name}")
                row = cursor.fetchone()
                return row["count"] if row else 0
        except sqlite3.Error as e:
            logger.error(f"Error counting rows: {e}")
            return 0
