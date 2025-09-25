from llama_cpp import Llama
from config import (
    MODEL_PATH, 
    MODEL_N_CTX, 
    MODEL_N_THREADS, 
    MODEL_N_GPU_LAYERS,
    MODEL_ROPE_SCALING
)
from typing import Tuple, Dict, Any
import sys

class RAG:
    def __init__(self):
        """Initialize RAG with LLM"""
        self.llm = None
        self._load_model()
    
    def _load_model(self):
        """Load the GGUF model with Qwen-3 specific settings"""
        try:
            # Configure model parameters for Qwen-3
            model_params = {
                "model_path": MODEL_PATH,
                "n_ctx": MODEL_N_CTX,
                "n_threads": MODEL_N_THREADS,
                "n_gpu_layers": MODEL_N_GPU_LAYERS,
                "verbose": False
            }
            
            # Add rope scaling if enabled
            if MODEL_ROPE_SCALING:
                model_params["rope_scaling_type"] = 2  # Linear scaling
            
            self.llm = Llama(**model_params)
        except Exception as e:
            print(f"Error loading model from {MODEL_PATH}: {str(e)}")
            print("Please check the model path in config.py")
            self.llm = None
    
    def ask(self, question: str, context_chunks: list) -> str:
        """Ask a question using the provided context chunks"""
        if not self.llm:
            return "Error: Model not loaded. Please check the model path in config.py"
        
        try:
            # Combine context chunks
            context = "\n\n".join(context_chunks)
            
            # Format prompt for Qwen-3 (using 《 and 》 tokens)
            prompt = f"《system\nYou are a helpful assistant that answers questions based on the provided context.》\n《user\nUsing only the context below, answer concisely.\n\nContext:\n{context}\n\nQuestion: {question}》\n《assistant\n"
            
            # Get performance monitor
            perf_monitor = get_performance_monitor()
            
            # Start timing the operation
            import time
            start_time = time.time()
            
            # Generate response
            response = self.llm(
                prompt,
                max_tokens=512,
                stop=["》"],
                echo=False,
                stream=False
            )
            
            # Check elapsed time and log if needed
            elapsed_time = time.time() - start_time
            if elapsed_time > 8:  # If more than 8 seconds, log as "slow"
                perf_monitor.logger.info(f"Query processing took {elapsed_time:.2f} seconds (slow)")
            
            # Extract and return the response text
            if isinstance(response, dict) and "choices" in response:
                answer = response["choices"][0]["text"].strip()
                
                # Check for ethical content before returning
                needs_warning, warning_message = self._check_ethical_content(answer)
                if needs_warning:
                    return f"{answer}\n\n{warning_message}"
                return answer
            else:
                answer = str(response)
                
                # Check for ethical content before returning
                needs_warning, warning_message = self._check_ethical_content(answer)
                if needs_warning:
                    return f"{answer}\n\n{warning_message}"
                return answer
            
        except Exception as e:
            # Log the error with timing info if available
            if 'start_time' in locals():
                elapsed_time = time.time() - start_time
                get_performance_monitor().logger.error(f"Query failed after {elapsed_time:.2f} seconds: {str(e)}")
            return f"Error generating response: {str(e)}"

    def ask_stream(self, question: str, context_chunks: list):
        """Ask a question and stream the response token by token"""
        if not self.llm:
            yield "Error: Model not loaded. Please check the model path in config.py"
            return
        
        try:
            # Combine context chunks
            context = "\n\n".join(context_chunks)
            
            # Format prompt for Qwen-3 (using 《 and 》 tokens)
            prompt = f"《system\nYou are a helpful assistant that answers questions based on the provided context.》\n《user\nUsing only the context below, answer concisely.\n\nContext:\n{context}\n\nQuestion: {question}》\n《assistant\n"
            
            # Generate response with streaming
            stream = self.llm(
                prompt,
                max_tokens=512,
                stop=["》"],
                echo=False,
                stream=True
            )
            
            # Yield each token as it's generated
            for output in stream:
                if "choices" in output and len(output["choices"]) > 0:
                    token = output["choices"][0].get("text", "")
                    if token:
                        yield token
                        
        except Exception as e:
            yield f"Error generating response: {str(e)}"

# Create a global performance monitor instance
performance_monitor = None

