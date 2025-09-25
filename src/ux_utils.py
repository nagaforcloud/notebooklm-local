"""UX utilities for the Streamlit application."""

import streamlit as st
import requests
import os
import logging
import platform
from config import VERSION


def copy_button(text, button_text="[Copy]", key=None):
    """Create a copy button for text content using Streamlit's clipboard functionality"""
    if key is None:
        key = "copy_" + str(hash(text) % 1000000)
    
    # Escape quotes for JavaScript
    escaped_text = text.replace("'", "\\'").replace('"', '\\"')
    
    # Create HTML with the copy functionality
    html_str = '''
    <div style="display: flex; align-items: center; gap: 10px; margin-top: 10px;">
        <button 
            onclick="copyToClipboard(\'''' + escaped_text + '''\')" 
            style="background-color: #f0f2f6; border: 1px solid #8c909a; border-radius: 4px; padding: 5px 10px; cursor: pointer;"
            title="Copy to clipboard"
        >
            ''' + button_text + '''
        </button>
        <small style="color: #6c757d;">Click to copy</small>
    </div>
    
    <script>
    function copyToClipboard(text) {
        // Create a temporary textarea element to copy from
        const textarea = document.createElement('textarea');
        textarea.value = text;
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand('copy');
        document.body.removeChild(textarea);
        
        // Show a visual feedback
        const button = event.target;
        const originalText = button.innerHTML;
        button.innerHTML = '✓';
        setTimeout(() => {
            button.innerHTML = originalText;
        }, 2000);
    }
    </script>
    '''
    st.components.v1.html(html_str, height=60)


def render_markdown_with_copy(text, show_copy=True):
    """Render markdown content with optional copy button"""
    # Render the markdown content
    st.markdown(text)
    
    # Add copy button if requested
    if show_copy:
        copy_button(text, button_text="📋 Copy", key="copy_" + str(hash(text) % 1000000))


def send_feedback():
    """Create a feedback form that opens a GitHub issue with logs"""
    with st.expander("📤 Send Feedback", expanded=False):
        st.write("Help us improve by reporting bugs or suggesting features!")
        
        # Collect logs if they exist
        logs = ""
        if os.path.exists("logs/app.log"):
            with open("logs/app.log", "r") as f:
                logs = f.read()[-2000:]  # Last 2000 characters of logs
        
        feedback_type = st.selectbox("Feedback Type", ["Bug Report", "Feature Request", "General Feedback"])
        title = st.text_input("Title", placeholder="Brief summary of your feedback")
        description = st.text_area("Description", placeholder="Describe your feedback in detail")
        
        include_logs = st.checkbox("Include recent logs", value=True)
        
        if st.button("Submit Feedback"):
            if not title or not description:
                st.error("Please fill in both title and description")
                return
            
            # Prepare the issue content
            issue_body = "**Feedback Type:** " + feedback_type + "\\n\\n**Description:**\\n" + description + "\\n\\n"
            
            if include_logs and logs:
                issue_body += "**Recent Logs:**\\n```\\n" + logs + "\\n```\\n\\n"
            
            # Add system information
            issue_body += "**System Info:**\\n- OS: " + platform.system() + " " + platform.release() + "\\n- Python: " + platform.python_version() + "\\n- App Version: " + VERSION + "\\n\\n"
            
            # Create GitHub issue URL (using a placeholder repository)
            repo_url = "https://github.com/nagashankar/NLM"  # Replace with actual repo
            encoded_body = issue_body.replace("\\n", "%0A").replace("#", "%23")
            encoded_title = title.replace(" ", "%20").replace("#", "%23")
            issue_url = repo_url + "/issues/new?title=" + encoded_title + "&body=" + encoded_body
            
            # Create a link for the user to click
            st.success("Feedback prepared! Click the link below to submit on GitHub:")
            st.markdown("[ 🡅 Open GitHub Issue](" + issue_url + ") {target='_blank'}")


def check_for_updates():
    """Check for updates from the GitHub repository (opt-in)"""
    if 'update_check_enabled' not in st.session_state:
        st.session_state.update_check_enabled = True  # Default to enabled
    
    # Allow users to toggle update checking
    update_check_enabled = st.checkbox(
        "Check for updates", 
        value=st.session_state.update_check_enabled,
        key="update_check_toggle"
    )
    
    st.session_state.update_check_enabled = update_check_enabled
    
    if not update_check_enabled:
        return None
    
    try:
        # Using a placeholder repository, please update to your actual repo
        repo_owner = "nagashankar"  # Replace with actual owner
        repo_name = "NLM"  # Replace with actual repo name
        api_url = "https://api.github.com/repos/" + repo_owner + "/" + repo_name + "/releases/latest"
        
        response = requests.get(api_url, timeout=5)
        response.raise_for_status()
        
        latest_release = response.json()
        latest_version = latest_release.get("tag_name", "").lstrip("v")
        
        # Compare with current version
        if latest_version and latest_version != VERSION:
            return {
                "latest_version": latest_version,
                "release_url": latest_release.get("html_url", ""),
                "release_notes": latest_release.get("body", "")
            }
    except Exception as e:
        # Silently fail to avoid disrupting the user experience
        logging.warning("Update check failed: " + str(e))
        return None
    
    return None


def display_changelog_modal(new_version=None):
    """Display changelog modal on version change"""
    if 'last_seen_version' not in st.session_state:
        st.session_state.last_seen_version = None
    
    # Check if there's a version change
    if st.session_state.last_seen_version != VERSION:
        # Show changelog for the new version
        with st.expander("🆕 What's New", expanded=True):
            st.subheader("Version " + VERSION + " - What's New")
            
            # Default changelog
            changelog = '''## Version 1.0.0

### New Features
- Added copy-to-clipboard functionality for responses
- Improved Markdown rendering in chat
- Added feedback form with log collection
- Added update checking (opt-in)
- Added changelog display on version change
- Various bug fixes and improvements

### How to Use
- Click the clipboard icon next to any response to copy it
- Toggle update checking in the settings panel
- Use the feedback form to report issues or suggest features
'''
            
            st.markdown(changelog)
            
            if st.button("Dismiss", key="dismiss_changelog"):
                st.session_state.last_seen_version = VERSION
    else:
        # If there's an update available, show it
        if new_version:
            with st.expander("🎉 New Version Available!", expanded=True):
                st.info("A new version is available: " + new_version['latest_version'])
                st.markdown("[View Release on GitHub](" + new_version['release_url'] + ")")
                if new_version['release_notes']:
                    with st.expander("Release Notes"):
                        st.markdown(new_version['release_notes'])