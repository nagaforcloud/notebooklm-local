import numpy as np
import json
import os
from sentence_transformers import SentenceTransformer
from config import EMBEDDING_MODEL_NAME, EMBEDDING_SIZE
from src.utils import cosine_similarity

# Try to import RudraDB, fallback to disk storage if not available
try:
    # Placeholder for RudraDB import - replace with actual import when available
    # import rudra_db
    rudra_db_available = False
except ImportError:
    rudra_db_available = False

class Embedder:
    def __init__(self, model_name=EMBEDDING_MODEL_NAME):
        """Initialize the sentence transformer model"""
        self.model = SentenceTransformer(model_name)
        self.dimension = EMBEDDING_SIZE  # BGE models have 384 dimensions
        self.embeddings = None
        self.chunks = None
        self.storage_type = "disk"  # or "rudra_db"
        
        # Initialize RudraDB if available
        if rudra_db_available:
            try:
                # Initialize RudraDB connection
                # self.db = rudra_db.connect()
                # self.storage_type = "rudra_db"
                pass
            except:
                self.storage_type = "disk"
    
    def embed_chunks(self, chunks):
        """Generate embeddings for text chunks"""
        if not chunks:  # Handle empty input
            self.embeddings = np.array([])  # Return empty array
            self.chunks = []
            
            # Store in RudraDB or disk
            if self.storage_type == "rudra_db":
                self._store_in_rudra_db()
            else:
                self._store_on_disk()
            
            return self.embeddings
            
        texts = [chunk['text'] for chunk in chunks]
        self.embeddings = self.model.encode(texts)
        self.chunks = chunks
        
        # Store in RudraDB or disk
        if self.storage_type == "rudra_db":
            self._store_in_rudra_db()
        else:
            self._store_on_disk()
        
        return self.embeddings
    
    def _store_in_rudra_db(self):
        """Store embeddings in RudraDB"""
        # Placeholder for RudraDB storage implementation
        pass
    
    def _store_on_disk(self):
        """Save embeddings to disk"""
        # Save embeddings as numpy array
        np.save('embeds.npy', self.embeddings)
        
        # Save metadata
        with open('chunks.json', 'w') as f:
            json.dump(self.chunks, f, indent=2)
    
    def _load_from_disk(self):
        """Load embeddings from disk if needed"""
        if self.embeddings is None and os.path.exists('embeds.npy'):
            self.embeddings = np.load('embeds.npy')
            
        if self.chunks is None and os.path.exists('chunks.json'):
            with open('chunks.json', 'r') as f:
                self.chunks = json.load(f)
    
    def retrieve_similar(self, query, top_k=3):
        """Retrieve top_k similar chunks for a query with dynamic context sizing"""
        # Load from disk if needed
        if self.embeddings is None or self.chunks is None:
            self._load_from_disk()
            
        if self.embeddings is None or self.chunks is None or len(self.embeddings) == 0:
            return []  # No embeddings available
        
        # Determine context size based on query complexity
        from src.query_complexity import determine_context_size
        dynamic_top_k = determine_context_size(query)
        
        # Override with session state if available (for UI settings)
        try:
            import streamlit as st
            if hasattr(st.session_state, 'max_context_size'):
                dynamic_top_k = min(dynamic_top_k, st.session_state.max_context_size)
        except:
            pass  # If Streamlit is not available, use dynamic sizing
        
        # Ensure top_k is within reasonable bounds (1-10)
        dynamic_top_k = max(1, min(10, dynamic_top_k))
        
        # Log the decision
        print(f"Query complexity: {dynamic_top_k} → retrieving {dynamic_top_k} chunks")
        
        # Generate query embedding
        query_embedding = self.model.encode(query)
        
        # Calculate similarities
        similarities = []
        for i, embedding in enumerate(self.embeddings):
            sim = cosine_similarity(query_embedding, embedding)
            # Ensure sim is a scalar value
            if hasattr(sim, '__len__') and len(sim) == 1:
                sim = float(sim[0])
            elif hasattr(sim, '__len__') and len(sim) > 1:
                sim = float(sim[0]) if hasattr(sim, '__getitem__') else float(sim)
            else:
                sim = float(sim)
            similarities.append((sim, i))
        
        # Sort by similarity and get top_k
        similarities.sort(key=lambda x: x[0], reverse=True)
        top_indices = [idx for _, idx in similarities[:dynamic_top_k]]
        
        # Return the text of top chunks
        return [self.chunks[i]['text'] for i in top_indices]