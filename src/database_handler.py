"""
Database handler for CRUD operations on speedtest results.
Provides methods to insert, retrieve, and query speedtest data.
"""
import logging
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any

from .database import Database
from .speedtest_runner import SpeedtestResult

logger = logging.getLogger(__name__)


class DatabaseHandler:
    """Handles CRUD operations for speedtest results."""

    def __init__(self, db: Database):
        """
        Initialize handler with database instance.

        Args:
            db: Database instance
        """
        self.db = db

    def insert_result(self, result: SpeedtestResult) -> Optional[int]:
        """
        Insert a speedtest result into the database.

        Args:
            result: SpeedtestResult to insert

        Returns:
            Row ID if successful, None if failed
        """
        try:
            data = result.to_dict()
            placeholders = ", ".join(["?"] * len(data))
            columns = ", ".join(data.keys())

            query = f"""
                INSERT INTO speedtest_results ({columns})
                VALUES ({placeholders})
            """

            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, tuple(data.values()))
                conn.commit()
                row_id = cursor.lastrowid
                logger.info(f"Inserted speedtest result with ID {row_id}")
                return row_id

        except Exception as e:
            logger.error(f"Failed to insert speedtest result: {e}")
            return None

    def get_latest_result(self) -> Optional[Dict[str, Any]]:
        """
        Get the most recent speedtest result.

        Returns:
            Dictionary with result data or None if no results
        """
        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    SELECT * FROM speedtest_results
                    ORDER BY timestamp DESC
                    LIMIT 1
                    """
                )
                row = cursor.fetchone()
                return dict(row) if row else None
        except Exception as e:
            logger.error(f"Failed to get latest result: {e}")
            return None

    def get_recent_results(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get the most recent N speedtest results.

        Args:
            limit: Number of results to retrieve

        Returns:
            List of dictionaries with result data
        """
        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    SELECT * FROM speedtest_results
                    ORDER BY timestamp DESC
                    LIMIT ?
                    """,
                    (limit,),
                )
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Failed to get recent results: {e}")
            return []

    def get_results_range(
        self, start_date: datetime, end_date: Optional[datetime] = None
    ) -> List[Dict[str, Any]]:
        """
        Get speedtest results within a date range.

        Args:
            start_date: Start date for range
            end_date: End date for range (default: now)

        Returns:
            List of dictionaries with result data
        """
        if end_date is None:
            end_date = datetime.now()

        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    SELECT * FROM speedtest_results
                    WHERE timestamp BETWEEN ? AND ?
                    ORDER BY timestamp DESC
                    """,
                    (start_date.isoformat(), end_date.isoformat()),
                )
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Failed to get results in date range: {e}")
            return []

    def get_results_last_n_hours(self, hours: int = 24) -> List[Dict[str, Any]]:
        """
        Get speedtest results from the last N hours.

        Args:
            hours: Number of hours to look back

        Returns:
            List of dictionaries with result data
        """
        start_date = datetime.now() - timedelta(hours=hours)
        return self.get_results_range(start_date)

    def get_results_last_n_days(self, days: int = 7) -> List[Dict[str, Any]]:
        """
        Get speedtest results from the last N days.

        Args:
            days: Number of days to look back

        Returns:
            List of dictionaries with result data
        """
        return self.get_results_last_n_hours(hours=days * 24)

    def get_statistics(
        self, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Calculate statistics for speedtest results.

        Args:
            start_date: Optional start date for filtering
            end_date: Optional end date for filtering

        Returns:
            Dictionary with statistics (avg, min, max, etc.)
        """
        try:
            # Build query based on date range
            where_clause = ""
            params = []

            if start_date and end_date:
                where_clause = "WHERE timestamp BETWEEN ? AND ?"
                params = [start_date.isoformat(), end_date.isoformat()]
            elif start_date:
                where_clause = "WHERE timestamp >= ?"
                params = [start_date.isoformat()]

            query = f"""
                SELECT
                    COUNT(*) as count,
                    AVG(download_mbps) as avg_download,
                    MIN(download_mbps) as min_download,
                    MAX(download_mbps) as max_download,
                    AVG(upload_mbps) as avg_upload,
                    MIN(upload_mbps) as min_upload,
                    MAX(upload_mbps) as max_upload,
                    AVG(ping_ms) as avg_ping,
                    MIN(ping_ms) as min_ping,
                    MAX(ping_ms) as max_ping
                FROM speedtest_results
                {where_clause}
            """

            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                row = cursor.fetchone()
                return dict(row) if row else {}

        except Exception as e:
            logger.error(f"Failed to calculate statistics: {e}")
            return {}

    def get_statistics_last_n_days(self, days: int = 7) -> Dict[str, Any]:
        """
        Get statistics for results from the last N days.

        Args:
            days: Number of days to look back

        Returns:
            Dictionary with statistics
        """
        start_date = datetime.now() - timedelta(days=days)
        return self.get_statistics(start_date=start_date)
