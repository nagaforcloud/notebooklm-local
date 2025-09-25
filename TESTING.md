# Testing Documentation

This project includes comprehensive unit and integration tests for all major components.

## Running Tests

### Unit Tests
```bash
# Run all unit tests
python -m pytest tests/unit/ -v

# Run specific unit test file
python -m pytest tests/unit/test_ingest.py -v
python -m pytest tests/unit/test_embedder.py -v
python -m pytest tests/unit/test_rag.py -v
```

### Integration Tests
```bash
# Run all integration tests
python -m pytest tests/integration/ -v

# Run specific integration test
python -m pytest tests/integration/test_integration.py -v
```

### All Tests
```bash
# Run all tests (unit + integration)
python -m pytest tests/ -v
```

## Test Structure

- `tests/unit/` - Unit tests for individual modules
  - `test_ingest.py` - Tests for document ingestion functionality
  - `test_embedder.py` - Tests for embedding functionality  
  - `test_rag.py` - Tests for RAG (Retrieval-Augmented Generation) functionality

- `tests/integration/` - Integration tests for full workflows
  - `test_integration.py` - Tests for complete system workflows

- `tests/sample_data/` - Sample files for testing (PDF, TXT, DOCX)

## Demo Mode

To run the application in demo mode with sample data pre-loaded:

```bash
python -m streamlit run main.py demo=true
```

This will automatically create a sample notebook with example content for immediate testing.

## Test Coverage

The test suite covers:

- Document ingestion (PDF, DOCX, TXT)
- Text chunking and splitting
- Embedding generation and retrieval
- RAG question answering
- Integration between components
- Error handling
- Edge cases

## Running Sample Files

The test suite uses sample files in `tests/sample_data/`:
- `sample.txt` - Sample text file
- `sample.pdf` - Sample PDF file 
- `sample.docx` - Sample Word document