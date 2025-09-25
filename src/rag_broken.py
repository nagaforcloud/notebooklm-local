from llama_cpp import Llama
from config import (
    MODEL_PATH, 
    MODEL_N_CTX, 
    MODEL_N_THREADS, 
    MODEL_N_GPU_LAYERS,
    MODEL_ROPE_SCALING,
    EMBEDDING_MODEL_NAME
)
from src.you_model import you_model
from src.embedder import Embedder
from src.utils import cosine_similarity
import sys
import hashlib
import time
from typing import List, Dict, Any, Optional
import threading


class RAG:
    def __init__(self):
        """Initialize RAG with LLM"""
        self.llm = None
        self.embedder = Embedder()
        self._load_model()
        
        # Initialize cache for re-ranking scores
        self.rerank_cache = {}
        self.cache_lock = threading.Lock()
        # Cache timeout in seconds (1 hour)
        self.CACHE_TIMEOUT = 3600

    def _is_cache_valid(self, timestamp: float) -> bool:
        """Check if cache entry is still valid"""
        return time.time() - timestamp < self.CACHE_TIMEOUT

    def _get_cache_key(self, query_hash: str, chunk_id: str) -> str:
        """Generate cache key from query hash and chunk id"""
        return f"{query_hash}:{chunk_id}"

    def _get_query_hash(self, query: str) -> str:
        """Generate hash for query"""
        return hashlib.md5(query.encode()).hexdigest()

    def _get_chunk_id(self, chunk: Dict[str, Any]) -> str:
        """Generate unique ID for a chunk"""
        # Using content hash as chunk ID
        content = chunk.get('text', '') if isinstance(chunk, dict) else str(chunk)
        return hashlib.md5(content.encode()).hexdigest()

    def _rank_chunk_relevance(self, query: str, chunk_text: str) -> Optional[int]:
        """Ask the LLM to rank the relevance of a chunk to the query (1-5 scale)"""
        if not self.llm:
            return 3  # Default relevance if LLM is not available
        
        ranking_prompt = f"""On a scale of 1–5, how relevant is this passage to answering '{query}'? Only return the number.

Passage: {chunk_text}"""
        
        try:\n            response = self.llm(\n                ranking_prompt,\n                max_tokens=10,\n                stop=[\"\\n\", \".\", \" \", \")\", \")\"],\n                echo=False,\n                stream=False\n            )\n            \n            if isinstance(response, dict) and \"choices\" in response:\n                answer = response[\"choices\"][0][\"text\"].strip()
                
                # Extract the number from the response
                for char in answer:
                    if char.isdigit():
                        score = int(char)
                        # Ensure the score is within 1-5 range
                        return max(1, min(5, score))
                
                # If no digit found, return default score
                return 3
            else:
                return 3  # Default score if response format is unexpected
        except Exception as e:
            print(f"Error during re-ranking: {str(e)}")
            return 3  # Default score if there's an error

    def retrieve_relevant_chunks(self, query: str, top_k_coarse=10, top_k_final=5) -> List[dict]:
        """Two-stage retrieval: coarse filtering followed by fine ranking with local LLM
        
        Args:
            query: The query string
            top_k_coarse: Number of chunks to retrieve in coarse filtering stage
            top_k_final: Number of chunks to return after fine ranking
            
        Returns:
            List of top relevant chunks with metadata
        """
        # Load embeddings if needed
        if self.embedder.embeddings is None or self.embedder.chunks is None:
            self.embedder._load_from_disk()
        
        if self.embedder.embeddings is None or self.embedder.chunks is None or len(self.embedder.embeddings) == 0:
            return []  # No embeddings available
        
        # Generate query embedding
        query_embedding = self.embedder.model.encode(query)
        
        # Stage 1: Coarse filtering using cosine similarity
        similarities = []
        for i, embedding in enumerate(self.embedder.embeddings):
            sim = cosine_similarity(query_embedding, embedding)
            # Ensure sim is a scalar value
            if hasattr(sim, '__len__') and len(sim) == 1:
                sim = float(sim[0])
            elif hasattr(sim, '__len__') and len(sim) > 1:
                sim = float(sim[0]) if hasattr(sim, '__getitem__') else float(sim)
            else:
                sim = float(sim)
            similarities.append((sim, i))
        
        # Sort by similarity and get top_k_coarse
        similarities.sort(key=lambda x: x[0], reverse=True)
        top_coarse_indices = [idx for _, idx in similarities[:top_k_coarse]]
        
        # Get the coarse chunks
        coarse_chunks = []
        for i in top_coarse_indices:
            chunk = self.embedder.chunks[i] if i < len(self.embedder.chunks) else None
            if chunk is not None:
                chunk_with_idx = chunk.copy()
                chunk_with_idx['original_idx'] = i  # Keep track of original index for metadata
                coarse_chunks.append(chunk_with_idx)
        
        # Stage 2: Fine ranking with local LLM
        query_hash = self._get_query_hash(query)
        reranked_results = []
        
        for chunk in coarse_chunks:
            chunk_id = self._get_chunk_id(chunk)
            cache_key = self._get_cache_key(query_hash, chunk_id)
            
            # Check cache first
            with self.cache_lock:
                if cache_key in self.rerank_cache:
                    cached_result, timestamp = self.rerank_cache[cache_key]
                    if self._is_cache_valid(timestamp):
                        score = cached_result
                    else:
                        # Cache expired, remove it
                        del self.rerank_cache[cache_key]
                        score = self._rank_chunk_relevance(query, chunk.get('text', ''))
                        # Add to cache
                        self.rerank_cache[cache_key] = (score, time.time())
                else:
                    score = self._rank_chunk_relevance(query, chunk.get('text', ''))
                    # Add to cache
                    self.rerank_cache[cache_key] = (score, time.time())
            
            reranked_results.append((score, chunk))
        
        # Sort by score in descending order and return top_k_final
        reranked_results.sort(key=lambda x: x[0], reverse=True)
        
        # Return top_k_final chunks (but no more than what's available)
        final_chunk_count = min(top_k_final, len(reranked_results))
        
        # Return the top chunks (removing the scores)
        return [chunk for _, chunk in reranked_results[:final_chunk_count]]

    def _load_model(self):
        """Load the GGUF model with Qwen-3 specific settings"""
        try:
            # Configure model parameters for Qwen-3
            model_params = {
                \"model_path\": MODEL_PATH,
                \"n_ctx\": MODEL_N_CTX,
                \"n_threads\": MODEL_N_THREADS,
                \"n_gpu_layers\": MODEL_N_GPU_LAYERS,
                \"verbose\": False
            }
            
            # Add rope scaling if enabled
            if MODEL_ROPE_SCALING:
                model_params[\"rope_scaling_type\"] = 2  # Linear scaling
            
            self.llm = Llama(**model_params)
        except Exception as e:
            print(f\"Error loading model from {MODEL_PATH}: {str(e)}\")
            print(\"Please check the model path in config.py\")
            self.llm = None
    
    def ask(self, question: str, context_chunks: list = None, adapt_to_style: bool = False) -> str:
        """Ask a question using the provided context chunks or retrieve them automatically"""
        if not self.llm:
            return \"Error: Model not loaded. Please check the model path in config.py\"
        
        # If no context chunks provided, retrieve them using two-stage retrieval
        if context_chunks is None:
            retrieved_chunks = self.retrieve_relevant_chunks(question, top_k_coarse=10, top_k_final=5)
            context_chunks = [chunk.get('text', '') for chunk in retrieved_chunks]
        
        try:
            # Log the question
            you_model.log_question(question)
            
            # Combine context chunks
            context = \"\\n\\n\".join(context_chunks)
            
            # Build base prompt
            prompt_parts = [
                \"《system\",
                \"You are a helpful assistant that answers questions based on the provided context.\"
            ]
            
            # Add personalized modifiers if enabled
            if adapt_to_style:
                modifiers = you_model.get_personalized_prompt_modifiers()
                if modifiers:
                    prompt_parts.append(\"Special instructions: \" + \" \".join(modifiers))
            
            prompt_parts.extend([
                \"》\",
                f\"《user\",
                f\"Using only the context below, answer the question.\",
                f\"Context:\",
                f\"{context}\",
                f\"Question: {question}\",
                f\"》\",
                f\"《assistant\"
            ])
            
            prompt = \"\\n\".join(prompt_parts)
            
            # Generate response
            response = self.llm(
                prompt,
                max_tokens=512,
                stop=[\"》\"],
                echo=False,
                stream=False
            )
            
            # Extract and return the response text
            if isinstance(response, dict) and \"choices\" in response:
                answer = response[\"choices\"][0][\"text\"].strip()
                
                # Update topic clustering periodically
                if len(you_model.profile[\"questions_asked\"]) % 5 == 0:  # Every 5 questions
                    you_model.cluster_topics()
                
                return answer
            else:
                return str(response)
                
        except Exception as e:
            return f\"Error generating response: {str(e)}\"

    def ask_stream(self, question: str, context_chunks: list = None, adapt_to_style: bool = False):
        \"\"\"Ask a question and stream the response token by token\"\"\"
        if not self.llm:
            yield \"Error: Model not loaded. Please check the model path in config.py\"
            return
        
        # If no context chunks provided, retrieve them using two-stage retrieval
        if context_chunks is None:
            retrieved_chunks = self.retrieve_relevant_chunks(question, top_k_coarse=10, top_k_final=5)
            context_chunks = [chunk.get('text', '') for chunk in retrieved_chunks]
        
        try:
            # Log the question
            you_model.log_question(question)
            
            # Combine context chunks
            context = \"\\n\\n\".join(context_chunks)
            
            # Build base prompt
            prompt_parts = [
                \"《system\",
                \"You are a helpful assistant that answers questions based on the provided context.\"
            ]
            
            # Add personalized modifiers if enabled
            if adapt_to_style:
                modifiers = you_model.get_personalized_prompt_modifiers()
                if modifiers:
                    prompt_parts.append(\"Special instructions: \" + \" \".join(modifiers))
            
            prompt_parts.extend([
                \"》\",
                f\"《user\",
                f\"Using only the context below, answer the question.\",
                f\"Context:\",
                f\"{context}\",
                f\"Question: {question}\",
                f\"》\",
                f\"《assistant\"
            ])
            
            prompt = \"\\n\".join(prompt_parts)
            
            # Generate response with streaming
            stream = self.llm(
                prompt,
                max_tokens=512,
                stop=[\"》\"],
                echo=False,
                stream=True
            )
            
            # Yield each token as it's generated
            for output in stream:
                if \"choices\" in output and len(output[\"choices\"]) > 0:
                    token = output[\"choices\"][0].get(\"text\", \"\")
                    if token:
                        yield token
            
            # Update topic clustering periodically
            if len(you_model.profile[\"questions_asked\"]) % 5 == 0:  # Every 5 questions
                you_model.cluster_topics()
                
        except Exception as e:
            yield f\"Error generating response: {str(e)}\"