"""
Integration tests for PingDB application.
Tests end-to-end workflows including speedtest runs, database persistence, and API.
"""
import pytest
import tempfile
import json
from pathlib import Path
from unittest.mock import patch, MagicMock

from src.database import Database
from src.database_handler import DatabaseHandler
from src.speedtest_runner import SpeedtestRunner, SpeedtestResult
from src.app import create_app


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
def app(temp_db):
    """Create Flask app for testing."""
    handler = DatabaseHandler(temp_db)
    app = create_app(temp_db, handler)
    app.config["TESTING"] = True
    return app


@pytest.fixture
def client(app):
    """Create Flask test client."""
    return app.test_client()


class TestSpeedtestIntegration:
    """Integration tests for speedtest workflow."""

    @patch("subprocess.run")
    def test_speedtest_to_database(self, mock_run, temp_db):
        """Test complete workflow: run speedtest → save to database."""
        # Mock speedtest CLI output
        mock_run.return_value = MagicMock(
            returncode=0, stdout="150.50,75.20,18.45\n", stderr=""
        )

        # Run speedtest
        runner = SpeedtestRunner()
        result = runner.run()

        # Verify result
        assert result is not None
        assert result.download_mbps == 150.50

        # Save to database
        handler = DatabaseHandler(temp_db)
        row_id = handler.insert_result(result)

        # Verify saved
        assert row_id is not None
        latest = handler.get_latest_result()
        assert latest["download_mbps"] == 150.50


class TestAPIIntegration:
    """Integration tests for Flask API endpoints."""

    def test_api_latest(self, client, app):
        """Test /api/latest endpoint."""
        # Add some test data
        handler = app.db_handler
        for i in range(5):
            result = SpeedtestResult(
                download_mbps=100.0 + i * 10,
                upload_mbps=50.0 + i * 5,
                ping_ms=20.0 + i,
            )
            handler.insert_result(result)

        # Call API
        response = client.get("/api/latest?limit=3")

        # Verify response
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["success"]
        assert data["count"] == 3
        assert len(data["data"]) == 3

    def test_api_stats(self, client, app):
        """Test /api/stats endpoint."""
        handler = app.db_handler

        # Add test data
        for i in range(10):
            result = SpeedtestResult(
                download_mbps=100.0 + i * 5,
                upload_mbps=50.0 + i * 2,
                ping_ms=20.0 + i * 0.5,
            )
            handler.insert_result(result)

        # Call API
        response = client.get("/api/stats?days=7")

        # Verify response
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["success"]
        assert data["statistics"]["count"] == 10
        assert "avg_download" in data["statistics"]["download"]
        assert "min_download" in data["statistics"]["download"]
        assert "max_download" in data["statistics"]["download"]

    def test_api_history(self, client, app):
        """Test /api/history endpoint."""
        handler = app.db_handler

        # Add test data
        for i in range(5):
            result = SpeedtestResult(
                download_mbps=100.0 + i,
                upload_mbps=50.0 + i,
                ping_ms=20.0 + i,
            )
            handler.insert_result(result)

        # Call API
        response = client.get("/api/history?days=1")

        # Verify response
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["success"]
        assert data["count"] == 5

    def test_api_status(self, client, app):
        """Test /api/status endpoint."""
        handler = app.db_handler

        # Add a result
        result = SpeedtestResult(
            download_mbps=100.0,
            upload_mbps=50.0,
            ping_ms=20.0,
        )
        handler.insert_result(result)

        # Call API
        response = client.get("/api/status")

        # Verify response
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["success"]
        assert data["database"]["total_results"] == 1
        assert data["latest_result"] is not None

    def test_api_error_handling(self, client, app):
        """Test API error handling."""
        # Request non-existent endpoint
        response = client.get("/api/nonexistent")

        assert response.status_code == 404
        data = json.loads(response.data)
        assert not data["success"]


class TestDashboard:
    """Tests for dashboard HTML and static assets."""

    def test_dashboard_page_loads(self, client):
        """Test that dashboard index page loads."""
        response = client.get("/")

        assert response.status_code == 200
        assert b"PingDB" in response.data
        assert b"Speedtest" in response.data


class TestDataPersistence:
    """Tests for data persistence across multiple runs."""

    def test_multiple_speedtest_runs(self, temp_db):
        """Test multiple speedtest results are all persisted."""
        handler = DatabaseHandler(temp_db)

        # Simulate 5 speedtest runs
        for i in range(5):
            result = SpeedtestResult(
                download_mbps=100.0 + i * 10,
                upload_mbps=50.0 + i * 5,
                ping_ms=20.0 + i,
                server_name=f"Server {i}",
            )
            row_id = handler.insert_result(result)
            assert row_id is not None

        # Verify all records exist
        recent = handler.get_recent_results(limit=10)
        assert len(recent) == 5

        # Verify database row count
        count = temp_db.get_row_count()
        assert count == 5

    def test_statistics_accuracy(self, temp_db):
        """Test that statistics calculations are accurate."""
        handler = DatabaseHandler(temp_db)

        # Add known values
        known_downloads = [100.0, 110.0, 90.0, 120.0, 80.0]
        for download in known_downloads:
            result = SpeedtestResult(
                download_mbps=download,
                upload_mbps=50.0,
                ping_ms=20.0,
            )
            handler.insert_result(result)

        # Calculate statistics
        stats = handler.get_statistics()

        assert stats["count"] == 5
        assert stats["avg_download"] == sum(known_downloads) / len(known_downloads)
        assert stats["min_download"] == min(known_downloads)
        assert stats["max_download"] == max(known_downloads)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
