# Plugin System Documentation

## Overview
NotebookLM supports a lightweight plugin system that allows users to extend functionality through custom Python modules.

## Plugin Structure
Plugins are Python files located in the `plugins/` directory. Each plugin must implement three required functions:

```python
def on_ingest(notebook_id, file_path):
    """Called when a file is ingested into a notebook."""
    # Your code here
    pass

def on_question(question):
    """Called when a question is asked."""
    # Your code here
    pass

def get_ui_elements():
    """Return UI elements to add to the interface."""
    return [
        {
            "type": "button", 
            "label": "Button Label", 
            "action": "function_name",
            "location": "sidebar"  # or "chat_toolbar"
        }
    ]
```

## Plugin Functions

### Required Functions

1. **`on_ingest(notebook_id, file_path)`**
   - Called when a file is ingested into a notebook
   - `notebook_id`: UUID of the notebook
   - `file_path`: Path to the ingested file

2. **`on_question(question)`**
   - Called when a question is asked
   - `question`: The question text

3. **`get_ui_elements()`**
   - Returns a list of UI elements to add to the interface
   - Supported element types: buttons
   - Locations: "sidebar" or "chat_toolbar"

### Optional Functions
Any additional functions can be added to implement custom actions triggered by UI elements.

## Example Plugin

### plugins/export_to_reminders.py
```python
def on_ingest(notebook_id, file_path):
    """Called when a file is ingested into a notebook."""
    # This plugin doesn't need to do anything on ingest
    pass

def on_question(question):
    """Called when a question is asked."""
    # Check if the question is about reminders or tasks
    question_lower = question.lower()
    if any(keyword in question_lower for keyword in ["remind me", "task", "todo", "schedule"]):
        # Extract potential reminder text
        return {"potential_reminder": question}

def get_ui_elements():
    """Return UI elements to add to the interface."""
    return [
        {
            "type": "button", 
            "label": "Create Reminder", 
            "action": "create_reminder_dialog",
            "location": "chat_toolbar"
        }
    ]

def create_reminder_dialog():
    """Show dialog to create a reminder."""
    # In a real implementation, this would show a UI dialog
    return {
        "dialog": True,
        "title": "Create Reminder",
        "fields": [
            {"name": "title", "type": "text", "label": "Reminder Title"},
            {"name": "notes", "type": "textarea", "label": "Notes"},
            {"name": "date", "type": "date", "label": "Date"},
            {"name": "time", "type": "time", "label": "Time"}
        ]
    }
```

## Enabling Plugins

To enable the plugin system, set `ENABLE_PLUGINS = True` in `config.py`:

```python
# config.py
ENABLE_PLUGINS = True  # Set to True to enable plugin system
```

## Security Considerations

⚠️ **WARNING**: Plugins execute arbitrary Python code and can potentially harm your system. Only enable plugins from trusted sources.

### Best Practices
1. Review all plugin code before enabling
2. Only use plugins from reputable sources
3. Keep plugins updated
4. Disable plugins when not in use

## Plugin Distribution

Plugins can be distributed as standalone `.py` files and placed in the `plugins/` directory.

## Troubleshooting

### Plugin Not Loading
1. Check that the plugin implements all required functions
2. Verify the plugin file ends with `.py`
3. Check the console for error messages

### Plugin Actions Not Working
1. Ensure the action function exists and is callable
2. Check the console for error messages
3. Verify the plugin is properly loaded

## API Reference

### PluginManager
The global `plugin_manager` instance provides the following methods:

- `call_hook(hook_name, *args, **kwargs)`: Call a specific hook on all plugins
- `get_all_ui_elements()`: Get UI elements from all plugins
- `execute_plugin_action(plugin_name, action, *args, **kwargs)`: Execute a specific action
- `get_loaded_plugins()`: Get list of loaded plugin names
- `is_plugin_enabled()`: Check if plugins are enabled