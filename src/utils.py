import re
import string
import numpy as np

def clean_text(text):
    """Clean and normalize text"""
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove leading/trailing whitespace
    text = text.strip()
    return text

def cosine_similarity(vec1, vec2):
    """Calculate cosine similarity between two vectors"""
    return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))

def estimate_token_count(text):
    """Roughly estimate token count (1 token ~ 4 characters)"""
    return len(text) // 4

def format_source_filename(filename):
    """Format filename for display"""
    # Remove extension
    name = '.'.join(filename.split('.')[:-1]) if '.' in filename else filename
    # Replace underscores and hyphens with spaces
    name = name.replace('_', ' ').replace('-', ' ')
    # Capitalize first letter
    return name.capitalize()