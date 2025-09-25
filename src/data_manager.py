import streamlit as st
import os
import json
import zipfile
import uuid
from datetime import datetime
from typing import Optional
from pathlib import Path
from config import NOTEBOOKS_DIR
import tempfile
import shutil


def export_notebook(notebook_id: str, output_path: str) -> bool:
    """
    Zips notebook folder + metadata into timestamped .nblb file
    
    Args:
        notebook_id: ID of the notebook to export
        output_path: Path where to save the .nblb file
        
    Returns:
        bool: True if export successful, False otherwise
    """
    try:
        # Validate notebook exists
        notebook_path = os.path.join(NOTEBOOKS_DIR, notebook_id)
        if not os.path.exists(notebook_path):
            st.error(f"Notebook {notebook_id} not found")
            return False
        
        # Create temporary directory for export
        temp_dir = Path(tempfile.gettempdir()) / f"temp_export_{notebook_id}_{uuid.uuid4().hex[:8]}"
        temp_dir.mkdir(exist_ok=True)
        
        try:
            # Copy notebook contents to temporary directory
            temp_notebook_dir = temp_dir / notebook_id
            temp_notebook_dir.mkdir(exist_ok=True)
            
            # Copy all files from notebook directory
            for item in os.listdir(notebook_path):
                item_path = os.path.join(notebook_path, item)
                dest_path = temp_notebook_dir / item
                
                if os.path.isfile(item_path):
                    shutil.copy2(item_path, dest_path)
                elif os.path.isdir(item_path):
                    shutil.copytree(item_path, dest_path)
            
            # Create manifest.json
            manifest = {
                "version": "1.0.0",
                "creation_date": datetime.now().isoformat(),
                "notebook_id": notebook_id,
                "export_date": datetime.now().isoformat()
            }
            
            manifest_path = temp_dir / "manifest.json"
            with open(manifest_path, 'w') as f:
                json.dump(manifest, f, indent=2)
            
            # Create the .nblb zip file
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                # Add all files from temp directory to zip
                for root, dirs, files in os.walk(temp_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arc_path = os.path.relpath(file_path, temp_dir)
                        zipf.write(file_path, arc_path)
            
            return True
            
        finally:
            # Clean up temporary directory
            if temp_dir.exists():
                shutil.rmtree(temp_dir)
        
    except Exception as e:
        st.error(f"Error exporting notebook: {str(e)}")
        # Clean up temporary directory if it exists
        if 'temp_dir' in locals() and temp_dir.exists():
            shutil.rmtree(temp_dir)
        return False


def import_notebook(zip_path: str) -> Optional[str]:
    """
    Unzips and validates bundle, returns new notebook_id
    
    Args:
        zip_path: Path to the .nblb file to import
        
    Returns:
        str: New notebook ID if import successful, None otherwise
    """
    try:
        # Validate file exists
        if not os.path.exists(zip_path):
            st.error(f"File {zip_path} not found")
            return None
        
        # Validate file extension
        if not zip_path.endswith('.nblb'):
            st.error("File must be a .nblb (NotebookLM Bundle) file")
            return None
        
        # Create temporary directory for extraction
        temp_dir = Path(tempfile.gettempdir()) / f"temp_import_{uuid.uuid4().hex[:8]}"
        temp_dir.mkdir(exist_ok=True)
        
        try:
            # Extract the zip file
            with zipfile.ZipFile(zip_path, 'r') as zipf:
                zipf.extractall(temp_dir)
            
            # Validate manifest
            manifest_path = temp_dir / "manifest.json"
            if not manifest_path.exists():
                st.error("Invalid bundle: manifest.json not found")
                return None
            
            # Read and validate manifest
            with open(manifest_path, 'r') as f:
                manifest = json.load(f)
            
            # Validate manifest fields
            required_fields = ["version", "creation_date", "notebook_id"]
            for field in required_fields:
                if field not in manifest:
                    st.error(f"Invalid bundle: missing required field '{field}' in manifest")
                    return None
            
            # Find notebook directory (should match the notebook_id in manifest)
            expected_notebook_dir = temp_dir / manifest["notebook_id"]
            if not expected_notebook_dir.exists():
                st.error(f"Invalid bundle: notebook directory {manifest['notebook_id']} not found")
                return None
            
            # Generate new notebook ID to avoid conflicts
            new_notebook_id = str(uuid.uuid4())
            new_notebook_path = os.path.join(NOTEBOOKS_DIR, new_notebook_id)
            
            # Create new notebook directory
            os.makedirs(new_notebook_path, exist_ok=True)
            
            # Copy all files from extracted notebook to new location
            for item in expected_notebook_dir.iterdir():
                dest_path = os.path.join(new_notebook_path, item.name)
                if item.is_file():
                    shutil.copy2(item, dest_path)
                elif item.is_dir():
                    shutil.copytree(item, dest_path)
            
            # Update metadata.json with new notebook ID
            metadata_path = os.path.join(new_notebook_path, "metadata.json")
            if os.path.exists(metadata_path):
                try:
                    with open(metadata_path, 'r') as f:
                        metadata = json.load(f)
                    
                    # Update ID and add import timestamp
                    metadata["id"] = new_notebook_id
                    metadata["imported_at"] = datetime.now().isoformat()
                    
                    # Save updated metadata
                    with open(metadata_path, 'w') as f:
                        json.dump(metadata, f, indent=2)
                except Exception as e:
                    st.warning(f"Could not update metadata: {str(e)}")
            
            return new_notebook_id
            
        finally:
            # Clean up temporary directory
            if temp_dir.exists():
                shutil.rmtree(temp_dir)
        
    except Exception as e:
        st.error(f"Error importing notebook: {str(e)}")
        # Clean up temporary directory if it exists
        if 'temp_dir' in locals() and temp_dir.exists():
            shutil.rmtree(temp_dir)
        return None


def validate_notebook_bundle(zip_path: str) -> bool:
    """
    Validate a notebook bundle without importing it
    
    Args:
        zip_path: Path to the .nblb file to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    try:
        # Validate file exists
        if not os.path.exists(zip_path):
            return False
        
        # Validate file extension
        if not zip_path.endswith('.nblb'):
            return False
        
        # Create temporary directory for extraction
        temp_dir = Path(tempfile.gettempdir()) / f"temp_validate_{uuid.uuid4().hex[:8]}"
        temp_dir.mkdir(exist_ok=True)
        
        try:
            # Extract the zip file
            with zipfile.ZipFile(zip_path, 'r') as zipf:
                zipf.extractall(temp_dir)
            
            # Validate manifest
            manifest_path = temp_dir / "manifest.json"
            if not manifest_path.exists():
                return False
            
            # Read manifest
            with open(manifest_path, 'r') as f:
                manifest = json.load(f)
            
            # Validate manifest fields
            required_fields = ["version", "creation_date", "notebook_id"]
            for field in required_fields:
                if field not in manifest:
                    return False
            
            # Validate notebook directory exists
            notebook_dir = temp_dir / manifest["notebook_id"]
            if not notebook_dir.exists():
                return False
            
            # Check if notebook directory has metadata.json
            metadata_path = notebook_dir / "metadata.json"
            if not metadata_path.exists():
                return False
            
            return True
            
        finally:
            # Clean up temporary directory
            if temp_dir.exists():
                shutil.rmtree(temp_dir)
        
    except Exception:
        return False