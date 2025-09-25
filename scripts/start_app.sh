#!/bin/bash

# start_app.sh - Script to start the NotebookLM-Local application in the background

# Get the directory where the script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="$(dirname "$SCRIPT_DIR")"

# Verify we're in the correct directory by checking for main.py
if [ ! -f "$APP_DIR/main.py" ]; then
    echo "Error: main.py not found in expected location: $APP_DIR"
    echo "Current working directory: $(pwd)"
    echo "Script directory: $SCRIPT_DIR"
    echo "App directory: $APP_DIR"
    exit 1
fi

# Configuration
PID_FILE="$APP_DIR/app.pid"
LOG_FILE="$APP_DIR/logs/app.log"
ERROR_LOG_FILE="$APP_DIR/logs/app_error.log"

# Create logs directory if it doesn't exist
mkdir -p "$APP_DIR/logs"

# Check if the application is already running
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if ps -p "$PID" > /dev/null 2>&1; then
        echo "Application is already running with PID: $PID"
        echo "Use ./stop_app.sh to stop it first"
        exit 1
    else
        # Remove stale PID file
        rm -f "$PID_FILE"
    fi
fi

echo "Starting NotebookLM-Local application..."

# Change to the application directory
cd "$APP_DIR"

# Start the application in the background
nohup python -m streamlit run main.py \\
    --server.port 8501 \\
    --server.headless true \\
    --logger.level info \\
    --server.address 127.0.0.1 \\
    --server.enableCORS false \\
    --server.enableXsrfProtection false \\
    > "$LOG_FILE" 2> "$ERROR_LOG_FILE" &

# Save the PID
APP_PID=$!
echo $APP_PID > "$PID_FILE"

# Wait a moment for the app to start
sleep 3

# Check if the application started successfully
if ps -p "$APP_PID" > /dev/null 2>&1; then
    echo "✅ Application started successfully!"
    echo "📝 PID: $APP_PID"
    echo "📊 Logs: $LOG_FILE"
    echo "🔗 Access the application at: http://localhost:8501"
    echo ""
    echo "To stop the application, run: ./stop_app.sh"
else
    echo "❌ Failed to start the application"
    echo "Check the error log: $ERROR_LOG_FILE"
    echo "Check main.py exists: $(if [ -f "$APP_DIR/main.py" ]; then echo 'YES'; else echo 'NO'; fi)"
    rm -f "$PID_FILE"
    exit 1
fi