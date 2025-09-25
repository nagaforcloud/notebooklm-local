import os
import logging
import json
import shutil
from datetime import datetime
from functools import wraps
from config import ROOT_DIR

# Create logs directory
LOGS_DIR = os.path.join(ROOT_DIR, "logs")
os.makedirs(LOGS_DIR, exist_ok=True)

# Create backups directory
BACKUPS_DIR = os.path.join(ROOT_DIR, "backups")
os.makedirs(BACKUPS_DIR, exist_ok=True)

# Configure logging
LOG_FILE = os.path.join(LOGS_DIR, "app.log")
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()  # Also log to console
    ]
)

logger = logging.getLogger(__name__)

class AppError(Exception):
    """Base exception class for application errors"""
    def __init__(self, message, error_code=None, suggestion=None):
        self.message = message
        self.error_code = error_code
        self.suggestion = suggestion
        super().__init__(self.message)

class ModelError(AppError):
    """Exception for model-related errors"""
    pass

class AudioError(AppError):
    """Exception for audio-related errors"""
    pass

class DataCorruptionError(AppError):
    """Exception for data corruption errors"""
    pass

class FileOperationError(AppError):
    """Exception for file operation errors"""
    pass

class PluginError(AppError):
    """Exception for plugin-related errors"""
    pass

def safe_json_write(file_path, data, backup=True):
    """
    Safely write JSON data with backup option
    
    Args:
        file_path (str): Path to JSON file
        data (dict): Data to write
        backup (bool): Whether to create backup before writing
    
    Returns:
        bool: Success status
    """
    try:
        # Create backup if requested and file exists
        if backup and os.path.exists(file_path):
            backup_path = f"{file_path}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            shutil.copy2(file_path, backup_path)
            
            # Keep only last 5 backups
            backup_dir = os.path.dirname(backup_path)
            if backup_dir and os.path.exists(backup_dir):
                backup_files = [f for f in os.listdir(backup_dir) if f.startswith(os.path.basename(file_path) + ".backup_")]
                backup_files.sort(reverse=True)
                for old_backup in backup_files[5:]:
                    try:
                        os.remove(os.path.join(backup_dir, old_backup))
                    except Exception as e:
                        logger.warning(f"Failed to remove old backup {old_backup}: {str(e)}")
        
        # Write data
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return True
    except Exception as e:
        logger.error(f"Failed to write JSON to {file_path}: {str(e)}")
        return False

def safe_json_read(file_path, default=None):
    """
    Safely read JSON data with error handling
    
    Args:
        file_path (str): Path to JSON file
        default (any): Default value if file doesn't exist or is corrupt
    
    Returns:
        any: JSON data or default value
    """
    try:
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            return default
    except json.JSONDecodeError as e:
        logger.error(f"JSON decode error in {file_path}: {str(e)}")
        return default
    except Exception as e:
        logger.error(f"Failed to read JSON from {file_path}: {str(e)}")
        return default

def handle_app_errors(func):
    """
    Decorator to handle application errors gracefully
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ModelError as e:
            logger.error(f"Model error in {func.__name__}: {e.message}")
            # Re-raise to let caller handle
            raise
        except AudioError as e:
            logger.error(f"Audio error in {func.__name__}: {e.message}")
            # Re-raise to let caller handle
            raise
        except DataCorruptionError as e:
            logger.error(f"Data corruption error in {func.__name__}: {e.message}")
            # Re-raise to let caller handle
            raise
        except FileOperationError as e:
            logger.error(f"File operation error in {func.__name__}: {e.message}")
            # Re-raise to let caller handle
            raise
        except PluginError as e:
            logger.error(f"Plugin error in {func.__name__}: {e.message}")
            # Re-raise to let caller handle
            raise
        except Exception as e:
            logger.error(f"Unexpected error in {func.__name__}: {str(e)}")
            # Re-raise to let caller handle
            raise
    return wrapper

def show_error_popup(error, title="Error"):
    """
    Show user-friendly error popup in Streamlit
    
    Args:
        error (Exception or str): Error to display
        title (str): Popup title
    """
    try:
        import streamlit as st
        
        # Extract error details
        if isinstance(error, AppError):
            message = error.message
            suggestion = error.suggestion
        else:
            message = str(error)
            suggestion = None
        
        # Show error in Streamlit
        with st.expander(f"❌ {title}", expanded=True):
            st.error(message)
            if suggestion:
                st.info(f"💡 Suggestion: {suggestion}")
            
            # Log the error
            logger.error(f"{title}: {message}")
            
    except ImportError:
        # Not in Streamlit context, just log
        logger.error(f"{title}: {str(error)}")

# Error checking functions
def check_model_availability(model_path):
    """
    Check if required model files are available
    
    Args:
        model_path (str): Path to model file
    
    Returns:
        tuple: (is_available, error_message, suggestion)
    """
    if not os.path.exists(model_path):
        return False, f"Model file not found: {model_path}", "Run setup_models.sh to download required models"
    
    if os.path.getsize(model_path) < 1024 * 1024:  # Less than 1MB
        return False, f"Model file appears corrupt: {model_path}", "Delete the file and run setup_models.sh to redownload"
    
    return True, None, None

def check_audio_tools():
    """
    Check if audio tools are available
    
    Returns:
        tuple: (is_available, error_message, suggestion)
    """
    try:
        import pyaudio
        pa = pyaudio.PyAudio()
        pa.terminate()
        return True, None, None
    except ImportError:
        return False, "PyAudio not installed", "Install PyAudio: pip install pyaudio"
    except Exception as e:
        return False, f"Audio system error: {str(e)}", "Check audio device permissions or install audio drivers"

def check_notebook_integrity(notebook_path):
    """
    Check if notebook data is intact
    
    Args:
        notebook_path (str): Path to notebook directory
    
    Returns:
        tuple: (is_valid, error_message, suggestion)
    """
    if not os.path.exists(notebook_path):
        return False, f"Notebook directory not found: {notebook_path}", "Notebook may have been deleted"
    
    # Check metadata file
    metadata_path = os.path.join(notebook_path, "metadata.json")
    if not os.path.exists(metadata_path):
        return False, "Notebook metadata missing", "Restore from backup or recreate notebook"
    
    # Try to read metadata
    try:
        with open(metadata_path, 'r') as f:
            metadata = json.load(f)
        
        # Check required fields
        required_fields = ["id", "name", "created_at"]
        for field in required_fields:
            if field not in metadata:
                return False, f"Missing required metadata field: {field}", "Restore from backup or recreate notebook"
    except json.JSONDecodeError:
        return False, "Notebook metadata corrupted", "Restore from backup or recreate notebook"
    except Exception as e:
        return False, f"Error reading notebook metadata: {str(e)}", "Restore from backup or recreate notebook"
    
    return True, None, None