import threading
import time
import os
import json
from typing import List, Dict, Any, Optional, Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from src.ingest import ingest_document
from src.error_handler import logger
from config import NOTEBOOKS_DIR
import hashlib
import streamlit as st


class BackgroundProcessor:
    def __init__(self, max_workers=2):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.processing_status = {}  # notebook_id -> processing info
        self.progress_updates = {}  # notebook_id -> {current, total, message}
        self.hash_cache = {}  # cache for input hashing
        self._lock = threading.Lock()  # Thread safety for shared data
    
    def set_progress(self, notebook_id: str, current: int, total: int, message: str):
        """Update progress for a specific notebook"""
        with self._lock:
            self.progress_updates[notebook_id] = {
                'current': current,
                'total': total,
                'message': message
            }
    
    def get_progress(self, notebook_id: str) -> Dict[str, Any]:
        """Get current progress for a notebook"""
        with self._lock:
            return self.progress_updates.get(notebook_id, {
                'current': 0,
                'total': 0,
                'message': 'Not started'
            })
    
    def clear_progress(self, notebook_id: str):
        """Clear progress for a notebook"""
        with self._lock:
            if notebook_id in self.progress_updates:
                del self.progress_updates[notebook_id]
    
    def process_documents_async(self, uploaded_files, notebook_id, embedder, summarizer, progress_callback=None):
        """Process documents asynchronously in background"""
        future = self.executor.submit(
            self._process_documents,
            uploaded_files,
            notebook_id,
            embedder,
            summarizer,
            progress_callback
        )
        return future
    
    def _process_documents(self, uploaded_files, notebook_id, embedder, summarizer, progress_callback=None):
        """Internal method to process documents in background thread"""
        try:
            # Initialize progress
            self.set_progress(notebook_id, 0, len(uploaded_files), "Starting document processing...")
            
            if progress_callback:
                progress_callback(0, len(uploaded_files), "Starting document processing...")
            
            all_chunks = []
            total_files = len(uploaded_files)
            
            for i, uploaded_file in enumerate(uploaded_files):
                # Update progress
                self.set_progress(notebook_id, i, total_files, f"Processing file {i+1}/{total_files}: {uploaded_file.name}")
                
                if progress_callback:
                    progress_callback(i, total_files, f"Processing file {i+1}/{total_files}: {uploaded_file.name}")
                
                # Save temporarily to process
                temp_path = os.path.join("uploads", uploaded_file.name)
                try:
                    with open(temp_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                except Exception as e:
                    error_msg = f"Failed to save temporary file {uploaded_file.name}: {str(e)}"
                    logger.error(error_msg)
                    continue
                
                try:
                    # Process file through ingest pipeline
                    chunks = ingest_document(temp_path, notebook_id)
                    all_chunks.extend(chunks)
                    
                    # Update progress after each file
                    self.set_progress(notebook_id, i+1, total_files, f"Processed {uploaded_file.name}")
                    
                    if progress_callback:
                        progress_callback(i+1, total_files, f"Processed {uploaded_file.name}")
                except Exception as e:
                    error_msg = f"Error processing {uploaded_file.name}: {str(e)}"
                    logger.error(error_msg)
                finally:
                    # Clean up temp file
                    if os.path.exists(temp_path):
                        try:
                            os.remove(temp_path)
                        except Exception as e:
                            logger.warning(f"Failed to clean up temp file {temp_path}: {str(e)}")
            
            if all_chunks:
                # Update progress for embeddings
                self.set_progress(notebook_id, total_files, total_files, "Generating embeddings...")
                
                if progress_callback:
                    progress_callback(total_files, total_files, "Generating embeddings...")
                
                # Generate embeddings
                if embedder:
                    embeddings = embedder.embed_chunks(all_chunks)
                
                # Update progress for summary
                self.set_progress(notebook_id, total_files, total_files, "Generating summary...")
                
                if progress_callback:
                    progress_callback(total_files, total_files, "Generating summary...")
                
                # Generate summary
                if summarizer:
                    summary = summarizer.summarize_chunks(all_chunks)
                    
                    # Final update
                    self.set_progress(notebook_id, total_files, total_files, "Processing complete!")
                    
                    if progress_callback:
                        progress_callback(total_files, total_files, "Processing complete!")
                
                return {
                    'success': True,
                    'chunks': all_chunks,
                    'summary': summary if 'summary' in locals() else ""
                }
            else:
                return {
                    'success': False,
                    'error': 'No chunks were generated from the documents.'
                }
                
        except Exception as e:
            logger.error(f"Error in background document processing: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def hash_string(self, text: str) -> str:
        """Create a hash for a given string"""
        return hashlib.sha256(text.encode()).hexdigest()


# Global instance of background processor
background_processor = BackgroundProcessor()


from functools import lru_cache

# Global cache for RAG responses with max 50 entries
@lru_cache(maxsize=50)
def _rag_cache(cache_key: str, rag_instance, prompt: str, relevant_chunks: List[Dict], adapt_style: bool):
    """Internal function to cache RAG responses"""
    return rag_instance.ask(prompt, relevant_chunks, adapt_style)

def cached_rag_ask(rag_instance, prompt: str, relevant_chunks: List[Dict], adapt_style: bool):
    """Cache RAG responses based on input hash with LRU cache (max 50 entries)"""
    # Create a string representation of the inputs for hashing
    chunks_str = "".join([str(chunk) for chunk in relevant_chunks])
    cache_key = background_processor.hash_string(f"{prompt}:{chunks_str}:{adapt_style}")
    
    return _rag_cache(cache_key, rag_instance, prompt, relevant_chunks, adapt_style)



# Global cache for RAG responses with confidence scores
@lru_cache(maxsize=50)
def _rag_confidence_cache(cache_key: str, rag_instance, prompt: str, relevant_chunks: List[Dict], adapt_style: bool):
    """Internal function to cache RAG responses with confidence scores"""
    return rag_instance.ask_with_confidence(prompt, relevant_chunks)

def cached_rag_ask_with_confidence(rag_instance, prompt: str, relevant_chunks: List[Dict], adapt_style: bool):
    """Cache RAG responses with confidence scores based on input hash with LRU cache (max 50 entries)"""
    # Create a string representation of the inputs for hashing
    chunks_str = "".join([str(chunk) for chunk in relevant_chunks])
    cache_key = background_processor.hash_string(f"{prompt}:{chunks_str}:{adapt_style}:confidence")
    
    return _rag_confidence_cache(cache_key, rag_instance, prompt, relevant_chunks, adapt_style)


def prewarm_llm(rag_instance):
    """Pre-warm LLM on startup with a dummy call to reduce cold-start latency"""
    try:
        # Make a dummy call to initialize the LLM
        dummy_response = rag_instance.ask("What is the purpose of life?", [], False)
        logger.info("LLM pre-warming completed successfully")
        return True
    except Exception as e:
        logger.error(f"LLM pre-warming failed: {e}")
        return False