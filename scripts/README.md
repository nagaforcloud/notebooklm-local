# 📜 Scripts

This directory contains utility scripts for managing the NotebookLM-Local application.

## 🚀 Quick Start

### Start the Application
```bash
./start_app.sh
```

### Check Application Status
```bash
./status_app.sh
```

### Stop the Application
```bash
./stop_app.sh
```

## 📖 Script Descriptions

### `start_app.sh`
Starts the NotebookLM-Local application in the background using nohup.

**Features:**
- Runs the application as a background process
- Creates a PID file for process management
- Redirects logs to `logs/app.log` and `logs/app_error.log`
- Verifies successful startup
- Provides access URL (http://localhost:8501)

**Usage:**
```bash
./start_app.sh
```

### `status_app.sh`
Checks the current status of the application.

**Features:**
- Shows if the application is running
- Displays the process PID if running
- Shows log file locations
- Provides access URL
- Handles stale PID files

**Usage:**
```bash
./status_app.sh
```

### `stop_app.sh`
Stops the running application gracefully.

**Features:**
- Reads PID from PID file
- Attempts graceful shutdown first (SIGTERM)
- Forces termination if needed (SIGKILL)
- Cleans up PID file
- Verifies successful shutdown

**Usage:**
```bash
./stop_app.sh
```

## 📁 Directory Structure

```
scripts/
├── start_app.sh      # Start application script
├── status_app.sh     # Check application status script
├── stop_app.sh       # Stop application script
└── README.md        # This file
```

## 🛠️ Troubleshooting

### Application Won't Start
1. Check error logs: `cat logs/app_error.log`
2. Verify dependencies: `pip install -r requirements.txt`
3. Check if port 8501 is available: `lsof -i :8501`

### Application Won't Stop
1. Check status: `./status_app.sh`
2. Manual kill: `pkill -f streamlit`
3. Force kill by PID: `kill -9 [PID]`

### Stale PID File
If the application crashes or is killed externally, a stale PID file may remain:
```bash
./status_app.sh  # Will detect stale PID
./stop_app.sh    # Will clean up stale PID
```

## 📝 Log Files

Logs are stored in the `logs/` directory:
- `logs/app.log` - Standard output
- `logs/app_error.log` - Error output

## 🔧 Configuration

Scripts use the following configuration files:
- `app.pid` - Stores the process ID (created automatically)
- `logs/` - Directory for log files (created automatically)

## 🔄 Process Management

The scripts handle automatic process management:
1. PID file creation/deletion
2. Graceful shutdown attempts
3. Cleanup of stale files
4. Status verification

## 🎯 Best Practices

1. **Always use the scripts** instead of manual process management
2. **Check status before starting** to avoid conflicts
3. **Stop cleanly** to preserve application state
4. **Monitor logs** for troubleshooting
5. **Handle stale PIDs** with the status/stop scripts

## 🆘 Need Help?

For issues with the scripts:
1. Check the log files in `logs/`
2. Run `./status_app.sh` to diagnose problems
3. Consult the main README.md for general application issues