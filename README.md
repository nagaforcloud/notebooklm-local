# 📘 NotebookLM-Local

A privacy-first, offline alternative to Google's NotebookLM, running entirely on your local machine with no cloud dependencies.

![NotebookLM-Local Demo](https://placehold.co/800x400?text=NotebookLM-Local+Interface+Screenshot)

## 🎯 Overview

NotebookLM-Local is a powerful AI research assistant that allows you to:
- Upload documents (PDF, TXT, DOCX)
- Automatically generate summaries
- Ask questions about your content
- Get answers grounded in your uploaded sources (RAG)
- Organize knowledge into "notebooks"
- (Optional) Listen to audio summaries

All processing happens **locally** — no data leaves your device.

## 🌟 Features

### ✨ Enhanced UX Features
- **Copy-to-Clipboard**: Easily copy AI responses with one click
- **Improved Markdown Rendering**: Better formatting for AI responses
- **Feedback Collection**: Send bug reports and feature requests directly from the app
- **Update Checking**: Optional update notifications from GitHub
- **Changelog Modal**: See what's new when updating versions

See [UX Features Documentation](UX_FEATURES.md) for detailed information.

| Feature | Description |
|--------|-------------|
| 📂 Document Ingestion | Parse PDF/TXT/DOCX into clean text chunks |
| 🔤 Text Chunking | Split into ~512-token segments for better retrieval |
| 🧠 Local LLM | Qwen-3 4B parameter model via llama.cpp with Metal acceleration |
| 🌐 Embeddings | Generate with lightweight local model (`BAAI/bge-micro-v2`) |
| 🗃️ Vector Store | Flat-file storage with cosine similarity |
| 🔍 RAG Engine | Retrieve relevant chunks → prompt LLM locally |
| 📝 Summarization | Auto-summarize each document after upload |
| 📚 Notebook Management | Create, delete, switch between notebooks |
| 🎧 Voice Interface | Optional: TTS summary using Piper or pyttsx3 |
| 🔌 Extensible | Plugin system for custom functionality |
| 🔒 Privacy First | All processing happens locally |
| 🛠️ Setup Automation | Automated setup with idempotent design |

## 🧱 System Architecture

```mermaid
graph TD
    A[User Interface] --> B[Document Ingestion]
    A --> C[RAG Engine]
    A --> D[Notebook Management]
    A --> E[Voice Interface]
    A --> F[Plugin System]
    
    B --> G[PDF/TXT/DOCX Parser]
    G --> H[Text Chunking]
    H --> I[Embedding Generation]
    I --> J[Vector Storage]
    
    C --> K[Query Processing]
    K --> L[Embedding Search]
    L --> J
    L --> M[LLM Inference]
    M --> A
    
    D --> N[Notebook Creation]
    D --> O[Notebook Switching]
    
    E --> P[Speech-to-Text]
    E --> Q[Text-to-Speech]
    
    F --> R[Plugin Loading]
    F --> S[Plugin Hooks]
    
    subgraph "Offline Processing"
        G
        H
        I
        J
        K
        L
        M
        N
        O
        P
        Q
        R
        S
    end
```

## 🚀 Quick Start

### Prerequisites

- macOS with Apple Silicon (M1/M2/M3) recommended
- Python 3.9 or higher
- 16GB+ RAM recommended

### Automated Setup (Recommended)

The easiest way to get started is with the automated setup script:

```bash
# Clone the repository
git clone https://github.com/yourusername/notebooklm-local.git
cd notebooklm-local

# Run the automated setup
./scripts/setup_notebooklm.sh
```

This script will:
1. Create a virtual environment
2. Install all Python dependencies
3. Download required models
4. Verify system compatibility
5. Provide detailed status updates

### Manual Setup

If you prefer manual setup:

1. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Download models:**
   - Download `Qwen3-4B-Instruct-2507-Q4_K_M.gguf` from Hugging Face
   - Place in `models/` directory
   - Download Piper voice model from GitHub
   - Place in `models/` directory

4. **Verify setup:**
   ```bash
   python scripts/verify_requirements.py
   ```

### Usage

1. **Start the application:**
   ```bash
   streamlit run main.py
   ```

2. **Open your browser:**
   - Navigate to `http://localhost:8501`

3. **Create a notebook:**
   - Use the sidebar to create a new notebook
   - Give it a meaningful name

4. **Upload documents:**
   - Click "Upload PDF, TXT, or DOCX files"
   - Select one or more documents
   - Wait for processing to complete

5. **Interact with your documents:**
   - Read the auto-generated summary
   - Ask questions in the chat interface
   - Get answers grounded in your sources

## 🛠️ Setup Automation

NotebookLM includes a comprehensive setup automation system that handles all installation steps:

### Features:
- **System Checks**: Verifies macOS (Apple Silicon) with sufficient RAM
- **Python Packages**: Installs all required dependencies from `requirements.txt`
- **Model Downloads**: Retrieves LLM, TTS, and STT models automatically
- **Metal Support**: Verifies Apple Silicon acceleration for llama.cpp
- **Idempotent**: Safe to re-run multiple times without side effects

For detailed information about the setup automation, see [SETUP_AUTOMATION.md](SETUP_AUTOMATION.md).

## 📁 Project Structure

```
notebooklm-local/
├── README.md              # This file
├── PROJECT_SPEC.md        # Project specification
├── SETUP_AUTOMATION.md    # Setup automation documentation
├── requirements.txt       # Python dependencies
├── main.py               # Streamlit entry point
├── config.py             # Paths and model settings
├── scripts/              # Setup and maintenance scripts
│   ├── setup.py              # Python setup automation
│   ├── setup_notebooklm.sh   # Shell setup script
│   └── verify_requirements.py # Dependency verification
├── src/
│   ├── ingest.py         # Load & split documents
│   ├── embedder.py       # Generate/store embeddings
│   ├── rag.py            # Query + LLM interface
│   ├── summarizer.py     # Summarize with LLM
│   ├── privacy.py        # Secure deletion and expiry
│   ├── you_model.py      # Personal AI behavior modeling
│   ├── graph_visualization.py # Knowledge graph visualization
│   ├── obsidian_sync.py  # Obsidian vault sync
│   ├── voice_utils.py    # Voice I/O processing
│   ├── template_manager.py # Prompt template system
│   ├── workflow_engine.py # Template workflow chaining
│   ├── plugin_manager.py # Plugin loading and execution
│   ├── knowledge_graph.py # Knowledge graph extraction
│   └── utils.py          # Helper functions
├── models/               # LLM models (not included in repo)
│   └── Qwen3-4B-Instruct-2507-Q4_K_M.gguf
├── notebooks/            # User notebooks (auto-generated)
│   └── {notebook_id}/
│       ├── metadata.json
│       ├── sources/
│       ├── embeds.npy
│       └── chunks.json
├── uploads/              # Temporary upload directory
├── summaries/            # Generated summaries
├── piper/                # Optional: TTS (not implemented)
└── plugins/              # User-extendable plugins
```

## ⚙️ Configuration

The `config.py` file contains all the configuration settings:

```python
# Model settings
MODEL_PATH = "models/Qwen3-4B-Instruct-2507-Q4_K_M.gguf"
MODEL_N_CTX = 8192              # Context window
MODEL_N_THREADS = 4             # CPU threads
MODEL_N_GPU_LAYERS = 1          # GPU layers (Metal)
MODEL_ROPE_SCALING = True       # Enable for longer contexts

# Embedding model
EMBEDDING_MODEL_NAME = "BAAI/bge-micro-v2"
EMBEDDING_SIZE = 384

# Chunking
CHUNK_SIZE = 512                # Tokens per chunk
CHUNK_OVERLAP = 64              # Overlap between chunks

# App
APP_TITLE = "Local NotebookLM (Qwen3 Backend)"
```

## 🤖 Models

### Main LLM (Qwen-3)

We use Qwen-3 as our primary language model:
- **Model**: Qwen3-4B-Instruct
- **Format**: GGUF Q4_K_M quantization
- **Size**: ~2.4 GB
- **Capabilities**: 
  - Strong reasoning and language understanding
  - Good for question answering and summarization
  - Optimized for Apple Silicon with Metal acceleration

### Embedding Model (BGE-Micro)

For generating embeddings:
- **Model**: BAAI/bge-micro-v2
- **Dimensions**: 384
- **Size**: ~110 MB
- **Capabilities**:
  - Efficient semantic similarity
  - Good for retrieval tasks
  - Lightweight and fast

## 🛠️ Development

### Code Structure

1. **Document Ingestion Pipeline**
   - Input: PDF, TXT, DOCX
   - Tools: PyMuPDF, python-docx
   - Output: Cleaned text → split into chunks (~512 tokens)
   - Save: Per-notebook folder under `notebooks/{id}/sources/`

2. **Embedding Generation**
   - Model: `sentence-transformers/BAAI-bge-micro-v2`
   - For each chunk:
     - Generate embedding (384-dim)
     - Store in flat-file format (`embeddings.npy` + `chunks.json`)

3. **Retrieval-Augmented Generation (RAG)**
   - On user query:
     - Encode question → embedding
     - Query local index → top-3 similar chunks
     - Format prompt for Qwen-3:
       ```
       《system
       You are a helpful assistant that answers questions based on the provided context.》
       《user
       Using only the context below, answer concisely.

       Context:
       {{chunk1}}
       {{chunk2}}

       Question: {{query}}》
       《assistant
       ```
     - Send to local LLM via llama.cpp
     - Stream response back to UI

4. **Summarization Module**
   - After ingestion:
     - Combine key chunks or full text
     - Prompt: "Summarize this document in 3–5 sentences."
     - Run on local LLM
     - Save result to `summaries/` directory

### Adding New Features

1. **New Document Types**
   - Add parser in `src/ingest.py`
   - Update file type validation
   - Test with various document formats

2. **Enhanced RAG**
   - Improve chunking algorithm
   - Add metadata filtering
   - Implement hybrid search

3. **Better UI**
   - Add document preview
   - Implement search history
   - Add dark mode

## 🧪 Testing

Run the application to test all features:

```bash
streamlit run main.py
```

Test scenarios:
1. Upload different document types (PDF, TXT, DOCX)
2. Verify automatic summarization
3. Test question answering with various queries
4. Check notebook management functionality
5. Verify error handling for malformed documents

## 📈 Performance

### System Requirements

| Component | Minimum | Recommended |
|----------|---------|-------------|
| OS | macOS 12+ | macOS 13+ |
| CPU | M1 chip | M2/M3 chip |
| RAM | 16GB | 32GB |
| Storage | 5GB free | 10GB free |

### Benchmarks

| Task | Time (approx.) | Notes |
|------|----------------|-------|
| Document Ingestion (10 pages) | 2-5 seconds | Depends on content complexity |
| Embedding Generation (100 chunks) | 5-10 seconds | First-time only |
| Question Answering | 3-8 seconds | Depends on context length |
| Summarization | 5-15 seconds | Depends on document length |

## 🔒 Privacy & Security

- **Zero Data Collection**: No data leaves your device
- **Local Processing**: All AI processing happens locally
- **No Internet Required**: Works completely offline
- **File Encryption**: Optional file encryption for sensitive documents

## 🆘 Troubleshooting

### Common Issues

1. **Model not loading**
   - Check if `Qwen3-4B-Instruct-2507-Q4_K_M.gguf` is in the `models/` directory
   - Verify the model path in `config.py`

2. **Import errors**
   - Ensure all dependencies are installed: `pip install -r requirements.txt`
   - Check Python version compatibility

3. **Memory issues**
   - Reduce `MODEL_N_CTX` in `config.py`
   - Close other applications to free up RAM

4. **Slow performance**
   - Ensure Metal acceleration is enabled
   - Check if GPU layers are being used

### Getting Help

1. Check the [Issues](https://github.com/yourusername/notebooklm-local/issues) tab
2. Submit a bug report with detailed steps to reproduce
3. Include system information and error messages

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a pull request

### Areas for Contribution

- UI/UX improvements
- Additional document format support
- Enhanced RAG algorithms
- Performance optimizations
- Documentation improvements

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Qwen-3](https://github.com/QwenLM/Qwen3) by Tongyi Lab
- [llama.cpp](https://github.com/ggerganov/llama.cpp) for efficient LLM inference
- [Sentence Transformers](https://github.com/UKPLab/sentence-transformers) for embeddings
- [Streamlit](https://streamlit.io/) for the web interface
- [PyMuPDF](https://github.com/pymupdf/PyMuPDF) for PDF processing
- [python-docx](https://github.com/python-openxml/python-docx) for DOCX processing

## 📞 Contact

For questions, suggestions, or feedback:
- Open an issue on GitHub
- Email: [your-email@example.com](mailto:your-email@example.com)

---

*NotebookLM-Local: Your private AI research assistant, running entirely on your device.*