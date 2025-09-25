#!/bin/bash

# stop_app.sh - Script to stop the NotebookLM-Local application

# Get the directory where the script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="$(dirname "$SCRIPT_DIR")"

# Configuration
PID_FILE="$APP_DIR/app.pid"

# Check if PID file exists
if [ ! -f "$PID_FILE" ]; then
    echo "No PID file found. Application may not be running."
    echo "Check if the process is running manually with: ps aux | grep streamlit"
    exit 1
fi

# Read the PID
PID=$(cat "$PID_FILE")

echo "Stopping NotebookLM-Local application (PID: $PID)..."

# Check if process is running
if ! ps -p "$PID" > /dev/null 2>&1; then
    echo "Process with PID $PID is not running."
    echo "Removing stale PID file..."
    rm -f "$PID_FILE"
    exit 1
fi

# Try graceful shutdown first
echo "Sending SIGTERM to process $PID..."
kill -TERM "$PID" 2>/dev/null

# Wait for graceful shutdown
for i in {1..10}; do
    if ! ps -p "$PID" > /dev/null 2>&1; then
        echo "✅ Application stopped successfully!"
        rm -f "$PID_FILE"
        exit 0
    fi
    sleep 1
done

# Force kill if still running
echo "Graceful shutdown failed. Sending SIGKILL..."
kill -KILL "$PID" 2>/dev/null

# Wait a moment
sleep 2

# Check if process is still running
if ps -p "$PID" > /dev/null 2>&1; then
    echo "❌ Failed to stop the application. Process is still running."
    exit 1
else
    echo "✅ Application stopped successfully!"
    rm -f "$PID_FILE"
    exit 0
fi