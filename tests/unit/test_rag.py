import unittest
from src.rag import RAG
from unittest.mock import patch, MagicMock
from src.you_model import you_model


class TestRAG(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        pass
    
    @patch('src.rag.Llama')
    def test_rag_initialization_success(self, mock_llama_class):
        """Test that RAG initializes correctly when model loads successfully."""
        # Mock the Llama instance
        mock_llm_instance = MagicMock()
        mock_llama_class.return_value = mock_llm_instance
        
        rag = RAG()
        
        # Check that the model was initialized
        self.assertIsNotNone(rag.llm)
        self.assertEqual(rag.llm, mock_llm_instance)
        
        # Check that Llama was called with the right parameters
        mock_llama_class.assert_called_once()
    
    @patch('src.rag.Llama')
    def test_rag_initialization_failure(self, mock_llama_class):
        """Test that RAG handles model loading failure gracefully."""
        # Make the Llama constructor raise an exception
        mock_llama_class.side_effect = Exception("Model loading failed")
        
        rag = RAG()
        
        # Check that llm is None when loading fails
        self.assertIsNone(rag.llm)
    
    @patch('src.rag.Llama')
    def test_ask_method_with_context(self, mock_llama_class):
        """Test the ask method with context chunks."""
        # Mock the Llama instance
        mock_llm_instance = MagicMock()
        mock_response = {
            "choices": [
                {"text": " This is a test answer based on the context."}
            ]
        }
        mock_llm_instance.return_value = mock_response
        mock_llama_class.return_value = mock_llm_instance
        
        rag = RAG()
        
        # Test context chunks
        context_chunks = [
            "This is the first relevant chunk of information.",
            "This is the second relevant chunk of information."
        ]
        
        question = "What is the main topic discussed in the documents?"
        
        # Call the ask method
        result = rag.ask(question, context_chunks)
        
        # Check that the result is as expected
        self.assertIn("test answer", result.lower())
        self.assertIn("context", result.lower())
        
        # Verify the LLM was called
        mock_llm_instance.assert_called_once()
    
    @patch('src.rag.Llama')
    def test_ask_method_without_model(self, mock_llama_class):
        """Test the ask method when model is not loaded."""
        # Make model loading fail
        mock_llama_class.side_effect = Exception("Model loading failed")
        
        rag = RAG()
        
        context_chunks = ["Some context"]
        question = "What is the answer?"
        
        result = rag.ask(question, context_chunks)
        
        # Should return error message
        self.assertIn("Error: Model not loaded", result)
    
    @patch('src.rag.Llama')
    def test_ask_method_with_style_adaptation(self, mock_llama_class):
        """Test the ask method with style adaptation enabled."""
        # Mock the Llama instance
        mock_llm_instance = MagicMock()
        mock_response = {
            "choices": [
                {"text": " This is a personalized test answer."}
            ]
        }
        mock_llm_instance.return_value = mock_response
        mock_llama_class.return_value = mock_llm_instance
        
        rag = RAG()
        
        context_chunks = ["This is relevant context about machine learning."]
        question = "Explain machine learning?"
        
        # Call with style adaptation enabled
        result = rag.ask(question, context_chunks, adapt_to_style=True)
        
        # Check that the result is as expected
        self.assertIn("personalized", result.lower())
        
        # Verify the LLM was called
        mock_llm_instance.assert_called_once()
    
    @patch('src.rag.Llama')
    def test_ask_method_empty_context(self, mock_llama_class):
        """Test the ask method with empty context."""
        # Mock the Llama instance
        mock_llm_instance = MagicMock()
        mock_response = {
            "choices": [
                {"text": " This is an answer without much context."}
            ]
        }
        mock_llm_instance.return_value = mock_response
        mock_llama_class.return_value = mock_llm_instance
        
        rag = RAG()
        
        # Empty context
        context_chunks = []
        question = "What can you tell me?"
        
        result = rag.ask(question, context_chunks)
        
        # Should still work, even with empty context
        self.assertIsInstance(result, str)
    
    @patch('src.rag.Llama')
    def test_ask_method_handles_llm_exception(self, mock_llama_class):
        """Test that the ask method handles LLM exceptions gracefully."""
        # Mock the Llama instance to raise an exception
        mock_llm_instance = MagicMock()
        mock_llm_instance.side_effect = Exception("LLM processing error")
        mock_llama_class.return_value = mock_llm_instance
        
        rag = RAG()
        
        context_chunks = ["Some context"]
        question = "What is the answer?"
        
        result = rag.ask(question, context_chunks)
        
        # Should return error message
        self.assertIn("Error generating response", result)
    
    def test_ask_method_with_none_model(self):
        """Test ask method when model is None."""
        # Create a RAG instance without a model
        rag = RAG()
        rag.llm = None  # Manually set to None
        
        result = rag.ask("test question", ["test context"])
        
        # Should return error message
        self.assertIn("Error: Model not loaded", result)


if __name__ == '__main__':
    unittest.main()