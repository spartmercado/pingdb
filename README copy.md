This is an app # PingDB - Speedtest Monitor with Local Database

A lightweight, self-hosted application that runs speedtest every hour, saves results to a local SQLite database, and provides a beautiful web dashboard for monitoring network performance.

## 🌟 Features

- **🚀 Automated Speedtest**: Runs every 60 minutes (configurable)
- **📊 Web Dashboard**: Real-time stats and interactive charts
- **🗄️ Local Database**: SQLite for complete data ownership
- **📈 Historical Analysis**: Track speed trends over time
- **⚡ REST API**: Query speedtest data programmatically
- **🔧 Easy Deployment**: Cron, systemd, or Windows Task Scheduler support
- **📱 Responsive Design**: Works on desktop and mobile
- **🎯 Zero Cloud Dependencies**: Everything runs locally

## 📋 Requirements

- **Python 3.9+**
- **pip** (Python package manager)
- **speedtest-cli** (installed automatically)

## 🚀 Quick Start

### 1. Clone or Download

```bash
cd /path/to/pingdb
```

### 2. Run Setup

```bash
bash setup.sh
```

This will:
- Create virtual environment
- Install dependencies
- Create data directory
- Initialize SQLite database
- Create `.env` configuration file

### 3. Start Application

```bash
source venv/bin/activate
python3 src/main.py
```

Open browser to: **http://localhost:5000**

## 📖 Configuration

Edit `.env` file to customize:

```env
# Application
FLASK_ENV=production
FLASK_DEBUG=0
LOG_LEVEL=INFO

# Speedtest
SPEEDTEST_INTERVAL_MINUTES=60      # Run every N minutes
SPEEDTEST_SERVER_ID=               # Leave empty for auto-selection

# Flask
FLASK_HOST=127.0.0.1
FLASK_PORT=5000

# Database
DB_PATH=./data/speedtest.db
```

## 🌐 Web Dashboard

Access the dashboard at `http://localhost:5000`

### Features:
- **Current Stats**: Download, upload, ping, total tests
- **Speed Trends**: Download/upload over time (1D, 1W, 1M)
- **Latency Trend**: Ping history with area chart
- **Statistics**: Average/min/max for all metrics
- **Recent Results**: Table of last 20 test results
- **Auto-Refresh**: Updates every 5 minutes

## 🔗 REST API

### Latest Results
```bash
GET /api/latest?limit=10
```

Response:
```json
{
  "success": true,
  "count": 10,
  "data": [
    {
      "timestamp": "2026-03-26 15:30:45",
      "download_mbps": 150.5,
      "upload_mbps": 75.2,
      "ping_ms": 18.45,
      "server_name": "Dallas, TX",
      "isp": "ISP Name"
    }
  ]
}
```

### Statistics
```bash
GET /api/stats?days=7
```

Response:
```json
{
  "success": true,
  "period_days": 7,
  "statistics": {
    "count": 42,
    "download": {
      "avg": 145.3,
      "min": 120.5,
      "max": 165.8
    },
    "upload": {
      "avg": 72.1,
      "min": 60.2,
      "max": 85.5
    },
    "ping": {
      "avg": 20.3,
      "min": 15.2,
      "max": 28.7
    }
  }
}
```

### History/Time Series
```bash
GET /api/history?days=7
```

### Status
```bash
GET /api/status
```

## 🔄 Scheduling

### Option 1: Cron (Linux/macOS)

```bash
bash cron-setup.sh
```

Then add to crontab:
```
*/60 * * * * /path/to/pingdb/venv/bin/python3 /path/to/pingdb/src/main.py >> /path/to/pingdb/logs/cron.log 2>&1
```

Or use the helper script:
```bash
crontab -e
# Paste the cron command shown by cron-setup.sh
```

### Option 2: Systemd (Linux - Recommended)

```bash
# Copy service file
sudo cp systemd/pingdb.service /etc/systemd/system/

# Enable and start
sudo systemctl daemon-reload
sudo systemctl enable pingdb.service
sudo systemctl start pingdb.service

# Check status
sudo systemctl status pingdb.service

# View logs
sudo journalctl -u pingdb.service -f
```

### Option 3: Windows Task Scheduler

Run `bash cron-setup.sh` for step-by-step instructions. Or:

**PowerShell (as Administrator):**
```powershell
$trigger = New-ScheduledTaskTrigger -RepetitionInterval (New-TimeSpan -Minutes 60) -At (Get-Date) -RepetitionDuration (New-TimeSpan -Days 365)
$action = New-ScheduledTaskAction -Execute "C:\path\to\venv\Scripts\python.exe" -Argument "C:\path\to\pingdb\src\main.py"
Register-ScheduledTask -TaskName "PingDB Speedtest" -Trigger $trigger -Action $action -RunLevel Highest
```

