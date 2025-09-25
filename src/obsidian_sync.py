import os
import json
import yaml
from datetime import datetime
from config import ROOT_DIR
from src.markdown_utils import scan_vault_for_notes, read_markdown_note, create_obsidian_note, save_obsidian_note

# Default Obsidian sync settings
DEFAULT_OBSIDIAN_SETTINGS = {
    "vault_path": os.path.expanduser("~/Documents/Obsidian"),
    "enabled": False,
    "sync_on_startup": True,
    "auto_save_summaries": False,
    "parse_links": True,
    "create_backlinks": True,
    "last_sync": None,
    "file_extensions": [".md"],
    "ignored_files": [".obsidian", ".git", ".DS_Store"]
}

OBSIDIAN_SETTINGS_FILE = os.path.join(ROOT_DIR, "settings", "obsidian_sync.json")

class ObsidianSyncManager:
    def __init__(self):
        """Initialize Obsidian sync manager with settings."""
        self.settings = self._load_or_create_settings()
        self._ensure_settings_directory()
    
    def _ensure_settings_directory(self):
        """Ensure the settings directory exists."""
        settings_dir = os.path.join(ROOT_DIR, "settings")
        os.makedirs(settings_dir, exist_ok=True)
    
    def _load_or_create_settings(self):
        """Load existing settings or create default ones."""
        if os.path.exists(OBSIDIAN_SETTINGS_FILE):
            try:
                with open(OBSIDIAN_SETTINGS_FILE, 'r') as f:
                    settings = json.load(f)
                # Ensure all required fields exist
                for key in DEFAULT_OBSIDIAN_SETTINGS:
                    if key not in settings:
                        settings[key] = DEFAULT_OBSIDIAN_SETTINGS[key]
                return settings
            except Exception as e:
                print(f"Error loading Obsidian settings: {e}")
                return DEFAULT_OBSIDIAN_SETTINGS.copy()
        else:
            self._save_settings(DEFAULT_OBSIDIAN_SETTINGS)
            return DEFAULT_OBSIDIAN_SETTINGS.copy()
    
    def _save_settings(self, settings=None):
        """Save settings to file."""
        if settings is None:
            settings = self.settings
        
        try:
            with open(OBSIDIAN_SETTINGS_FILE, 'w') as f:
                json.dump(settings, f, indent=2)
        except Exception as e:
            print(f"Error saving Obsidian settings: {e}")
    
    def update_settings(self, new_settings):
        """Update settings with new values."""
        self.settings.update(new_settings)
        self._save_settings()
    
    def get_vault_path(self):
        """Get the configured vault path."""
        return os.path.expanduser(self.settings["vault_path"])
    
    def is_enabled(self):
        """Check if Obsidian sync is enabled."""
        return self.settings["enabled"]
    
    def should_sync_on_startup(self):
        """Check if sync should run on startup."""
        return self.settings["sync_on_startup"] and self.settings["enabled"]
    
    def get_last_sync_time(self):
        """Get the last sync timestamp."""
        return self.settings["last_sync"]
    
    def set_last_sync_time(self, timestamp=None):
        """Set the last sync timestamp."""
        if timestamp is None:
            timestamp = datetime.now().isoformat()
        self.settings["last_sync"] = timestamp
        self._save_settings()
    
    def scan_vault_for_new_notes(self):
        """
        Scan the vault for new markdown notes and ingest them into notebooks.
        Returns list of new notes found.
        """
        if not self.is_enabled():
            return []
        
        vault_path = self.get_vault_path()
        if not os.path.exists(vault_path):
            return []
        
        # Get all markdown files
        from src.markdown_utils import scan_vault_for_notes
        md_files = scan_vault_for_notes(vault_path)
        
        # TODO: Implement logic to track which files have been processed
        # For now, we'll just return the list of files
        return md_files
    
    def save_summary_as_note(self, summary, title, source_file=None, tags=None):
        """
        Save a summary as a new Obsidian note with YAML frontmatter.
        """
        if not self.is_enabled():
            return None
        
        # Create frontmatter
        frontmatter = {
            "created": datetime.now().strftime("%Y-%m-%d"),
            "tags": tags or ["ai", "summary"]
        }
        
        if source_file:
            frontmatter["source"] = source_file
        
        # Create note content
        from src.markdown_utils import create_obsidian_note, save_obsidian_note
        note_content = create_obsidian_note(
            title=title,
            content=summary,
            frontmatter=frontmatter,
            backlink=source_file if self.settings["create_backlinks"] and source_file else None
        )
        
        # Save the note
        note_title = f"AI-Summary-{title}"
        file_path = save_obsidian_note(note_title, note_content, self.get_vault_path())
        
        return file_path

# Global instance
obsidian_sync = ObsidianSyncManager()