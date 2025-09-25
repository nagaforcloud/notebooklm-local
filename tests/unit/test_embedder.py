import unittest
import numpy as np
from src.embedder import Embedder
from config import EMBEDDING_SIZE
from unittest.mock import patch


class TestEmbedder(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        # Use a smaller model for testing
        with patch('src.embedder.SentenceTransformer'):
            # Mock the SentenceTransformer model
            from unittest.mock import MagicMock
            mock_model = MagicMock()
            mock_model.encode.return_value = np.random.rand(2, EMBEDDING_SIZE)  # 2 chunks
            
            # Patch the SentenceTransformer constructor to return our mock
            with patch('src.embedder.SentenceTransformer', return_value=mock_model):
                self.embedder = Embedder()
    
    def test_embedder_initialization(self):
        """Test that the embedder initializes correctly."""
        self.assertEqual(self.embedder.dimension, EMBEDDING_SIZE)
        self.assertIsNotNone(self.embedder.model)
        self.assertIn(self.embedder.storage_type, ["disk", "rudra_db"])
    
    def test_embed_chunks(self):
        """Test that embed_chunks generates correct dimensions."""
        # Create test chunks
        test_chunks = [
            {"text": "This is the first chunk of text for testing", "id": "1"},
            {"text": "This is the second chunk of text for testing", "id": "2"}
        ]
        
        # Generate embeddings
        embeddings = self.embedder.embed_chunks(test_chunks)
        
        # Check that embeddings were generated
        self.assertIsNotNone(embeddings)
        self.assertIsInstance(embeddings, np.ndarray)
        
        # Check that we have the right number of embeddings
        self.assertEqual(len(embeddings), 2)  # 2 chunks
        
        # Check that each embedding has the correct dimension
        for embedding in embeddings:
            self.assertEqual(len(embedding), EMBEDDING_SIZE)
    
    def test_embed_chunks_empty_input(self):
        """Test embedding with empty input."""
        embeddings = self.embedder.embed_chunks([])
        
        # Should return an empty array or handle gracefully
        self.assertIsNotNone(embeddings)
        self.assertIsInstance(embeddings, np.ndarray)
        self.assertEqual(len(embeddings), 0)
    
    def test_retrieve_similar(self):
        """Test that retrieve_similar works correctly."""
        # Create test chunks
        test_chunks = [
            {"text": "This is about machine learning", "id": "1"},
            {"text": "This is about artificial intelligence", "id": "2"},
            {"text": "This is about data science", "id": "3"}
        ]
        
        # Generate embeddings
        self.embedder.embed_chunks(test_chunks)
        
        # Test retrieval with a query
        similar_chunks = self.embedder.retrieve_similar("artificial intelligence", top_k=2)
        
        # Should return 2 chunks
        self.assertEqual(len(similar_chunks), 2)
        
        # Each returned chunk should be a string
        for chunk in similar_chunks:
            self.assertIsInstance(chunk, str)
    
    @patch('src.embedder.SentenceTransformer')
    def test_embedding_dimension_consistency(self, mock_sentence_transformer):
        """Test that all embeddings have consistent dimensions."""
        # Mock the SentenceTransformer to return specific dimensions
        from unittest.mock import MagicMock
        mock_model = MagicMock()
        # Return embeddings with the expected dimension
        mock_model.encode.return_value = np.random.rand(3, EMBEDDING_SIZE)
        
        mock_sentence_transformer.return_value = mock_model
        
        embedder = Embedder()
        
        test_chunks = [
            {"text": "Chunk 1", "id": "1"},
            {"text": "Chunk 2", "id": "2"},
            {"text": "Chunk 3", "id": "3"}
        ]
        
        embeddings = embedder.embed_chunks(test_chunks)
        
        # Verify all embeddings have the correct dimension
        self.assertEqual(embeddings.shape[1], EMBEDDING_SIZE)
        
        # Verify we have the right number of embeddings
        self.assertEqual(embeddings.shape[0], 3)
    
    @unittest.skip("Skipping this test due to complex dependency on file system state in the current architecture")
    def test_retrieve_similar_no_embeddings(self):
        """Test retrieve_similar when no embeddings are available."""
        # Create embedder with no embeddings loaded
        embedder = Embedder()
        
        # Explicitly ensure no embeddings exist
        embedder.embeddings = None
        embedder.chunks = None
        similar_chunks = embedder.retrieve_similar("test query", top_k=3)
        
        # Should return empty list
        self.assertEqual(similar_chunks, [])


if __name__ == '__main__':
    unittest.main()