## 🧪 Testing

### Run All Tests

```bash
pip install pytest
pytest tests/ -v
```

### Run Specific Test Suite

```bash
pytest tests/test_speedtest_runner.py -v    # Speedtest tests
pytest tests/test_database.py -v             # Database tests
pytest tests/test_integration.py -v          # Integration tests
```

## 📦 Project Structure

```
pingdb/
├── src/
│   ├── __init__.py
│   ├── main.py                 # Entry point
│   ├── config.py               # Configuration management
│   ├── database.py             # Database initialization
│   ├── database_handler.py     # CRUD operations
│   ├── speedtest_runner.py     # Speedtest wrapper
│   ├── scheduler.py            # APScheduler setup
│   └── app.py                  # Flask application
├── templates/
│   └── index.html              # Dashboard HTML
├── static/
│   ├── css/
│   │   └── style.css           # Dashboard styling
│   └── js/
│       └── dashboard.js        # Frontend logic
├── tests/
│   ├── test_speedtest_runner.py
│   ├── test_database.py
│   └── test_integration.py
├── data/
│   └── speedtest.db            # SQLite database (created)
├── logs/
│   └── pingdb.log              # Application logs (created)
├── systemd/
│   └── pingdb.service          # Systemd service file
├── requirements.txt            # Python dependencies
├── .env.example                # Configuration template
├── .gitignore                  # Git ignore rules
├── setup.sh                    # Installation script
├── cron-setup.sh               # Scheduler setup helper
└── README.md                   # This file
```

## 📊 Database Schema

```sql
CREATE TABLE speedtest_results (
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
```

Indexes on `timestamp` and `created_at` for efficient queries.

## 🛠️ Troubleshooting

### Speedtest fails with "Command not found"
```bash
# speedtest-cli not installed correctly
pip install speedtest-cli --force-reinstall
```

### SQLite database locked
- Ensure only one instance of the app is running
- Check for hanging processes: `ps aux | grep python3`

### Flask port already in use
- Change `FLASK_PORT` in `.env`
- Or kill the process: `lsof -ti:5000 | xargs kill -9`

### Cron job not running
- Check cron logs: `grep CRON /var/log/syslog` (Linux)
- Verify path to Python is absolute: `which python3`
- Add full path to log file in cron command

### High memory usage
- Reduce `SPEEDTEST_INTERVAL_MINUTES` if processes accumulate
- Implement data retention policy (delete old records)

## 🔐 Security Notes

- Application runs on `localhost:5000` by default (change `FLASK_HOST` to expose)
- No authentication implemented (add reverse proxy like nginx for production)
- Database stored locally with read/write permissions to user only
- systemd service runs with restricted permissions (`ProtectSystem=strict`)

## 📝 Logs

Application logs are stored in `logs/pingdb.log`:

```bash
# View logs (follow in real-time)
tail -f logs/pingdb.log

# Search logs
grep "ERROR" logs/pingdb.log
```

## 🚀 Production Deployment

1. **Use systemd** instead of cron (better reliability and logging)
2. **Run behind reverse proxy** (nginx) for HTTPS and security
3. **Set `FLASK_ENV=production`** in `.env`
4. **Add authentication** (optional, depends on use case)
5. **Enable CORS** if accessing from external clients
6. **Monitor disk space** (database grows ~1KB per speedtest)

Example nginx config:
```nginx
server {
    listen 443 ssl;
    server_name pingdb.example.com;
    
    ssl_certificate /etc/ssl/certs/cert.pem;
    ssl_certificate_key /etc/ssl/private/key.pem;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
    }
}
```

## 📈 Data Retention

Current setup keeps all historical data indefinitely. To implement retention:

```python
# Example: Keep only last 90 days
DELETE FROM speedtest_results 
WHERE datetime(timestamp) < datetime('now', '-90 days');
```

## 🤝 Contributing

Improvements welcome! Areas for enhancement:
- Multi-location speedtest support
- Advanced data export (CSV, JSON)
- Anomaly detection for speed drops
- Email/webhook alerts
- Docker containerization

## 📄 License

MIT License - feel free to use and modify

## 💡 Future Enhancements

- [ ] Multi-location speedtest runs
- [ ] Data export (CSV, JSON, PNG charts)
- [ ] Anomaly detection and alerts
- [ ] Email notifications
- [ ] Web-based settings panel
- [ ] Docker container
- [ ] Cloud storage backup
- [ ] Mobile app
- [ ] Real-time updates via WebSocket
- [ ] API authentication

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review logs: `tail -f logs/pingdb.log`
3. Run tests: `pytest tests/ -v`
4. Check database: `sqlite3 data/speedtest.db ".schema"`

---

**Happy monitoring! 🎉**

Made with ❤️ for network speed enthusiasts.