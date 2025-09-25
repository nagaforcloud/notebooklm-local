#!/bin/bash

# status_app.sh - Script to check the status of the NotebookLM-Local application

# Get the directory where the script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="$(dirname "$SCRIPT_DIR")"

# Configuration
PID_FILE="$APP_DIR/app.pid"
LOG_FILE="$APP_DIR/logs/app.log"

# Function to check if process is running
check_process() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            return 0  # Process is running
        else
            return 1  # Process not running
        fi
    else
        return 2  # No PID file
    fi
}

# Check the status
case $(check_process) in
    0)
        PID=$(cat "$PID_FILE")
        echo "✅ Application is RUNNING (PID: $PID)"
        echo "📊 Logs: $LOG_FILE"
        echo "🔗 Access at: http://localhost:8501"
        ;;
    1)
        echo "❌ Application is NOT RUNNING (stale PID file found)"
        echo "📝 PID file: $PID_FILE"
        echo "💡 Run './stop_app.sh' to clean up, then './start_app.sh' to restart"
        ;;
    2)
        echo "⏸️  Application is NOT RUNNING"
        echo "💡 Run './start_app.sh' to start the application"
        ;;
esac