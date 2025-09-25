import os
import re
import yaml
from datetime import datetime

def parse_markdown_links(content):
    """
    Parse markdown links in the format [[Note]] or [[Note|Alias]]
    Returns a list of link targets
    """
    # Pattern to match [[Note]] or [[Note|Alias]]
    link_pattern = r'\[\[([^\]]+?)(?:\|[^\]]+)?\]\]'
    matches = re.findall(link_pattern, content)
    return matches

def extract_yaml_frontmatter(content):
    """
    Extract YAML frontmatter from markdown content
    Returns frontmatter dict and content without frontmatter
    """
    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 3:
            try:
                frontmatter = yaml.safe_load(parts[1])
                content_without_frontmatter = parts[2].strip()
                return frontmatter, content_without_frontmatter
            except Exception as e:
                print(f"Error parsing YAML frontmatter: {e}")
    return {}, content

def create_yaml_frontmatter(frontmatter_dict):
    """
    Create YAML frontmatter string from dictionary
    """
    if not frontmatter_dict:
        return ""
    
    yaml_str = yaml.dump(frontmatter_dict, default_flow_style=False, allow_unicode=True)
    return "---\n" + yaml_str + "---\n\n"

def create_obsidian_note(title, content, frontmatter=None, backlink=None):
    """
    Create a new Obsidian note with YAML frontmatter
    """
    if frontmatter is None:
        frontmatter = {}
    
    # Add creation date if not present
    if "created" not in frontmatter:
        frontmatter["created"] = datetime.now().strftime("%Y-%m-%d")
    
    # Create the note content
    note_content = create_yaml_frontmatter(frontmatter)
    note_content += content
    
    # Add backlink if specified
    if backlink:
        note_content += f"\n\n← [[{backlink}]]"
    
    return note_content

def save_obsidian_note(note_title, content, vault_path):
    """
    Save a note to the Obsidian vault
    """
    # Ensure vault path exists
    os.makedirs(vault_path, exist_ok=True)
    
    # Create filename (replace invalid characters)
    filename = re.sub(r'[<>:"/\\|?*]', '_', note_title) + ".md"
    file_path = os.path.join(vault_path, filename)
    
    # Write the note
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return file_path
    except Exception as e:
        print(f"Error saving note {filename}: {e}")
        return None

def scan_vault_for_notes(vault_path, extensions=None, ignored_files=None):
    """
    Scan the Obsidian vault for markdown notes
    Returns a list of file paths
    """
    if extensions is None:
        extensions = [".md"]
    
    if ignored_files is None:
        ignored_files = [".obsidian", ".git", ".DS_Store"]
    
    if not os.path.exists(vault_path):
        return []
    
    notes = []
    for root, dirs, files in os.walk(vault_path):
        # Remove ignored directories
        dirs[:] = [d for d in dirs if d not in ignored_files]
        
        for file in files:
            # Skip ignored files
            if file in ignored_files:
                continue
                
            # Check file extension
            if any(file.endswith(ext) for ext in extensions):
                file_path = os.path.join(root, file)
                notes.append(file_path)
    
    return notes

def read_markdown_note(file_path):
    """
    Read a markdown note and extract content and metadata
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extract frontmatter
        frontmatter, content_without_frontmatter = extract_yaml_frontmatter(content)
        
        # Extract links
        links = parse_markdown_links(content)
        
        return {
            "path": file_path,
            "frontmatter": frontmatter,
            "content": content_without_frontmatter,
            "links": links,
            "modified_time": os.path.getmtime(file_path)
        }
    except Exception as e:
        print(f"Error reading note {file_path}: {e}")
        return None