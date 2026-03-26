"""
Speedtest CLI wrapper with error handling and result parsing.
Handles running speedtest and extracting relevant metrics.
"""
import subprocess
import logging
import re
import sys
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class SpeedtestResult:
    """Data class representing a speedtest result."""

    download_mbps: float
    upload_mbps: float
    ping_ms: float
    server_name: Optional[str] = None
    server_country: Optional[str] = None
    isp: Optional[str] = None
    ip_address: Optional[str] = None

    def to_dict(self):
        """Convert to dictionary for database insertion."""
        return {
            "download_mbps": self.download_mbps,
            "upload_mbps": self.upload_mbps,
            "ping_ms": self.ping_ms,
            "server_name": self.server_name,
            "server_country": self.server_country,
            "isp": self.isp,
            "ip_address": self.ip_address,
        }


class SpeedtestRunner:
    """Wrapper around speedtest-cli for running and parsing speedtest results."""

    def __init__(self, server_id: str = "", api_key: str = ""):
        """
        Initialize speedtest runner.

        Args:
            server_id: Optional speedtest server ID to use
            api_key: Optional speedtest API key
        """
        self.server_id = server_id
        self.api_key = api_key

    def run(self, timeout: int = 300) -> Optional[SpeedtestResult]:
        """
        Run speedtest and return results.

        Args:
            timeout: Timeout in seconds for speedtest CLI

        Returns:
            SpeedtestResult if successful, None if failed
        """
        try:
            logger.info("Starting speedtest...")
            cmd = [sys.executable, "-m", "speedtest", "--simple", "--timeout", str(timeout)]

            if self.server_id:
                cmd.extend(["--server", self.server_id])

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout + 10,  # Add buffer for CLI overhead
            )

            if result.returncode != 0:
                logger.error(f"Speedtest failed with code {result.returncode}")
                logger.error(f"stderr: {result.stderr}")
                return None

            return self._parse_result(result.stdout)

        except subprocess.TimeoutExpired:
            logger.error(f"Speedtest timed out after {timeout} seconds")
            return None
        except FileNotFoundError:
            logger.error(
                "speedtest-cli not found. Install with: pip install speedtest-cli"
            )
            return None
        except Exception as e:
            logger.error(f"Unexpected error during speedtest: {e}")
            return None

    @staticmethod
    def _parse_result(output: str) -> Optional[SpeedtestResult]:
        """
        Parse speedtest-cli output in various formats.

        Handles both:
        - CSV format: 123.45,67.89,12.34
        - Text format with labels: "Download: 123.45 Mbit/s" etc.

        Args:
            output: Output from speedtest-cli --simple or similar

        Returns:
            SpeedtestResult if parsing successful, None otherwise
        """
        try:
            lines = output.strip().split("\n")
            if not lines:
                logger.error("Empty speedtest output")
                return None

            download = None
            upload = None
            ping = None

            # Try to parse as CSV format first (old format)
            for line in lines:
                result_line = line.strip()
                if not result_line or result_line.startswith("Speedtest"):
                    continue

                # Try CSV format: 123.45,67.89,12.34
                if "," in result_line and not any(
                    c in result_line for c in ["Download", "Upload", "Ping"]
                ):
                    values = result_line.split(",")
                    if len(values) >= 3:
                        try:
                            download = float(values[0])
                            upload = float(values[1])
                            ping = float(values[2])
                            break
                        except ValueError:
                            pass

                # Try text format: "Download: 123.45 Mbit/s", "Upload: 67.89 Mbit/s", "Ping: 12.34 ms"
                if "Download:" in result_line:
                    try:
                        download = float(result_line.split(":")[-1].split()[0])
                    except (ValueError, IndexError):
                        pass
                elif "Upload:" in result_line:
                    try:
                        upload = float(result_line.split(":")[-1].split()[0])
                    except (ValueError, IndexError):
                        pass
                elif "Ping:" in result_line:
                    try:
                        ping = float(result_line.split(":")[-1].split()[0])
                    except (ValueError, IndexError):
                        pass

            # Validate we got all three values
            if download is None or upload is None or ping is None:
                logger.error(f"Could not parse all values from speedtest output")
                logger.debug(f"Output was: {output}")
                return None

            logger.info(
                f"Speedtest results - Download: {download:.2f} Mbps, "
                f"Upload: {upload:.2f} Mbps, Ping: {ping:.2f} ms"
            )

            return SpeedtestResult(
                download_mbps=download,
                upload_mbps=upload,
                ping_ms=ping,
                server_name="Unknown",
                server_country="Unknown",
                isp="Unknown",
                ip_address="Unknown",
            )

        except Exception as e:
            logger.error(f"Failed to parse speedtest output: {e}")
            logger.debug(f"Output was: {output}")
            return None

    def run_with_details(self, timeout: int = 300) -> Optional[SpeedtestResult]:
        """
        Run speedtest with detailed output and extract more metadata.
        (Currently uses simple format, can be extended for verbose output)

        Args:
            timeout: Timeout in seconds for speedtest CLI

        Returns:
            SpeedtestResult with additional details if available
        """
        return self.run(timeout)
