import re
import string
import numpy as np
import psutil
import time
import os
import threading
from typing import Callable, Any
import logging
from datetime import datetime
import gc

class PerformanceMonitor:
    def __init__(self):
        """Initialize performance monitor"""
        # Set up performance logging
        self.log_file = "logs/performance.log"
        os.makedirs("logs", exist_ok=True)
        
        # Setup logging
        self.logger = logging.getLogger("PerformanceMonitor")
        if not self.logger.handlers:
            file_handler = logging.FileHandler(self.log_file)
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
            self.logger.setLevel(logging.INFO)
    
    def check_memory_usage(self, threshold_gb=10) -> bool:
        """
        Check if memory usage is above threshold.
        
        Args:
            threshold_gb: Memory threshold in gigabytes (default 10GB)
            
        Returns:
            bool: True if memory usage is above threshold, False otherwise
        """
        try:
            memory_info = psutil.virtual_memory()
            memory_gb = memory_info.used / (1024 ** 3)
            percent_used = memory_info.percent
            
            # Log memory usage
            self.logger.info(f"Memory usage: {memory_gb:.2f}GB ({percent_used:.1f}%)")
            
            return memory_gb > threshold_gb
        except Exception as e:
            self.logger.error(f"Error checking memory usage: {str(e)}")
            return False
    
    def measure_duration(self, operation: str, fn: Callable, *args, **kwargs) -> Any:
        """
        Measure the duration of an operation and log if it exceeds certain thresholds.
        
        Args:
            operation: Name/description of the operation
            fn: Function to execute
            *args: Arguments to pass to the function
            **kwargs: Keyword arguments to pass to the function
            
        Returns:
            Result of the function call
        """
        start_time = time.time()
        
        try:
            result = fn(*args, **kwargs)
            
            duration = time.time() - start_time
            
            # Log operation duration
            self.logger.info(f"{operation} completed in {duration:.2f} seconds")
            
            # Log warning if operation took too long
            if duration > 10:  # More than 10 seconds
                self.logger.warning(f"{operation} took {duration:.2f} seconds (slow)")
            elif duration > 5:  # More than 5 seconds
                self.logger.info(f"{operation} took {duration:.2f} seconds (moderate)")
                
            return result
            
        except Exception as e:
            duration = time.time() - start_time
            self.logger.error(f"{operation} failed after {duration:.2f} seconds: {str(e)}")
            raise e
    
    def get_current_memory_gb(self) -> float:
        """Get current memory usage in GB"""
        try:
            memory_info = psutil.virtual_memory()
            return memory_info.used / (1024 ** 3)
        except:
            return 0.0

def clean_text(text):
    """Clean and normalize text"""
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove leading/trailing whitespace
    text = text.strip()
    return text

def cosine_similarity(vec1, vec2):
    """Calculate cosine similarity between two vectors"""
    return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))

def estimate_token_count(text):
    """Roughly estimate token count (1 token ~ 4 characters)"""
    return len(text) // 4

def format_source_filename(filename):
    """Format filename for display"""
    # Remove extension
    name = '.'.join(filename.split('.')[:-1]) if '.' in filename else filename
    # Replace underscores and hyphens with spaces
    name = name.replace('_', ' ').replace('-', ' ')
    # Capitalize first letter
    return name.capitalize()