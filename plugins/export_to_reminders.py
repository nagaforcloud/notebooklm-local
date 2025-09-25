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
    # For now, we'll just return a placeholder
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