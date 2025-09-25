import streamlit as st
from src.privacy import get_notebook_info, set_notebook_expiry, format_size
from src.data_manager import data_manager
import os
from pathlib import Path
from config import NOTEBOOKS_DIR


def render_privacy_tab():
    """Render the privacy tab"""
    # Privacy Dashboard
    st.subheader("Privacy Dashboard")
    
    # Get notebook information
    notebook_info = get_notebook_info()
    current_notebook = None
    for nb in notebook_info:
        if nb["id"] == st.session_state.current_notebook:
            current_notebook = nb
            break
    
    if current_notebook:
        st.write(f"**Notebook:** {current_notebook['name']}")
        
        # Display notebook information
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Created:** {current_notebook['created_at']}")
            st.write(f"**Last Accessed:** {current_notebook['last_access']}")
        with col2:
            st.write(f"**Disk Usage:** {format_size(current_notebook['disk_usage'])}")
            if current_notebook["expires_at"]:
                st.write(f"**Expires:** {current_notebook['expires_at']}")
            else:
                st.write("**Expires:** Never")
        
        st.markdown("---")
        
        # Data Management Section
        st.subheader("Data Management")
        
        # Export notebook button
        if st.button("📥 Export Notebook"):
            if st.session_state.current_notebook:
                success = data_manager.export_notebook(st.session_state.current_notebook)
                if success:
                    st.success("Notebook exported successfully!")
                    # List the exported file
                    export_dir = Path('backups')
                    exported_files = list(export_dir.glob(f"notebook_{st.session_state.current_notebook}_*.zip"))
                    if exported_files:
                        latest_export = max(exported_files, key=os.path.getctime)
                        st.info(f"Exported to: {latest_export.name}")
                else:
                    st.error("Failed to export notebook")
            else:
                st.error("No notebook selected")
        
        # Import notebook button
        uploaded_file = st.file_uploader("Import Notebook from ZIP", type=["zip"])
        if uploaded_file is not None:
            # Save the uploaded file temporarily
            temp_path = f"temp_import_{uploaded_file.name}"
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.getvalue())
            
            # Import the notebook
            new_notebook_id = data_manager.import_notebook(temp_path)
            if new_notebook_id:
                st.success(f"Notebook imported successfully with ID: {new_notebook_id[:8]}...")
                # Reload notebooks list
                from src.notebook_manager import load_notebooks
                st.session_state.notebooks = load_notebooks()
            else:
                st.error("Failed to import notebook")
            
            # Clean up temp file
            if os.path.exists(temp_path):
                os.remove(temp_path)
        
        st.markdown("---")
        
        # Auto-expire options
        st.subheader("Auto-Expire Settings")
        st.write("Set this notebook to automatically delete after:")
        
        expire_col1, expire_col2, expire_col3, expire_col4 = st.columns(4)
        with expire_col1:
            if st.button("7 Days"):
                if set_notebook_expiry(st.session_state.current_notebook, 7):
                    st.success("Notebook will auto-delete in 7 days")
                    st.rerun()
                else:
                    st.error("Failed to set expiry")
        with expire_col2:
            if st.button("30 Days"):
                if set_notebook_expiry(st.session_state.current_notebook, 30):
                    st.success("Notebook will auto-delete in 30 days")
                    st.rerun()
                else:
                    st.error("Failed to set expiry")
        with expire_col3:
            if st.button("90 Days"):
                if set_notebook_expiry(st.session_state.current_notebook, 90):
                    st.success("Notebook will auto-delete in 90 days")
                    st.rerun()
                else:
                    st.error("Failed to set expiry")
        with expire_col4:
            if st.button("Cancel Expiry"):
                if set_notebook_expiry(st.session_state.current_notebook, 0):  # 0 days means no expiry
                    st.success("Auto-expire cancelled")
                    st.rerun()
                else:
                    st.error("Failed to cancel expiry")
        
        st.markdown("---")
        
        # Secure delete with trash system
        st.subheader("Secure Delete")
        st.warning("⚠️ This will move all content in this notebook to trash (will be permanently deleted after 7 days)")
        if st.button("Move to Trash", type="primary"):
            # Confirm deletion
            if st.checkbox("I understand this action moves the notebook to trash (permanently deleted after 7 days)"):
                notebook_path = Path(NOTEBOOKS_DIR) / st.session_state.current_notebook
                if data_manager.move_to_trash(notebook_path):
                    st.success("Notebook moved to trash successfully")
                    # Reset session state
                    st.session_state.current_notebook = None
                    # Reload notebooks list
                    from src.notebook_manager import load_notebooks
                    st.session_state.notebooks = load_notebooks()
                    st.rerun()
                else:
                    st.error("Failed to move notebook to trash")