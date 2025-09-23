from llama_cpp import Llama
from config import (
    MODEL_PATH, 
    MODEL_N_CTX, 
    MODEL_N_THREADS, 
    MODEL_N_GPU_LAYERS,
    MODEL_ROPE_SCALING
)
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
            
            # Generate response
            response = self.llm(
                prompt,
                max_tokens=512,
                stop=["》"],
                echo=False,
                stream=False
            )
            
            # Extract and return the response text
            if isinstance(response, dict) and "choices" in response:
                return response["choices"][0]["text"].strip()
            else:
                return str(response)
                
        except Exception as e:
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