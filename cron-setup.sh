#!/bin/bash
# PingDB Cron Scheduler Setup Script
# Configures cron job or Windows Task Scheduler for periodic speedtest runs
# Usage: bash cron-setup.sh

set -e

echo "📅 PingDB Cron Scheduler Setup"
echo "=============================="
echo ""

# Determine OS
OS_TYPE=$(uname -s)

if [ "$OS_TYPE" == "Linux" ] || [ "$OS_TYPE" == "Darwin" ]; then
    echo "🖥️  Detected: Unix/Linux/macOS"
    echo ""
    
    # Get the project directory
    PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    VENV_PYTHON="$PROJECT_DIR/venv/bin/python3"
    MAIN_SCRIPT="$PROJECT_DIR/src/main.py"
    
    # Check if virtual environment exists
    if [ ! -f "$VENV_PYTHON" ]; then
        echo "❌ Virtual environment not found at $VENV_PYTHON"
        echo "Run setup.sh first"
        exit 1
    fi
    
    echo "📋 Cron Job Configuration:"
    echo "   Project directory: $PROJECT_DIR"
    echo "   Python: $VENV_PYTHON"
    echo "   Script: $MAIN_SCRIPT"
    echo ""
    
    # Show example cron command
    CRON_EXPRESSION="*/60 * * * *"  # Every 60 minutes
    CRON_COMMAND="$VENV_PYTHON $MAIN_SCRIPT >> $PROJECT_DIR/logs/cron.log 2>&1"
    
    echo "📝 Example cron entry (runs every 60 minutes):"
    echo "   $CRON_EXPRESSION $CRON_COMMAND"
    echo ""
    
    echo "⚙️  To add this cron job:"
    echo "   1. Run: crontab -e"
    echo "   2. Add the line above"
    echo "   3. Save and exit"
    echo ""
    
    echo "🔍 To verify cron job was added:"
    echo "   Run: crontab -l"
    echo ""
    
    echo "📖 For systemd service instead (recommended for Linux):"
    echo "   1. Copy systemd/pingdb.service to /etc/systemd/system/"
    echo "   2. Run: sudo systemctl daemon-reload"
    echo "   3. Run: sudo systemctl enable pingdb.service"
    echo "   4. Run: sudo systemctl start pingdb.service"
    echo ""

elif [[ "$OS_TYPE" == *"MINGW"* ]] || [[ "$OS_TYPE" == *"MSYS"* ]] || [[ "$OS_TYPE" == *"CYGWIN"* ]]; then
    echo "🪟 Detected: Windows (Git Bash/WSL)"
    echo ""
    
    PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    PYTHON_PATH="$PROJECT_DIR\\venv\\Scripts\\python.exe"
    MAIN_SCRIPT="$PROJECT_DIR\\src\\main.py"
    
    echo "📋 Task Scheduler Configuration (Windows):"
    echo "   Project directory: $PROJECT_DIR"
    echo "   Python: $PYTHON_PATH"
    echo "   Script: $MAIN_SCRIPT"
    echo ""
    
    echo "⚙️  To create a Windows Task Scheduler job:"
    echo "   1. Open Task Scheduler"
    echo "   2. Right-click 'Task Scheduler Library' → 'Create Task'"
    echo "   3. Set name: 'PingDB Speedtest'"
    echo "   4. Go to 'Trigger' tab → 'New'"
    echo "      - Trigger: Daily / Recurrence: Every 1 hour"
    echo "   5. Go to 'Action' tab → 'New'"
    echo "      - Program: $PYTHON_PATH"
    echo "      - Arguments: $MAIN_SCRIPT"
    echo "      - Start in: $PROJECT_DIR"
    echo "   6. Click OK and save"
    echo ""
    
    echo "📝 PowerShell Alternative:"
    echo '   $trigger = New-ScheduledTaskTrigger -RepetitionInterval (New-TimeSpan -Minutes 60) -At (Get-Date) -RepetitionDuration (New-TimeSpan -Days 365)'
    echo '   $action = New-ScheduledTaskAction -Execute "'$PYTHON_PATH'" -Argument "'$MAIN_SCRIPT'" -WorkingDirectory "'$PROJECT_DIR'"'
    echo '   Register-ScheduledTask -TaskName "PingDB Speedtest" -Trigger $trigger -Action $action -RunLevel Highest'
    echo ""

else
    echo "❓ Unknown OS type: $OS_TYPE"
    echo "Please refer to your OS documentation for scheduling tasks"
    exit 1
fi

echo "=============================="
echo "✓ Setup instructions displayed"
echo ""
