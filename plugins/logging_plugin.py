def on_ingest(notebook_id, file_path):
    """Called when a file is ingested into a notebook."""
    # Example: Log file ingestion to a CSV file
    import csv
    import os
    from datetime import datetime
    
    log_file = "ingestion_log.csv"
    file_exists = os.path.exists(log_file)
    
    with open(log_file, "a", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        if not file_exists:
            writer.writerow(["timestamp", "notebook_id", "file_path"])
        writer.writerow([datetime.now().isoformat(), notebook_id, file_path])

def on_question(question):
    """Called when a question is asked."""
    # Example: Log questions to a CSV file
    import csv
    import os
    from datetime import datetime
    
    log_file = "question_log.csv"
    file_exists = os.path.exists(log_file)
    
    with open(log_file, "a", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        if not file_exists:
            writer.writerow(["timestamp", "question"])
        writer.writerow([datetime.now().isoformat(), question])

def get_ui_elements():
    """Return UI elements to add to the interface."""
    return [
        {
            "type": "button", 
            "label": "Export Ingestion Log", 
            "action": "export_ingestion_log",
            "location": "sidebar"
        }
    ]

def export_ingestion_log():
    """Export the ingestion log as a downloadable file."""
    import os
    log_file = "ingestion_log.csv"
    if os.path.exists(log_file):
        with open(log_file, "r", encoding="utf-8") as f:
            return f.read()
    return "No ingestion log found."