from src.rag import RAG
from src.you_model import you_model
import os
import json
from datetime import datetime

class Summarizer:
    def __init__(self):
        """Initialize summarizer with RAG interface"""
        self.rag = RAG()
    
    def summarize_text(self, text, save_to_disk=True, adapt_to_style=False):
        """Summarize a single text document"""
        # For very long texts, we might need to chunk them
        # But for summarization, we'll try to use the full text
        context = [text]
        
        # Adjust summary length based on user preference
        preferred_length = you_model.profile["preferred_length"]
        if preferred_length == "short":
            question = "Summarize this document in 1-2 sentences."
        elif preferred_length == "long":
            question = "Summarize this document in 5-7 sentences."
        else:
            question = "Summarize this document in 3-5 sentences."
        
        summary = self.rag.ask(question, context, adapt_to_style)
        
        if save_to_disk:
            self._save_summary(text, summary, "full_text")
        
        return summary
    
    def summarize_chunks(self, chunks, save_to_disk=True, max_chunks=10, adapt_to_style=False):
        """Summarize a list of chunks, handling large documents by selecting relevant chunks"""
        # Extract text from chunks
        if isinstance(chunks[0], dict) and 'text' in chunks[0]:
            texts = [chunk['text'] for chunk in chunks]
        else:
            texts = chunks
        
        # Limit the number of chunks to avoid exceeding context window
        if len(texts) > max_chunks:
            # Select a representative sample of chunks
            # For now, we'll take the first and last few chunks, plus some from the middle
            if len(texts) > max_chunks * 2:
                # Take first quarter, middle, and last quarter
                quarter = max_chunks // 4
                selected_texts = texts[:quarter] + texts[len(texts)//2-quarter:len(texts)//2+quarter] + texts[-quarter:]
            else:
                # Take evenly spaced chunks
                step = len(texts) // max_chunks
                selected_texts = [texts[i] for i in range(0, len(texts), step)][:max_chunks]
        else:
            selected_texts = texts
        
        context = selected_texts
        
        # Adjust summary length based on user preference
        preferred_length = you_model.profile["preferred_length"]
        if preferred_length == "short":
            question = "Summarize this document in 1-2 sentences."
        elif preferred_length == "long":
            question = "Summarize this document in 5-7 sentences."
        else:
            question = "Summarize this document in 3-5 sentences."
        
        summary = self.rag.ask(question, context, adapt_to_style)
        
        if save_to_disk:
            # Save with a portion of the first chunk as identifier
            identifier = selected_texts[0][:50].replace(" ", "_").replace("/", "_") if selected_texts else "chunks"
            self._save_summary("\n\n".join(selected_texts), summary, identifier)
        
        return summary
    
    def _save_summary(self, original_text, summary, identifier):
        """Save summary and original text to disk"""
        # Create summaries directory if it doesn't exist
        os.makedirs("summaries", exist_ok=True)
        
        # Create a timestamp for unique filenames
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save summary
        summary_filename = f"summaries/summary_{identifier}_{timestamp}.txt"
        with open(summary_filename, "w", encoding="utf-8") as f:
            f.write(summary)
        
        # Save original text
        original_filename = f"summaries/original_{identifier}_{timestamp}.txt"
        with open(original_filename, "w", encoding="utf-8") as f:
            f.write(original_text)
        
        # Save metadata
        metadata = {
            "timestamp": timestamp,
            "identifier": identifier,
            "original_length": len(original_text),
            "summary_length": len(summary),
            "files": {
                "summary": summary_filename,
                "original": original_filename
            }
        }
        
        metadata_filename = f"summaries/metadata_{identifier}_{timestamp}.json"
        with open(metadata_filename, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)
        
        print(f"Summary saved to {summary_filename}")
        print(f"Original text saved to {original_filename}")
        print(f"Metadata saved to {metadata_filename}")