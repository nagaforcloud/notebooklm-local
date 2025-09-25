import json
import os
from config import NOTEBOOKS_DIR

def generate_graph_html(notebook_id):
    """
    Generate HTML visualization for the knowledge graph.
    """
    # Load graph data
    notebook_path = os.path.join(NOTEBOOKS_DIR, notebook_id)
    graph_file = os.path.join(notebook_path, "graph.json")
    
    if not os.path.exists(graph_file):
        # Return a simple HTML page with a message
        return """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Knowledge Graph</title>
            <style>
                body { font-family: Arial, sans-serif; text-align: center; padding: 50px; }
                .message { 
                    background-color: #f0f8ff; 
                    border: 1px solid #4299e1; 
                    border-radius: 5px; 
                    padding: 20px; 
                    margin: 20px auto; 
                    max-width: 500px;
                }
            </style>
        </head>
        <body>
            <div class="message">
                <h2>Knowledge Graph</h2>
                <p>No knowledge graph data found for this notebook.</p>
                <p>Upload documents to generate a knowledge graph.</p>
            </div>
        </body>
        </html>
        """
    
    try:
        with open(graph_file, 'r') as f:
            graph_data = json.load(f)
    except Exception as e:
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Knowledge Graph</title>
            <style>
                body {{ font-family: Arial, sans-serif; text-align: center; padding: 50px; }}
                .message {{ 
                    background-color: #fff5f5; 
                    border: 1px solid #e53e3e; 
                    border-radius: 5px; 
                    padding: 20px; 
                    margin: 20px auto; 
                    max-width: 500px;
                }}
            </style>
        </head>
        <body>
            <div class="message">
                <h2>Knowledge Graph</h2>
                <p>Error loading graph data: {str(e)}</p>
            </div>
        </body>
        </html>
        """
    
    # Read the template HTML file
    template_path = os.path.join(os.path.dirname(__file__), "graph_viz.html")
    with open(template_path, 'r') as f:
        html_template = f.read()
    
    # Convert graph data to JSON string
    graph_json = json.dumps(graph_data)
    
    # Replace placeholder with actual data
    html_content = html_template.replace("{{GRAPH_DATA}}", graph_json)
    
    return html_content

def get_graph_entities(notebook_id):
    """
    Get all unique entities from the knowledge graph.
    """
    notebook_path = os.path.join(NOTEBOOKS_DIR, notebook_id)
    graph_file = os.path.join(notebook_path, "graph.json")
    
    if not os.path.exists(graph_file):
        return []
    
    try:
        with open(graph_file, 'r') as f:
            graph_data = json.load(f)
        
        entities = set()
        for triple in graph_data:
            entities.add(triple['s'])
            entities.add(triple['o'])
        
        return sorted(list(entities))
    except Exception:
        return []

def search_graph_entities(notebook_id, search_term):
    """
    Search for entities in the knowledge graph.
    """
    notebook_path = os.path.join(NOTEBOOKS_DIR, notebook_id)
    graph_file = os.path.join(notebook_path, "graph.json")
    
    if not os.path.exists(graph_file):
        return []
    
    try:
        with open(graph_file, 'r') as f:
            graph_data = json.load(f)
        
        # Find triples related to the search term
        related_triples = []
        search_term_lower = search_term.lower()
        
        for triple in graph_data:
            if (search_term_lower in triple['s'].lower() or 
                search_term_lower in triple['o'].lower() or
                search_term_lower in triple['p'].lower()):
                related_triples.append(triple)
        
        return related_triples
    except Exception:
        return []