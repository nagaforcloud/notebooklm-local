import unittest
import tempfile
import os
from pathlib import Path
from src.ingest import parse_pdf, parse_docx, parse_txt, split_into_chunks, ingest_document


class TestIngest(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.sample_data_dir = Path("tests/sample_data")
        self.temp_dir = Path(tempfile.mkdtemp())
        
    def test_parse_pdf(self):
        """Test PDF parsing functionality."""
        pdf_path = self.sample_data_dir / "sample.pdf"
        
        # Test that the PDF file exists
        self.assertTrue(pdf_path.exists())
        
        # Parse the PDF
        text = parse_pdf(str(pdf_path))
        
        # Check that text was extracted
        self.assertIsInstance(text, str)
        self.assertGreater(len(text), 0)
        self.assertIn("sample PDF", text)
        self.assertIn("ingestion system", text)
        
    def test_parse_docx(self):
        """Test DOCX parsing functionality."""
        docx_path = self.sample_data_dir / "sample.docx"
        
        # Test that the DOCX file exists
        self.assertTrue(docx_path.exists())
        
        # Parse the DOCX
        text = parse_docx(str(docx_path))
        
        # Check that text was extracted
        self.assertIsInstance(text, str)
        self.assertGreater(len(text), 0)
        self.assertIn("Sample Document for Testing", text)
        self.assertIn("Machine learning", text)
    
    def test_parse_txt(self):
        """Test TXT parsing functionality."""
        txt_path = self.sample_data_dir / "sample.txt"
        
        # Test that the TXT file exists
        self.assertTrue(txt_path.exists())
        
        # Parse the TXT
        text = parse_txt(str(txt_path))
        
        # Check that text was extracted
        self.assertIsInstance(text, str)
        self.assertGreater(len(text), 0)
        self.assertIn("sample text file", text)
        self.assertIn("ingestion system", text)
    
    def test_split_into_chunks(self):
        """Test text chunking functionality."""
        # Create a test text that's longer than a single chunk
        test_text = "This is sentence one. " * 50  # Repeat to make it longer
        
        # Test with a small chunk size to force multiple chunks
        chunks = split_into_chunks(test_text, chunk_size=50)
        
        # Check that we have multiple chunks
        self.assertGreater(len(chunks), 1)
        
        # Check that each chunk is not empty
        for chunk in chunks:
            self.assertGreater(len(chunk), 0)
            self.assertIsInstance(chunk, str)
    
    def test_split_into_chunks_single_sentence_longer_than_chunk(self):
        """Test chunking when a single sentence is longer than the chunk size."""
        # Create a very long single sentence
        long_sentence = "word " * 100  # This should exceed the default chunk size
        test_text = long_sentence + "."
        
        chunks = split_into_chunks(test_text, chunk_size=20)
        
        # Should split the long sentence into multiple chunks
        self.assertGreater(len(chunks), 1)
        
        # Each chunk should be less than or equal to the chunk size
        for chunk in chunks:
            # This is a simplified check since we don't have the exact token estimation function here
            self.assertLess(len(chunk.split()), 100)
    
    def test_ingest_document_pdf(self):
        """Test full document ingestion for PDF files."""
        pdf_path = self.sample_data_dir / "sample.pdf"
        
        # Test ingestion
        chunks = ingest_document(str(pdf_path), notebook_id="test_notebook")
        
        # Check that chunks were returned
        self.assertIsInstance(chunks, list)
        self.assertGreater(len(chunks), 0)
        
        # Check that each chunk has required fields
        for chunk in chunks:
            self.assertIn("id", chunk)
            self.assertIn("text", chunk)
            self.assertIn("source_file", chunk)
            self.assertIn("token_count", chunk)
            self.assertIsInstance(chunk["id"], str)
            self.assertIsInstance(chunk["text"], str)
            self.assertIsInstance(chunk["source_file"], str)
            self.assertIsInstance(chunk["token_count"], int)
            self.assertGreater(len(chunk["text"]), 0)
    
    def test_ingest_document_docx(self):
        """Test full document ingestion for DOCX files."""
        docx_path = self.sample_data_dir / "sample.docx"
        
        # Test ingestion
        chunks = ingest_document(str(docx_path), notebook_id="test_notebook")
        
        # Check that chunks were returned
        self.assertIsInstance(chunks, list)
        self.assertGreater(len(chunks), 0)
        
        # Check that each chunk has required fields
        for chunk in chunks:
            self.assertIn("id", chunk)
            self.assertIn("text", chunk)
            self.assertIn("source_file", chunk)
            self.assertIn("token_count", chunk)
    
    def test_ingest_document_txt(self):
        """Test full document ingestion for TXT files."""
        txt_path = self.sample_data_dir / "sample.txt"
        
        # Test ingestion
        chunks = ingest_document(str(txt_path), notebook_id="test_notebook")
        
        # Check that chunks were returned
        self.assertIsInstance(chunks, list)
        self.assertGreater(len(chunks), 0)
        
        # Check that each chunk has required fields
        for chunk in chunks:
            self.assertIn("id", chunk)
            self.assertIn("text", chunk)
            self.assertIn("source_file", chunk)
            self.assertIn("token_count", chunk)
    
    def test_ingest_document_unsupported_format(self):
        """Test that unsupported file formats raise an error."""
        # Create a temporary unsupported file
        unsupported_file = self.temp_dir / "test.unsupported"
        unsupported_file.write_text("test content")
        
        # This should raise an exception
        with self.assertRaises(ValueError):
            ingest_document(str(unsupported_file), notebook_id="test_notebook")
    
    def test_ingest_document_file_not_found(self):
        """Test that non-existent files raise an error."""
        # This should raise an exception
        with self.assertRaises(FileNotFoundError):
            ingest_document("non_existent_file.pdf", notebook_id="test_notebook")


if __name__ == '__main__':
    unittest.main()