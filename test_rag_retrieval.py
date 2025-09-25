#!/usr/bin/env python3
\"\"\"
Test script for the enhanced two-stage RAG retrieval system
\"\"\"

import os
import sys
import json
import numpy as np
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.rag import RAG
from src.embedder import Embedder
from src.utils import cosine_similarity


def test_two_stage_retrieval():
    \"\"\"Test the two-stage retrieval system\"\"\"
    print(\"Testing Two-Stage RAG Retrieval System\")
    print(\"=\" * 50)
    
    # Initialize RAG and Embedder
    print(\"Initializing RAG system...\")
    rag = RAG()
    
    # Check if embeddings exist
    if not (os.path.exists('embeds.npy') and os.path.exists('chunks.json')):
        print(\"No existing embeddings found. Creating sample data...\")
        
        # Create sample chunks
        sample_chunks = [
            {\"text\": \"Machine learning is a method of data analysis that automates analytical model building.\"},
            {\"text\": \"Deep learning is a subset of machine learning that uses neural networks with multiple layers.\"},
            {\"text\": \"Natural language processing helps computers understand and interpret human language.\"},
            {\"text\": \"Computer vision enables computers to identify and analyze objects in images.\"},
            {\"text\": \"Reinforcement learning involves training algorithms to make decisions through rewards and penalties.\"},
            {\"text\": \"Artificial intelligence is the simulation of human intelligence in machines.\"},
            {\"text\": \"Neural networks are computing systems inspired by the human brain's structure.\"},
            {\"text\": \"Data science combines statistics, programming, and domain expertise to extract insights.\"},
            {\"text\": \"Big data refers to extremely large datasets that are difficult to process using traditional methods.\"},
            {\"text\": \"Cloud computing provides on-demand access to computing resources over the internet.\"}
        ]
        
        # Initialize embedder and create embeddings
        embedder = Embedder()
        embeddings = embedder.embed_chunks(sample_chunks)
        
        print(f\"Created embeddings for {len(sample_chunks)} chunks\")
    else:
        print(\"Loading existing embeddings...\")
    
    # Test query
    query = \"What is machine learning and how does it work?\"
    print(f\"\\nQuery: {query}\")
    
    # Test the new retrieve_relevant_chunks function
    print(\"\\nPerforming two-stage retrieval...\")
    start_time = time.time()
    relevant_chunks = rag.retrieve_relevant_chunks(query, top_k_coarse=10, top_k_final=5)
    end_time = time.time()
    
    print(f\"Retrieved {len(relevant_chunks)} relevant chunks in {end_time - start_time:.2f} seconds\")
    
    # Display results with relevance scores
    print(\"\\nTop relevant chunks with relevance scores:\")
    for i, chunk in enumerate(relevant_chunks):
        text = chunk.get('text', '')
        # Note: The actual relevance scores would be computed during the retrieval process
        print(f\"{i+1}. {text[:100]}...\" if len(text) > 100 else f\"{i+1}. {text}\")
    
    # Test asking with the retrieved chunks
    print(\"\\nTesting RAG.ask() with automatic retrieval...\")
    response = rag.ask(query)
    print(f\"Response: {response}\")
    
    print(\"\\nTwo-stage retrieval test completed successfully!\")


if __name__ == \"__main__\":
    import time
    test_two_stage_retrieval()