import re
from typing import Dict, List


def determine_context_size(query: str) -> int:
    """
    Returns number of chunks to retrieve (1–5)
    Rules:
    - < 5 words → 1
    - Contains 'compare', 'contrast', 'vs' → 4
    - Contains 'why', 'how does', 'explain' → 3
    - Mentions ≥2 documents/people → +1 per extra entity
    - Max: 5
    """
    if not query or not isinstance(query, str):
        return 1
    
    # Normalize the query text
    query_lower = query.lower().strip()
    
    # Count words in the query
    words = query_lower.split()
    word_count = len(words)
    
    # If query has less than 5 words, return 1
    if word_count < 5:
        return 1
    
    # Start with a base size based on initial word count
    context_size = 2  # Base size for queries with 5+ words
    
    # Check for comparative terms (compare, contrast, vs) - these require more context
    comparative_terms = ['compare', 'contrast', 'vs', 'versus']
    if any(term in query_lower for term in comparative_terms):
        context_size = max(context_size, 4)  # Boost to at least 4 for comparative queries
    
    # Check for explanatory terms (why, how does, explain) - these require moderate context
    explanatory_terms = ['why', 'how does', 'explain', 'describe', 'elaborate']
    if any(term in query_lower for term in explanatory_terms):
        context_size = max(context_size, 3)  # Boost to at least 3 for explanatory queries
    
    # Count entities (documents, people, named entities)
    # This is a simplified approach - in practice, you might want to use NER
    # For now, we'll look for common patterns that suggest multiple entities
    
    # Count quoted phrases (likely entity/document names)
    quoted_phrases = len(re.findall(r'["\'][^"\']*["\']', query))
    
    # Count capitalized words (likely names of people/documents)
    capitalized_words = len(re.findall(r'\b[A-Z][a-z]+\b', query))
    
    # Count mentions of documents/people
    document_terms = ['document', 'file', 'notebook', 'book', 'paper', 'article', 'report']
    document_mentions = sum(1 for term in document_terms if term in query_lower)
    
    # Count mentions of people
    people_terms = ['person', 'people', 'author', 'writer', 'expert', 'scientist', 'researcher']
    people_mentions = sum(1 for term in people_terms if term in query_lower)
    
    # Total potential entities
    potential_entities = quoted_phrases + document_mentions + people_mentions
    
    # If 2 or more entities are detected, increase context size
    if potential_entities >= 2:
        # Add 1 per extra entity beyond the first
        extra_entities = potential_entities - 1
        context_size = min(5, context_size + extra_entities)
    
    # Ensure context size is between 1 and 5
    context_size = max(1, min(5, context_size))
    
    return context_size