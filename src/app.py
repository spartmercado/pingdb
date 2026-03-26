"""
Flask application for PingDB API and web dashboard.
Provides REST endpoints for speedtest data retrieval and interactive dashboard.
"""
import logging
from datetime import datetime, timedelta
from pathlib import Path
from flask import Flask, render_template, jsonify, request

logger = logging.getLogger(__name__)


def create_app(db, db_handler):
    """
    Create and configure Flask application.

    Args:
        db: Database instance
        db_handler: DatabaseHandler instance

    Returns:
        Flask application instance
    """
    # Get the project root directory
    project_root = Path(__file__).parent.parent
    templates_dir = project_root / "templates"
    static_dir = project_root / "static"
    
    app = Flask(__name__, template_folder=str(templates_dir), static_folder=str(static_dir))

    # Store database handlers in app context
    app.db = db
    app.db_handler = db_handler

    # ==================== Routes ====================

    @app.route("/")
    def index():
        """Render main dashboard page."""
        return render_template("index.html")

    # ==================== API Endpoints ====================

    @app.route("/api/latest", methods=["GET"])
    def api_latest():
        """
        Get latest speedtest results.

        Query parameters:
            - limit: Number of results (default: 10, max: 100)

        Returns:
            JSON array of speedtest results
        """
        try:
            limit = request.args.get("limit", 10, type=int)
            limit = min(limit, 100)  # Cap at 100 results

            results = app.db_handler.get_recent_results(limit=limit)

            return jsonify({"success": True, "count": len(results), "data": results})
        except Exception as e:
            logger.error(f"Error fetching latest results: {e}")
            return jsonify({"success": False, "error": str(e)}), 500

    @app.route("/api/stats", methods=["GET"])
    def api_stats():
        """
        Get speedtest statistics.

        Query parameters:
            - days: Number of days to include (default: 7)

        Returns:
            JSON object with statistics (avg, min, max, etc.)
        """
        try:
            days = request.args.get("days", 7, type=int)
            days = max(1, min(days, 365))  # Clamp between 1 and 365

            stats = app.db_handler.get_statistics_last_n_days(days=days)

            # Format response
            response = {
                "success": True,
                "period_days": days,
                "statistics": {
                    "count": stats.get("count", 0),
                    "download": {
                        "avg": round(stats.get("avg_download", 0), 2),
                        "min": round(stats.get("min_download", 0), 2),
                        "max": round(stats.get("max_download", 0), 2),
                    },
                    "upload": {
                        "avg": round(stats.get("avg_upload", 0), 2),
                        "min": round(stats.get("min_upload", 0), 2),
                        "max": round(stats.get("max_upload", 0), 2),
                    },
                    "ping": {
                        "avg": round(stats.get("avg_ping", 0), 2),
                        "min": round(stats.get("min_ping", 0), 2),
                        "max": round(stats.get("max_ping", 0), 2),
                    },
                },
            }

            return jsonify(response)

        except Exception as e:
            logger.error(f"Error fetching statistics: {e}")
            return jsonify({"success": False, "error": str(e)}), 500

    @app.route("/api/history", methods=["GET"])
    def api_history():
        """
        Get historical speedtest data for time-series charts.

        Query parameters:
            - days: Number of days (default: 7)
            - hours: Number of hours (alternative to days)

        Returns:
            JSON array with timestamp and performance metrics
        """
        try:
            # Support both hours and days parameters
            hours = request.args.get("hours", type=int)
            days = request.args.get("days", 7, type=int)

            if hours:
                results = app.db_handler.get_results_last_n_hours(hours=hours)
            else:
                results = app.db_handler.get_results_last_n_days(days=days)

            # Format for charting
            formatted_results = [
                {
                    "timestamp": r.get("timestamp", ""),
                    "download_mbps": round(r.get("download_mbps", 0), 2),
                    "upload_mbps": round(r.get("upload_mbps", 0), 2),
                    "ping_ms": round(r.get("ping_ms", 0), 2),
                }
                for r in results
            ]

            return jsonify(
                {
                    "success": True,
                    "count": len(formatted_results),
                    "data": formatted_results,
                }
            )

        except Exception as e:
            logger.error(f"Error fetching history: {e}")
            return jsonify({"success": False, "error": str(e)}), 500

    @app.route("/api/status", methods=["GET"])
    def api_status():
        """
        Get application status and database info.

        Returns:
            JSON with status information
        """
        try:
            total_tests = app.db.get_row_count()
            latest = app.db_handler.get_latest_result()

            status = {
                "success": True,
                "timestamp": datetime.now().isoformat(),
                "database": {
                    "total_results": total_tests,
                    "db_file": str(app.db.db_path),
                },
                "latest_result": latest,
            }

            return jsonify(status)

        except Exception as e:
            logger.error(f"Error fetching status: {e}")
            return jsonify({"success": False, "error": str(e)}), 500

    # ==================== Error Handlers ====================

    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 errors."""
        return jsonify({"success": False, "error": "Not found"}), 404

    @app.errorhandler(500)
    def server_error(error):
        """Handle 500 errors."""
        logger.error(f"Server error: {error}")
        return jsonify({"success": False, "error": "Internal server error"}), 500

    return app
