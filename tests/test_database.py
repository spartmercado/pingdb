"""
Unit tests for database module.
"""
import pytest
import tempfile
from pathlib import Path
from datetime import datetime, timedelta
import sqlite3

from src.database import Database
from src.database_handler import DatabaseHandler
from src.speedtest_runner import SpeedtestResult


@pytest.fixture
def temp_db():
    """Create temporary database for testing."""
    with tempfile.NamedTemporaryFile(delete=False, suffix=".db") as f:
        db_path = f.name

    db = Database(db_path)
    yield db

    # Cleanup
    Path(db_path).unlink(missing_ok=True)


@pytest.fixture
def handler(temp_db):
    """Create DatabaseHandler with temporary database."""
    return DatabaseHandler(temp_db)


@pytest.fixture
def sample_result():
    """Create a sample SpeedtestResult for testing."""
    return SpeedtestResult(
        download_mbps=100.5,
        upload_mbps=50.2,
        ping_ms=25.3,
        server_name="Test Server",
        server_country="US",
        isp="Test ISP",
        ip_address="192.168.1.1",
    )


class TestDatabase:
    """Tests for Database class."""

    def test_database_initialization(self, temp_db):
        """Test database initialization."""
        assert temp_db.db_path.exists()
        assert temp_db.table_exists("speedtest_results")

    def test_connection_context_manager(self, temp_db):
        """Test database connection context manager."""
        with temp_db.get_connection() as conn:
            assert conn is not None
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            assert len(tables) > 0

    def test_table_exists(self, temp_db):
        """Test table existence check."""
        assert temp_db.table_exists("speedtest_results")
        assert not temp_db.table_exists("nonexistent_table")

    def test_row_count_empty(self, temp_db):
        """Test row count on empty table."""
        count = temp_db.get_row_count()
        assert count == 0

    def test_row_count_with_data(self, temp_db, sample_result):
        """Test row count with data."""
        handler = DatabaseHandler(temp_db)
        handler.insert_result(sample_result)

        count = temp_db.get_row_count()
        assert count == 1


class TestDatabaseHandler:
    """Tests for DatabaseHandler class."""

    def test_insert_result(self, handler, sample_result):
        """Test inserting a speedtest result."""
        row_id = handler.insert_result(sample_result)

        assert row_id is not None
        assert row_id > 0

    def test_get_latest_result(self, handler, sample_result):
        """Test retrieving latest result."""
        handler.insert_result(sample_result)
        latest = handler.get_latest_result()

        assert latest is not None
        assert latest["download_mbps"] == 100.5
        assert latest["upload_mbps"] == 50.2

    def test_get_latest_result_empty(self, handler):
        """Test getting latest result from empty database."""
        latest = handler.get_latest_result()
        assert latest is None

    def test_get_recent_results(self, handler, sample_result):
        """Test retrieving recent results."""
        for i in range(5):
            result = SpeedtestResult(
                download_mbps=100.0 + i,
                upload_mbps=50.0 + i,
                ping_ms=25.0 + i,
            )
            handler.insert_result(result)

        recent = handler.get_recent_results(limit=3)

        assert len(recent) == 3
        assert recent[0]["download_mbps"] > recent[1]["download_mbps"]

    def test_get_results_range(self, handler):
        """Test retrieving results in date range."""
        now = datetime.now()

        for i in range(3):
            result = SpeedtestResult(
                download_mbps=100.0 + i,
                upload_mbps=50.0 + i,
                ping_ms=25.0 + i,
            )
            handler.insert_result(result)

        start = now - timedelta(minutes=5)
        end = now + timedelta(minutes=5)
        results = handler.get_results_range(start, end)

        assert len(results) == 3

    def test_get_results_last_n_hours(self, handler):
        """Test retrieving results from last N hours."""
        result = SpeedtestResult(
            download_mbps=100.0,
            upload_mbps=50.0,
            ping_ms=25.0,
        )
        handler.insert_result(result)

        recent = handler.get_results_last_n_hours(hours=24)

        assert len(recent) == 1

    def test_get_statistics(self, handler):
        """Test calculating statistics."""
        for i in range(5):
            result = SpeedtestResult(
                download_mbps=100.0 + i * 10,
                upload_mbps=50.0 + i * 5,
                ping_ms=25.0 + i,
            )
            handler.insert_result(result)

        stats = handler.get_statistics()

        assert stats["count"] == 5
        assert stats["avg_download"] is not None
        assert stats["min_download"] is not None
        assert stats["max_download"] is not None

    def test_get_statistics_last_n_days(self, handler):
        """Test statistics for last N days."""
        result = SpeedtestResult(
            download_mbps=100.0,
            upload_mbps=50.0,
            ping_ms=25.0,
        )
        handler.insert_result(result)

        stats = handler.get_statistics_last_n_days(days=1)

        assert stats["count"] == 1
        assert stats["avg_download"] == 100.0
