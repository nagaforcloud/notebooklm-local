import os
import json
import shutil
import subprocess
import platform
from datetime import datetime, timedelta
from config import NOTEBOOKS_DIR


def secure_delete(path):
    """
    Securely delete a file or directory by overwriting with zeros before deletion.
    On macOS, uses built-in srm if available; otherwise implements overwrite+unlink.
    """
    if not os.path.exists(path):
        return True
    
    try:
        if platform.system() == "Darwin":  # macOS
            # Try to use built-in srm command first
            try:
                result = subprocess.run(["srm", "-z", path], capture_output=True, text=True)
                if result.returncode == 0:
                    return True
            except FileNotFoundError:
                # srm not available, fall back to manual overwrite
                pass
        
        # Manual secure deletion by overwriting with zeros
        if os.path.isfile(path):
            # Get file size
            file_size = os.path.getsize(path)
            
            # Overwrite with zeros
            with open(path, "r+b") as f:
                f.write(b'\x00' * file_size)
            
            # Delete the file
            os.unlink(path)
        elif os.path.isdir(path):
            # For directories, securely delete all contents first
            for root, dirs, files in os.walk(path, topdown=False):
                for name in files:
                    file_path = os.path.join(root, name)
                    secure_delete(file_path)
                for name in dirs:
                    dir_path = os.path.join(root, name)
                    os.rmdir(dir_path)
            # Remove the directory itself
            os.rmdir(path)
        
        return True
    except Exception as e:
        print(f"Error during secure deletion of {path}: {e}")
        return False


def get_notebook_info():
    """
    Get information about all notebooks including disk usage and metadata.
    """
    notebooks = []
    
    if not os.path.exists(NOTEBOOKS_DIR):
        return notebooks
    
    for item in os.listdir(NOTEBOOKS_DIR):
        item_path = os.path.join(NOTEBOOKS_DIR, item)
        if os.path.isdir(item_path):
            # Get metadata
            metadata_path = os.path.join(item_path, "metadata.json")
            metadata = {}
            
            try:
                if os.path.exists(metadata_path):
                    with open(metadata_path, "r") as f:
                        metadata = json.load(f)
            except:
                pass
            
            # Get creation date from metadata or directory
            created_at = metadata.get("created_at", datetime.fromtimestamp(os.path.getctime(item_path)).isoformat())
            
            # Get expiration date if set
            expires_at = metadata.get("expires_at", None)
            
            # Get last access time
            last_access = datetime.fromtimestamp(os.path.getatime(item_path)).isoformat()
            
            # Calculate disk usage
            disk_usage = get_directory_size(item_path)
            
            notebooks.append({
                "id": item,
                "name": metadata.get("name", item),
                "created_at": created_at,
                "expires_at": expires_at,
                "last_access": last_access,
                "disk_usage": disk_usage,
                "path": item_path
            })
    
    return notebooks


def get_directory_size(path):
    """
    Calculate the total size of a directory in bytes.
    """
    total_size = 0
    try:
        for dirpath, dirnames, filenames in os.walk(path):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                if os.path.exists(filepath):
                    total_size += os.path.getsize(filepath)
    except:
        pass
    return total_size


def set_notebook_expiry(notebook_id, days):
    """
    Set an expiration date for a notebook.
    If days is 0, cancel expiry.
    """
    notebook_path = os.path.join(NOTEBOOKS_DIR, notebook_id)
    metadata_path = os.path.join(notebook_path, "metadata.json")
    
    if not os.path.exists(metadata_path):
        return False
    
    try:
        # Load existing metadata
        with open(metadata_path, "r") as f:
            metadata = json.load(f)
        
        # Set or cancel expiration date
        if days > 0:
            expire_date = datetime.now() + timedelta(days=days)
            metadata["expires_at"] = expire_date.isoformat()
        else:
            # Cancel expiry
            if "expires_at" in metadata:
                del metadata["expires_at"]
        
        # Save updated metadata
        with open(metadata_path, "w") as f:
            json.dump(metadata, f, indent=2)
        
        return True
    except Exception as e:
        print(f"Error setting expiry for notebook {notebook_id}: {e}")
        return False


def check_expired_notebooks():
    """
    Check for expired notebooks and delete them securely.
    This should be run at app startup.
    """
    notebooks = get_notebook_info()
    deleted_count = 0
    
    for notebook in notebooks:
        if notebook["expires_at"]:
            expire_date = datetime.fromisoformat(notebook["expires_at"])
            if datetime.now() > expire_date:
                # Notebook has expired, delete it securely
                if secure_delete(notebook["path"]):
                    deleted_count += 1
                    print(f"Securely deleted expired notebook: {notebook['name']}")
    
    return deleted_count


def format_size(size_bytes):
    """
    Convert bytes to human readable format.
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"