def get_performance_monitor():
    global performance_monitor
    if performance_monitor is None:
        from src.utils import PerformanceMonitor
        performance_monitor = PerformanceMonitor()
    return performance_monitor

    def _check_ethical_content(self, answer: str) -> Tuple[bool, str]:
        """
        Check if answer contains unsupported claims (e.g., medical advice).
        
        Args:
            answer: The generated answer to check
            
        Returns:
            Tuple of (needs_warning, warning_message)
        """
        import re
        
        # Define patterns that indicate potentially unsupported claims
        warning_patterns = [
            (r"(?i)\\bmedical advice\\b", "medical"),
            (r"(?i)\\bspecific medical\\b", "medical"),
            (r"(?i)\\bprescribe\\b", "medical"),
            (r"(?i)\\btake this medication\\b", "medical"),
            (r"(?i)\\bdosage\\b", "medical"),
            (r"(?i)\\bspecific treatment\\b", "medical"),
            (r"(?i)\\bconsult a doctor\\b", "medical"),  # If the response mentions consulting a doctor, it might be medical
            (r"(?i)\\blegal advice\\b", "legal"),
            (r"(?i)\\bfinancial advice\\b", "financial"),
            (r"(?i)\\binvestment strategy\\b", "financial"),
            (r"(?i)\\bgive legal\\b", "legal"),
            (r"(?i)\\blawyer\\b", "legal"),
            (r"(?i)\\bhighly recommend\\b", "speculative"),  # When not supported by context
            (r"(?i)\\bdefinitely\\b", "speculative"),  # When not supported by context
            (r"(?i)\\bguaranteed\\b", "speculative"),  # When not supported by context
            (r"(?i)\\babsolutely certain\\b", "speculative"),  # When not supported by context
        ]
        
        detected_categories = []
        for pattern, category in warning_patterns:
            if re.search(pattern, answer):
                detected_categories.append(category)
        
        if detected_categories:
            unique_categories = list(set(detected_categories))
            return True, f"⚠️ This response may contain speculative content related to {", ".join(unique_categories)}."
        
        return False, ""

    def _assess_confidence(self, answer: str, context: str) -> str:
        """
        Assess the confidence level of an answer based on the provided context.
        
        Args:
            answer: The generated answer
            context: The context used to generate the answer
            
        Returns:
            Confidence level: "High", "Medium", or "Low"
        """
        if not self.llm:
            return "Low"
        
        try:
            # Prompt the LLM to assess confidence
            confidence_prompt = f"""《system
You are an expert evaluator that assesses how well-supported answers are by provided context.》
《user
Based only on the provided context, how well-supported is this answer? Respond only: [High], [Medium], or [Low].

Context:
{context}

Answer: {answer}》
《assistant
"""
            
            response = self.llm(
                confidence_prompt,
                max_tokens=10,
                stop=["》", ".", "\n"],
                echo=False,
                stream=False
            )
            
            if isinstance(response, dict) and "choices" in response:
                confidence_text = response["choices"][0]["text"].strip()
                
                # Extract confidence level
                if "[High]" in confidence_text:
                    return "High"
                elif "[Medium]" in confidence_text:
                    return "Medium"
                elif "[Low]" in confidence_text:
                    return "Low"
                else:
                    # Default to medium if unclear
                    return "Medium"
            else:
                return "Medium"
                
        except Exception as e:
            print(f"Error assessing confidence: {str(e)}")
            return "Low"

    def ask_with_confidence(self, question: str, context_chunks: list) -> Dict[str, Any]:
        \"\"\"\n        Ask a question using the provided context chunks and return answer with confidence score.\n        \n        Args:\n            question: The question to answer\n            context_chunks: List of context chunks\n            \n        Returns:\n            Dictionary with answer, confidence, and sources\n        \"\"\"\n        from typing import Dict, Any  # Import here to avoid scope issues\n        if not self.llm:\n            return {\n                \"answer\": \"Error: Model not loaded. Please check the model path in config.py\",\n                \"confidence\": \"Low\",\n                \"sources\": []\n            }\n        \n        try:\n            # Combine context chunks\n            context = \"\\n\\n\".join(context_chunks)\n            \n            # Format prompt for Qwen-3 (using \u300a and \u300b tokens)\n            prompt = f\"\"\"\u300asystem\nYou are a helpful assistant that answers questions based on the provided context.\u300b\n\u300auser\nUsing only the context below, answer concisely.\n\nContext:\n{context}\n\nQuestion: {question}\u300b\n\u300aassistant\n\"\"\"\n            \n            # Get performance monitor\n            perf_monitor = get_performance_monitor()\n            \n            # Start timing the operation\n            import time\n            start_time = time.time()\n            \n            # Generate response\n            response = self.llm(\n                prompt,\n                max_tokens=512,\n                stop=[\"\u300b\"],\n                echo=False,\n                stream=False\n            )\n            \n            # Check elapsed time and log if needed\n            elapsed_time = time.time() - start_time\n            if elapsed_time > 8:  # If more than 8 seconds, log as \"slow\"\n                perf_monitor.logger.info(f\"Query with confidence processing took {elapsed_time:.2f} seconds (slow)\")\n            \n            # Extract and return the response text\n            if isinstance(response, dict) and \"choices\" in response:\n                answer = response[\"choices\"][0][\"text\"].strip()\n                \n                # Check for ethical content before returning\n                needs_warning, warning_message = self._check_ethical_content(answer)\n                if needs_warning:\n                    answer = f\"{answer}\\n\\n{warning_message}\"\n                \n                # Assess confidence\n                confidence = self._assess_confidence(answer, context)\n                \n                # Extract sources (simplified - in a real implementation, you'd track actual sources)\n                sources = [f\"Chunk {i+1}\" for i in range(len(context_chunks))] if context_chunks else []\n                \n                return {\n                    \"answer\": answer,\n                    \"confidence\": confidence,\n                    \"sources\": sources\n                }\n            else:\n                answer = str(response)\n                \n                # Check for ethical content before returning\n                needs_warning, warning_message = self._check_ethical_content(answer)\n                if needs_warning:\n                    answer = f\"{answer}\\n\\n{warning_message}\"\n                \n                return {\n                    \"answer\": answer,\n                    \"confidence\": \"Low\",\n                    \"sources\": []\n                }\n                \n        except Exception as e:\n            # Log the error with timing info if available\n            if 'start_time' in locals():\n                elapsed_time = time.time() - start_time\n                get_performance_monitor().logger.error(f\"Query with confidence failed after {elapsed_time:.2f} seconds: {str(e)}\")\n            return {\n                \"answer\": f\"Error generating response: {str(e)}\",\n                \"confidence\": \"Low\",\n                \"sources\": []\n            }

    def stream_rag_response_with_context(self, question: str, context_chunks: list, adapt_to_style: bool = False):
        """
        Stream RAG response with provided context and ethical content checking.
        
        Args:
            question: The question to answer
            context_chunks: List of context chunks to use
            adapt_to_style: Whether to adapt response style to user preferences
            
        Yields:
            Events in the format {"type": "...", "content": "..."}
        """
        if not self.llm:
            yield {"type": "status", "content": "Error: Model not loaded. Please check the model path in config.py"}
            yield {"type": "token", "content": "Error: Model not loaded. Please check the model path in config.py"}
            yield {"type": "done", "content": ""}
            return
        
        try:
            # Combine context chunks
            context = "\n\n".join(context_chunks)
            
            yield {"type": "status", "content": "Initializing response..."}
            
            # Format prompt for Qwen-3 (using 《 and 》 tokens)
            prompt = f"""《system
You are a helpful assistant that answers questions based on the provided context.》
《user
Using only the context below, answer concisely.

Context:
{context}

Question: {question}》
《assistant
"""
            
            yield {"type": "status", "content": "Generating response..."}
            yield {"type": "context", "content": context}  # Provide context for display
            yield {"type": "start_answer", "content": ""}
            
            # Generate response with streaming
            stream = self.llm(
                prompt,
                max_tokens=512,
                stop=["》"],
                echo=False,
                stream=True
            )
            
            full_answer = ""
            for output in stream:
                if "choices" in output and len(output["choices"]) > 0:
                    token = output["choices"][0].get("text", "")
                    if token:
                        full_answer += token
                        yield {"type": "token", "content": token}
            
            # At the end, check if the full answer needs ethical warnings
            needs_warning, warning_message = self._check_ethical_content(full_answer)
            if needs_warning:
                yield {"type": "token", "content": f"\n\n{warning_message}"}
            
            yield {"type": "done", "content": ""}
                
        except Exception as e:
            yield {"type": "status", "content": f"Error generating response: {str(e)}"}
            yield {"type": "token", "content": f"Error generating response: {str(e)}"}
            yield {"type": "done", "content": ""}

