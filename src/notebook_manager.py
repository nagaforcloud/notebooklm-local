import streamlit as st
import os
import json
import uuid
from datetime import datetime
from src.error_handler import check_notebook_integrity
from src.error_handler import logger, safe_json_write, safe_json_read
from config import NOTEBOOKS_DIR


def load_notebooks():
    """Load list of notebooks"""
    notebooks = []
    if os.path.exists(NOTEBOOKS_DIR):
        for item in os.listdir(NOTEBOOKS_DIR):
            item_path = os.path.join(NOTEBOOKS_DIR, item)
            if os.path.isdir(item_path):
                # Try to read the notebook name from metadata
                metadata_path = os.path.join(item_path, "metadata.json")
                try:
                    # Check notebook integrity
                    is_valid, error_msg, suggestion = check_notebook_integrity(item_path)
                    if not is_valid:
                        logger.warning(f"Notebook integrity check failed for {item}: {error_msg}")
                        if suggestion:
                            logger.info(f"Suggestion for {item}: {suggestion}")
                        # Still include the notebook but mark it as potentially problematic
                        notebook_name = f"[⚠️ CORRUPT] {item}"
                        notebooks.append({"id": item, "name": notebook_name})
                        continue
                    
                    with open(metadata_path, "r") as f:
                        metadata = json.load(f)
                        notebook_name = metadata.get("name", item)
                except json.JSONDecodeError as e:
                    logger.error(f"JSON decode error in notebook {item}: {str(e)}")
                    notebook_name = f"[❌ INVALID] {item}"
                    notebooks.append({"id": item, "name": notebook_name})
                    continue
                except Exception as e:
                    logger.error(f"Error reading metadata for notebook {item}: {str(e)}")
                    # If metadata file doesn't exist or is invalid, use the ID
                    notebook_name = item
                notebooks.append({"id": item, "name": notebook_name})
    return notebooks


def create_notebook(name):
    """Create a new notebook"""
    try:
        notebook_id = str(uuid.uuid4())
        notebook_path = os.path.join(NOTEBOOKS_DIR, notebook_id)
        os.makedirs(notebook_path, exist_ok=True)
        
        # Create notebook metadata
        metadata = {
            "id": notebook_id,
            "name": name,
            "created_at": datetime.now().isoformat(),
            "files": []
        }
        
        metadata_path = os.path.join(notebook_path, "metadata.json")
        if not safe_json_write(metadata_path, metadata):
            error_msg = f"Failed to write metadata for notebook {notebook_id}"
            logger.error(error_msg)
            raise Exception(error_msg)
        
        return notebook_id
    except Exception as e:
        error_msg = f"Failed to create notebook '{name}': {str(e)}"
        logger.error(error_msg)
        raise Exception(error_msg)