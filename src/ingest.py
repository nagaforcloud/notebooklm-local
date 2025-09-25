import fitz  # PyMuPDF
from docx import Document
import os
import json
import hashlib
import time
import uuid
from config import CHUNK_SIZE, NOTEBOOKS_DIR
from src.utils import estimate_token_count, PerformanceMonitor
import threading
from src.knowledge_graph import get_graph_manager

def parse_pdf(file_path):
    """Extract text from PDF file"""
    try:
        doc = fitz.open(file_path)
        text = ""
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text += page.get_text()
        doc.close()
        return text
    except Exception as e:
        raise ValueError(f"Error parsing PDF file: {str(e)}")

def parse_docx(file_path):
    """Extract text from DOCX file"""
    try:
        doc = Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    except Exception as e:
        raise ValueError(f"Error parsing DOCX file: {str(e)}")

def parse_txt(file_path):
    """Extract text from TXT file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    except Exception as e:
        raise ValueError(f"Error parsing TXT file: {str(e)}")

def compute_file_hash(file_path):
    """Compute SHA256 hash of a file"""
    hash_sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        # Read file in chunks to handle large files efficiently
        for chunk in iter(lambda: f.read(4096), b""):
            hash_sha256.update(chunk)
    return hash_sha256.hexdigest()


def get_file_registry_path(notebook_id):
    """Get the path to the file registry for a specific notebook"""
    notebook_dir = os.path.join(NOTEBOOKS_DIR, notebook_id)
    os.makedirs(notebook_dir, exist_ok=True)  # Ensure directory exists
    return os.path.join(notebook_dir, "file_registry.json")


def load_file_registry(notebook_id):
    """Load the file registry for a notebook, return empty dict if it doesn't exist"""
    registry_path = get_file_registry_path(notebook_id)
    if os.path.exists(registry_path):
        with open(registry_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def save_file_registry(notebook_id, registry):
    """Save the file registry for a notebook"""
    registry_path = get_file_registry_path(notebook_id)
    with open(registry_path, 'w', encoding='utf-8') as f:
        json.dump(registry, f, indent=2)


def split_into_chunks(text, chunk_size=CHUNK_SIZE):
    """Split text into chunks of approximately chunk_size tokens"""
    # Split text into sentences (basic approach)
    sentences = text.split('. ')
    
    chunks = []
    current_chunk = ""
    current_tokens = 0
    
    for sentence in sentences:
        sentence_tokens = estimate_token_count(sentence)
        
        # If adding this sentence would exceed the chunk size, save current chunk
        if current_tokens + sentence_tokens > chunk_size and current_chunk:
            chunks.append(current_chunk.strip())
            current_chunk = sentence + ". "
            current_tokens = sentence_tokens
        else:
            # Add sentence to current chunk
            current_chunk += sentence + ". "
            current_tokens += sentence_tokens
    
    # Add the last chunk if it exists
    if current_chunk:
        chunks.append(current_chunk.strip())
    
    # Handle case where a single sentence is longer than chunk_size
    final_chunks = []
    for chunk in chunks:
        if estimate_token_count(chunk) > chunk_size * 1.5:  # If chunk is much larger than desired
            # Split by words
            words = chunk.split()
            sub_chunk = ""
            sub_tokens = 0
            
            for word in words:
                word_tokens = estimate_token_count(word)
                if sub_tokens + word_tokens > chunk_size and sub_chunk:
                    final_chunks.append(sub_chunk.strip())
                    sub_chunk = word + " "
                    sub_tokens = word_tokens
                else:
                    sub_chunk += word + " "
                    sub_tokens += word_tokens
            
            if sub_chunk:
                final_chunks.append(sub_chunk.strip())
        else:
            final_chunks.append(chunk)
    
    return final_chunks

def remove_old_file_chunks(file_name, notebook_id):
    """
    Remove old chunks associated with a file that has changed.
    This function should be called before reprocessing a modified file.
    Note: This functionality assumes that other systems (like embedder) 
    can identify and remove chunks based on source_file.
    """
    if notebook_id:
        # In a full implementation, this would remove old chunks related to the file
        # from the embedding system and knowledge graph
        graph_manager = get_graph_manager(notebook_id)
        # This is a placeholder - actual implementation would depend on your 
        # knowledge graph and embedding systems
        pass


def process_single_file(file_path, notebook_id=None):
    """Process a single file without registry tracking"""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    _, ext = os.path.splitext(file_path)
    source_file = os.path.basename(file_path)
    
    # Parse document based on file extension
    if ext.lower() == '.pdf':
        text = parse_pdf(file_path)
    elif ext.lower() == '.docx':
        text = parse_docx(file_path)
    elif ext.lower() == '.txt':
        text = parse_txt(file_path)
    else:
        raise ValueError(f"Unsupported file format: {ext}")
    
    # Split text into chunks
    chunks = split_into_chunks(text)
    
    # Extract knowledge graph triples if notebook_id is provided
    if notebook_id:
        graph_manager = get_graph_manager(notebook_id)
        for i, chunk_text in enumerate(chunks):
            # Extract and store triples for each chunk
            graph_manager.add_chunk_triples(chunk_text, f"chunk_{i}")
    
    # Format chunks as list of dictionaries
    result = []
    for i, chunk in enumerate(chunks):
        token_count = estimate_token_count(chunk)
        result.append({
            "id": str(uuid.uuid4()),
            "text": chunk,
            "source_file": source_file,
            "token_count": token_count
        })
    
    return result


def ingest_document(file_path, notebook_id=None):
    """
    Main function to parse documents, extract text, split into chunks, and support incremental updates.
    This function handles single-file ingestion.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    # If notebook_id is not provided, process file normally without incremental updates
    if not notebook_id:
        return process_single_file(file_path, notebook_id)
    
    # If notebook_id is provided, implement incremental updates
    source_file = os.path.basename(file_path)
    file_registry = load_file_registry(notebook_id)
    
    # Compute file hash and modification time
    current_hash = compute_file_hash(file_path)
    current_mtime = os.path.getmtime(file_path)
    
    # Check if file exists in registry and if it's unchanged
    if source_file in file_registry:
        registry_entry = file_registry[source_file]
        if (registry_entry.get("hash") == current_hash and 
            abs(registry_entry.get("last_modified", 0) - current_mtime) < 1):  # Allow 1 second tolerance
            # File is unchanged, skip processing
            print(f"Skipped {source_file} (unchanged)")
            return []  # Return empty list since no new chunks were created
    
    # File is new or has changed, remove old chunks if it existed before
    if source_file in file_registry:
        print(f"Updating {source_file} (file changed)")
        # Remove old chunks related to this file
        remove_old_file_chunks(source_file, notebook_id)
    else:
        print(f"Processing new file {source_file}")
    
    # Process the file to get new chunks
    result = process_single_file(file_path, notebook_id)
    
    # Update file registry with new information
    file_registry[source_file] = {
        "path": file_path,
        "hash": current_hash,
        "last_modified": current_mtime,
        "chunk_count": len(result)
    }
    
    # Save updated registry
    save_file_registry(notebook_id, file_registry)
    
    return result


def should_process_in_background(file_path, size_threshold_mb=10):
    """
    Determine if a file should be processed in background based on size.
    
    Args:
        file_path: Path to the file
        size_threshold_mb: Size threshold in MB (default 10MB)
    
    Returns:
        bool: True if file should be processed in background, False otherwise
    """
    try:
        file_size_mb = os.path.getsize(file_path) / (1024 * 1024)  # Size in MB
        return file_size_mb > size_threshold_mb
    except:
        return False  # Default to False if we can't determine size


def get_file_size_mb(file_path):
    """Helper function to get file size in MB"""
    try:
        return os.path.getsize(file_path) / (1024 * 1024)
    except:
        return 0


def process_documents_in_background(file_path, notebook_id, progress_callback=None):
    """
    Process a single document in a background thread with progress updates.
    
    Args:
        file_path: Path to the document to process
        notebook_id: Notebook ID to process into
        progress_callback: Optional callback to update progress
    
    Returns:
        List of chunks created from the document
    """
    # Calculate file size for progress tracking
    file_size_mb = get_file_size_mb(file_path)
    source_file = os.path.basename(file_path)
    
    # Start processing
    if progress_callback:
        progress_callback(0, 100, f"Starting to process {source_file} ({file_size_mb:.1f} MB)")
    
    try:
        # Process the file to get chunks
        chunks = process_single_file(file_path, notebook_id)
        
        if progress_callback:
            progress_callback(100, 100, f"Completed processing {source_file}")
        
        return chunks
    except Exception as e:
        if progress_callback:
            progress_callback(0, 100, f"Error processing {source_file}: {str(e)}")
        raise e


def ingest_documents(file_paths, notebook_id):
    """
    Process multiple documents with incremental updates.
    
    Args:
        file_paths: List of file paths to process
        notebook_id: Notebook ID for registry tracking
    
    Returns:
        List of all chunks from processed files
    """
    if not notebook_id:
        raise ValueError("notebook_id is required for multiple file processing")
    
    all_chunks = []
    updated_count = 0
    skipped_count = 0
    
    # Load existing file registry
    file_registry = load_file_registry(notebook_id)
    
    for file_path in file_paths:
        if not os.path.exists(file_path):
            print(f"Warning: File not found: {file_path}")
            continue
        
        source_file = os.path.basename(file_path)
        
        # Compute file hash and modification time
        current_hash = compute_file_hash(file_path)
        current_mtime = os.path.getmtime(file_path)
        
        # Check if file exists in registry and if it's unchanged
        if source_file in file_registry:
            registry_entry = file_registry[source_file]
            if (registry_entry.get("hash") == current_hash and 
                abs(registry_entry.get("last_modified", 0) - current_mtime) < 1):  # Allow 1 second tolerance
                # File is unchanged, skip processing
                skipped_count += 1
                print(f"Skipped {source_file} (unchanged)")
                continue
        
        # File is new or has changed, remove old chunks if it existed before
        if source_file in file_registry:
            print(f"Updating {source_file} (file changed)")
            # Remove old chunks related to this file
            remove_old_file_chunks(source_file, notebook_id)
        else:
            print(f"Processing new file {source_file}")
        
        # Check if file should be processed in background based on size
        if should_process_in_background(file_path, size_threshold_mb=10):
            print(f"Large file detected ({get_file_size_mb(file_path):.1f} MB), processing in background...")
            # This would normally be handled by a background processor
            # For now, we'll process it normally but with performance monitoring
            perf_monitor = PerformanceMonitor()
            file_chunks = perf_monitor.measure_duration(
                f"Processing large file: {source_file}", 
                process_single_file, 
                file_path, 
                notebook_id
            )
        else:
            # Process the file to get new chunks
            file_chunks = process_single_file(file_path, notebook_id)
        
        all_chunks.extend(file_chunks)
        
        # Update registry
        file_registry[source_file] = {
            "path": file_path,
            "hash": current_hash,
            "last_modified": current_mtime,
            "chunk_count": len(file_chunks)
        }
        
        updated_count += 1
    
    # Save updated registry
    save_file_registry(notebook_id, file_registry)
    
    # Log processing summary
    print(f"Updated {updated_count} files, skipped {skipped_count} unchanged")
    
    return all_chunks