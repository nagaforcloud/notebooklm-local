import unittest
import tempfile
import os
from pathlib import Path
from src.ingest import ingest_document
from src.embedder import Embedder
from src.rag import RAG
from unittest.mock import patch, MagicMock
import numpy as np


class TestIntegration(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.sample_data_dir = Path("tests/sample_data")
        self.temp_dir = Path(tempfile.mkdtemp())
        
    @patch('src.embedder.SentenceTransformer')
    def test_ingest_and_embed_integration(self, mock_sentence_transformer):
        """Test the full workflow from document ingestion to embedding."""
        # Mock the SentenceTransformer to avoid actually loading a model
        mock_model = MagicMock()
        mock_model.encode.return_value = np.random.rand(1, 1536)  # Mock embedding
        mock_sentence_transformer.return_value = mock_model
        
        # Use a sample text file for the test
        txt_path = self.sample_data_dir / "sample.txt"
        
        # Step 1: Ingest the document
        chunks = ingest_document(str(txt_path), notebook_id="test_notebook")
        
        # Verify that chunks were created
        self.assertGreater(len(chunks), 0)
        for chunk in chunks:
            self.assertIn("text", chunk)
            self.assertGreater(len(chunk["text"]), 0)
        
        # Step 2: Create embedder and generate embeddings
        embedder = Embedder()
        embeddings = embedder.embed_chunks(chunks)
        
        # Verify that embeddings were created with correct dimensions
        self.assertEqual(len(embeddings), len(chunks))
        self.assertEqual(embeddings.shape[1], 1536)  # Mock dimension
    
    @patch('src.embedder.SentenceTransformer')
    @patch('src.rag.Llama')
    def test_full_rag_workflow(self, mock_llama_class, mock_sentence_transformer):
        """Test the complete RAG workflow: ingest -> embed -> retrieve -> ask."""
        # Mock the SentenceTransformer
        mock_st_model = MagicMock()
        # Return embeddings with appropriate shape for the chunks (should match the number of chunks)
        mock_st_model.encode.return_value = np.random.rand(1, 1536)  # Only 1 chunk from ingestion
        mock_sentence_transformer.return_value = mock_st_model
        
        # Mock the LLM
        mock_llm_instance = MagicMock()
        mock_response = {
            "choices": [
                {"text": " Based on the context, this is a relevant answer to your question."}
            ]
        }
        mock_llm_instance.return_value = mock_response
        mock_llama_class.return_value = mock_llm_instance
        
        # Step 1: Ingest a document
        txt_path = self.sample_data_dir / "sample.txt"
        chunks = ingest_document(str(txt_path), notebook_id="test_notebook")
        
        self.assertGreater(len(chunks), 0)
        
        # Step 2: Create embeddings
        embedder = Embedder()
        embeddings = embedder.embed_chunks(chunks)
        
        self.assertEqual(len(embeddings), len(chunks))
        
        # Step 3: Retrieve similar chunks (simulating what would happen in RAG)
        # For this test, we'll manually select a few chunks as 'relevant'
        relevant_chunks = [chunk["text"] for chunk in chunks[:2]]  # Take first 2 chunks
        
        # Step 4: Use RAG to ask a question
        rag = RAG()
        question = "What is discussed in these documents?"
        answer = rag.ask(question, relevant_chunks)
        
        # Verify that we got an answer
        self.assertIsInstance(answer, str)
        self.assertGreater(len(answer), 0)
        self.assertNotIn("Error", answer)
    
    @patch('src.embedder.SentenceTransformer')
    @patch('src.rag.Llama')
    def test_rag_with_empty_context(self, mock_llama_class, mock_sentence_transformer):
        """Test RAG with empty context to ensure it handles gracefully."""
        # Mock the models
        mock_st_model = MagicMock()
        mock_st_model.encode.return_value = np.random.rand(1, 1536)
        mock_sentence_transformer.return_value = mock_st_model
        
        mock_llm_instance = MagicMock()
        mock_response = {
            "choices": [
                {"text": " I can answer your question even without specific context."}
            ]
        }
        mock_llm_instance.return_value = mock_response
        mock_llama_class.return_value = mock_llm_instance
        
        # Test with empty context
        rag = RAG()
        question = "What is artificial intelligence?"
        answer = rag.ask(question, [])  # Empty context
        
        # Should still return an answer, though potentially generic
        self.assertIsInstance(answer, str)
        self.assertGreater(len(answer), 0)
    
    def test_data_flow_consistency(self):
        """Test that data flows consistently between components."""
        # This test ensures that the output format of one component
        # matches the expected input format of the next component
        
        # We'll use a simple example to verify format compatibility
        sample_chunks = [
            {"text": "First chunk of text", "id": "1", "source_file": "test.txt", "token_count": 5},
            {"text": "Second chunk of text", "id": "2", "source_file": "test.txt", "token_count": 5}
        ]
        
        # Verify the format is as expected for the embedder
        for chunk in sample_chunks:
            self.assertIn("text", chunk)
            self.assertIn("id", chunk)
            self.assertIn("source_file", chunk)
            self.assertIn("token_count", chunk)
            self.assertIsInstance(chunk["text"], str)
            self.assertIsInstance(chunk["id"], str)
            self.assertIsInstance(chunk["source_file"], str)
            self.assertIsInstance(chunk["token_count"], int)
        
        # The embedder expects a list of dicts with 'text' key
        with patch('src.embedder.SentenceTransformer') as mock_sentence_transformer:
            mock_model = MagicMock()
            mock_model.encode.return_value = np.random.rand(len(sample_chunks), 1536)
            mock_sentence_transformer.return_value = mock_model
            
            embedder = Embedder()
            embeddings = embedder.embed_chunks(sample_chunks)
            
            self.assertEqual(len(embeddings), len(sample_chunks))
    
    @patch('src.rag.Llama')
    @patch('src.embedder.SentenceTransformer')
    def test_rag_retrieve_similar_integration(self, mock_sentence_transformer, mock_llama_class):
        """Test integration between embedder and RAG for similarity retrieval."""
        # Mock models
        mock_st_model = MagicMock()
        # Return embeddings for 3 chunks
        mock_embeddings = np.random.rand(3, 1536)
        mock_st_model.encode.side_effect = [
            mock_embeddings,  # For chunk embeddings
            np.random.rand(1536)  # For query embedding
        ]
        mock_sentence_transformer.return_value = mock_st_model
        
        mock_llm_instance = MagicMock()
        mock_response = {
            "choices": [
                {"text": " The most relevant information is about machine learning."}
            ]
        }
        mock_llm_instance.return_value = mock_response
        mock_llama_class.return_value = mock_llm_instance
        
        # Create sample chunks
        sample_chunks = [
            {"text": "This chunk is about machine learning.", "id": "1"},
            {"text": "This chunk is about data science.", "id": "2"},
            {"text": "This chunk is about artificial intelligence.", "id": "3"}
        ]
        
        # Embed the chunks
        embedder = Embedder()
        embeddings = embedder.embed_chunks(sample_chunks)
        
        # Now test retrieval
        retrieved = embedder.retrieve_similar("machine learning concepts", top_k=2)
        
        # Should return 2 chunks that are most similar
        self.assertEqual(len(retrieved), 2)
        for chunk_text in retrieved:
            self.assertIsInstance(chunk_text, str)
            self.assertGreater(len(chunk_text), 0)
        
        # Finally test RAG with these retrieved chunks
        rag = RAG()
        answer = rag.ask("Explain the concepts?", retrieved)
        
        self.assertIsInstance(answer, str)
        self.assertGreater(len(answer), 0)


if __name__ == '__main__':
    unittest.main()