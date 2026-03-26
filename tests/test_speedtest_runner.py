"""
Unit tests for speedtest_runner module.
"""
import pytest
from unittest.mock import patch, MagicMock
from src.speedtest_runner import SpeedtestRunner, SpeedtestResult


class TestSpeedtestResult:
    """Tests for SpeedtestResult dataclass."""

    def test_speedtest_result_creation(self):
        """Test creating SpeedtestResult instance."""
        result = SpeedtestResult(
            download_mbps=100.5,
            upload_mbps=50.2,
            ping_ms=25.3,
            server_name="Test Server",
            isp="Test ISP",
        )

        assert result.download_mbps == 100.5
        assert result.upload_mbps == 50.2
        assert result.ping_ms == 25.3
        assert result.server_name == "Test Server"

    def test_speedtest_result_to_dict(self):
        """Test converting SpeedtestResult to dictionary."""
        result = SpeedtestResult(
            download_mbps=100.5,
            upload_mbps=50.2,
            ping_ms=25.3,
            server_name="Test Server",
        )

        result_dict = result.to_dict()

        assert result_dict["download_mbps"] == 100.5
        assert result_dict["upload_mbps"] == 50.2
        assert result_dict["ping_ms"] == 25.3
        assert result_dict["server_name"] == "Test Server"


class TestSpeedtestRunner:
    """Tests for SpeedtestRunner class."""

    def test_runner_initialization(self):
        """Test initializing SpeedtestRunner."""
        runner = SpeedtestRunner(server_id="1234", api_key="test-key")

        assert runner.server_id == "1234"
        assert runner.api_key == "test-key"

    def test_parse_result_valid_output(self):
        """Test parsing valid speedtest output."""
        output = "100.50,50.25,25.10"

        result = SpeedtestRunner._parse_result(output)

        assert result is not None
        assert result.download_mbps == 100.50
        assert result.upload_mbps == 50.25
        assert result.ping_ms == 25.10

    def test_parse_result_with_newline(self):
        """Test parsing speedtest output with trailing newline."""
        output = "100.50,50.25,25.10\n"

        result = SpeedtestRunner._parse_result(output)

        assert result is not None
        assert result.download_mbps == 100.50

    def test_parse_result_invalid_format(self):
        """Test parsing invalid speedtest output."""
        output = "invalid,data"

        result = SpeedtestRunner._parse_result(output)

        assert result is None

    def test_parse_result_empty_output(self):
        """Test parsing empty speedtest output."""
        output = ""

        result = SpeedtestRunner._parse_result(output)

        assert result is None

    @patch("subprocess.run")
    def test_run_success(self, mock_run):
        """Test successful speedtest run."""
        mock_run.return_value = MagicMock(
            returncode=0, stdout="100.50,50.25,25.10\n", stderr=""
        )

        runner = SpeedtestRunner()
        result = runner.run(timeout=60)

        assert result is not None
        assert result.download_mbps == 100.50
        assert result.upload_mbps == 50.25
        mock_run.assert_called_once()

    @patch("subprocess.run")
    def test_run_failure(self, mock_run):
        """Test failed speedtest run."""
        mock_run.return_value = MagicMock(
            returncode=1, stdout="", stderr="Connection error"
        )

        runner = SpeedtestRunner()
        result = runner.run(timeout=60)

        assert result is None

    @patch("subprocess.run")
    def test_run_timeout(self, mock_run):
        """Test speedtest timeout."""
        import subprocess

        mock_run.side_effect = subprocess.TimeoutExpired("speedtest-cli", 60)

        runner = SpeedtestRunner()
        result = runner.run(timeout=60)

        assert result is None

    @patch("subprocess.run")
    def test_run_not_found(self, mock_run):
        """Test speedtest-cli not found."""
        mock_run.side_effect = FileNotFoundError()

        runner = SpeedtestRunner()
        result = runner.run(timeout=60)

        assert result is None
