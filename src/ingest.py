import fitz  # PyMuPDF
from docx import Document
import os
import uuid
from config import CHUNK_SIZE
from src.utils import estimate_token_count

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

def ingest_document(file_path):
    """Main function to parse documents, extract text, and split into chunks"""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    _, ext = os.path.splitext(file_path)
    source_file = os.path.basename(file_path)
    
    try:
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
        
    except Exception as e:
        raise Exception(f"Error processing document {file_path}: {str(e)}")