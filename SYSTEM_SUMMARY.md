# 📘 NotebookLM-Local: High-Level System Summary

A privacy-first, offline alternative to Google's NotebookLM, running entirely on local hardware with no cloud dependencies.

## 🔧 System Overview

NotebookLM-Local is a comprehensive AI research assistant that enables users to:
- Upload documents (PDF, TXT, DOCX)
- Automatically generate summaries
- Ask questions about content with answers grounded in sources (RAG)
- Organize knowledge into "notebooks"
- Listen to audio summaries (optional)
- Extend functionality through plugins
- Enjoy enhanced UX with copy-to-clipboard, feedback collection, and update checking

All processing happens **locally** — no data leaves the device.

## 🎨 UX Enhancements

### Copy-to-Clipboard Functionality
Users can easily copy AI responses with a single click, improving workflow efficiency.

### Enhanced Markdown Rendering
Responses are displayed with improved formatting and consistent styling that matches the application theme.

### Feedback Collection System
Integrated feedback form allows users to report bugs, suggest features, or provide general feedback directly from the application. The system automatically collects:
- Recent application logs for debugging
- System information (OS, Python version, app version)
- Feedback type and description

### Update Checking (Opt-in)
Optional update notifications inform users when new versions are available on GitHub, respecting user privacy by being disabled by default.

### Changelog Display
Automatically shows what's new when the application version changes, helping users understand new features and improvements.

## 🏗️ Architecture

### Core Components
```
┌─────────────────────────────────────────────────────────────┐
│                    USER INTERFACE                           │
│                   (Streamlit Web UI)                        │
├─────────────────────────────────────────────────────────────┤
│                APPLICATION LOGIC LAYER                     │
│  ┌───────────┐ ┌───────────┐ ┌────────────┐ ┌────────────┐ │
│  │ Document  │ │   RAG     │ │  Notebook  │ │   Chat     │ │
│  │Ingestion  │ │  Engine   │ │Management  │ │ Interface  │ │
│  └───────────┘ └───────────┘ └────────────┘ └────────────┘ │
├─────────────────────────────────────────────────────────────┤
│               PROCESSING & STORAGE LAYER                   │
│ ┌──────────┐ ┌────────────┐ ┌──────────────┐ ┌────────────┐ │
│ │  LLM     │ │Embeddings  │ │Vector Store  │ │Summarizer  │ │
│ │Qwen3-4B  │ │bge-micro-v2│ │Flat-file JSON│ │   Local    │ │
│ └──────────┘ └────────────┘ └──────────────┘ └────────────┘ │
├─────────────────────────────────────────────────────────────┤
│                   EXTENSION LAYER                           │
│       ┌──────────────┐    ┌────────────────┐               │
│       │   Plugins    │    │   Templates    │               │
│       │  (Python)    │    │   (YAML)       │               │
│       └──────────────┘    └────────────────┘               │
└─────────────────────────────────────────────────────────────┘
```
```
┌─────────────────────────────────────────────────────────────┐
│                    USER INTERFACE                           │
│                   (Streamlit Web UI)                        │
├─────────────────────────────────────────────────────────────┤
│                APPLICATION LOGIC LAYER                     │
│  ┌───────────┐ ┌───────────┐ ┌────────────┐ ┌────────────┐ │
│  │ Document  │ │   RAG     │ │  Notebook  │ │   Chat     │ │
│  │Ingestion  │ │  Engine   │ │Management  │ │ Interface  │ │
│  └───────────┘ └───────────┘ └────────────┘ └────────────┘ │
├─────────────────────────────────────────────────────────────┤
│               PROCESSING & STORAGE LAYER                   │
│ ┌──────────┐ ┌────────────┐ ┌──────────────┐ ┌────────────┐ │
│ │  LLM     │ │Embeddings  │ │Vector Store  │ │Summarizer  │ │
│ │Qwen3-4B  │ │bge-micro-v2│ │Flat-file JSON│ │   Local    │ │
│ └──────────┘ └────────────┘ └──────────────┘ └────────────┘ │
├─────────────────────────────────────────────────────────────┤
│                   EXTENSION LAYER                           │
│       ┌──────────────┐    ┌────────────────┐               │
│       │   Plugins    │    │   Templates    │               │
│       │  (Python)    │    │   (YAML)       │               │
│       └──────────────┘    └────────────────┘               │
└─────────────────────────────────────────────────────────────┘
```

## 📁 Project Structure

```
notebooklm-local/
├── config.py                 # Global configuration settings
├── main.py                   # Streamlit UI entry point
├── requirements.txt          # Python dependencies
├── README.md                 # Project documentation
├── PROJECT_SPEC.md          # Original project specification
├── PLUGIN_SYSTEM.md         # Plugin system documentation
├── VOICE_SETUP.md           # Voice I/O setup instructions
│
├── models/                  # Local LLM models (Qwen3-4B)
│   └── Qwen3-4B-Instruct-2507-Q4_K_M.gguf
│
├── src/                     # Core application modules
│   ├── rag.py              # Retrieval-Augmented Generation
│   ├── embedder.py         # Embedding generation
│   ├── ingest.py           # Document parsing and chunking
│   ├── summarizer.py        # Document summarization
│   ├── you_model.py        # Personal AI behavior modeling
│   ├── knowledge_graph.py  # Entity/relation extraction
│   ├── obsidian_sync.py    # Obsidian vault integration
│   ├── voice_utils.py      # Speech I/O processing
│   ├── template_manager.py # Prompt template system
│   ├── workflow_engine.py   # Template chaining workflows
│   ├── plugin_manager.py  # Plugin loading/execution
│   ├── privacy.py          # Data security features
│   ├── graph_visualization.py # Knowledge graph UI
│   ├── markdown_utils.py   # Markdown processing
│   └── ux_utils.py         # UX enhancement utilities
│
├── plugins/                 # User-extendable plugins
│   ├── logging_plugin.py   # Example: CSV logging
│   └── export_to_reminders.py # Example: macOS Reminders
│
├── templates/              # Prompt templates (YAML)
│   ├── explain_simply.yaml
│   ├── find_arguments.yaml
│   └── write_rebuttal.yaml
│
├── user_templates/         # User-created templates
│
├── notebooks/              # User data storage
│   └── {notebook_id}/      # Individual notebooks
│       ├── metadata.json   # Notebook metadata
│       ├── graph.json      # Knowledge graph data
│       └── {documents}      # Uploaded documents
│
├── settings/               # Application settings
│   └── obsidian_sync.json # Obsidian sync config
│
└── uploads/               # Temporary file storage
```

## 🌟 Key Features

### 1. Document Processing Pipeline
- **Ingestion**: Parse PDF/TXT/DOCX into clean text
- **Chunking**: Split into ~512-token segments for optimal retrieval
- **Embedding**: Generate vector representations with BAAI/bge-micro-v2
- **Storage**: Flat-file JSON/vector storage with cosine similarity

### 2. Retrieval-Augmented Generation (RAG)
- **Query Processing**: Convert questions to embeddings
- **Similarity Search**: Find relevant document chunks
- **Prompt Engineering**: Format context-aware prompts for LLM
- **Response Generation**: Generate answers grounded in sources

### 3. Personal AI Assistant ("You Model")
- **Behavior Tracking**: Learn user preferences and patterns
- **Style Adaptation**: Customize responses to user preferences
- **Topic Clustering**: Identify common interest areas
- **Insight Generation**: Provide behavioral analytics

### 4. Knowledge Graph
- **Entity Extraction**: Identify subjects, predicates, objects
- **Relationship Mapping**: Connect concepts across documents
- **Visualization**: Interactive D3.js force-directed graphs
- **Search**: Query relationships and entities

### 5. Obsidian Integration
- **Two-Way Sync**: Import/export markdown notes
- **Vault Management**: Automatic scanning and ingestion
- **Backlink Creation**: Maintain relationship references
- **YAML Frontmatter**: Metadata preservation

### 6. Voice Interface
- **Speech-to-Text**: Offline Whisper.cpp transcription
- **Text-to-Speech**: Piper voice synthesis
- **Audio Controls**: Record/playback functionality
- **System Integration**: macOS/Linux audio tools

### 7. Template System
- **Prompt Templates**: Pre-defined interaction patterns
- **Variable Substitution**: Dynamic content insertion
- **Workflow Chains**: Multi-step template execution
- **User Customization**: Create/edit templates in-app

### 8. Plugin Architecture
- **Extensible Design**: Drop-in Python modules
- **Event Hooks**: on_ingest, on_question triggers
- **UI Integration**: Dynamic button addition
- **Security Model**: Opt-in execution with warnings

## 🧠 Technology Stack

### Core Technologies
- **LLM**: Qwen3-4B-Instruct (GGUF format)
- **Framework**: llama.cpp with Metal acceleration
- **Embeddings**: sentence-transformers/BAAI/bge-micro-v2
- **UI**: Streamlit web interface
- **Storage**: Flat-file JSON/NPY persistence

### Supporting Libraries
- **NLP**: NLTK, spaCy patterns, regex
- **Audio**: Whisper.cpp, Piper-TTS, PyAudio
- **Parsing**: PyMuPDF, python-docx
- **ML**: scikit-learn, numpy, torch
- **Utils**: PyYAML, tqdm, pydantic

## 🔒 Privacy & Security

### Zero Data Transmission
- All processing happens locally
- No cloud APIs or external services
- Self-contained data storage

### Data Protection Features
- **Secure Deletion**: srm-style file overwriting
- **Auto-Expiration**: Set TTL for notebooks
- **Encryption**: Optional file encryption
- **Access Control**: File system permissions

### Plugin Security Model
- **Opt-in Only**: Plugins disabled by default
- **Code Review**: Users must inspect plugin code
- **Execution Warnings**: Clear security notifications
- **Interface Validation**: Structured plugin contracts

## 🚀 Performance Characteristics

### Hardware Requirements
- **CPU**: Apple Silicon M1/M2/M3 recommended
- **RAM**: 16GB+ for optimal performance
- **Storage**: ~5GB minimum (models + dependencies)
- **GPU**: Metal acceleration for faster inference

### Resource Usage
- **Startup**: ~2-5 seconds (model loading)
- **Inference**: 3-8 seconds per query
- **Memory**: ~8-12GB peak usage
- **Storage**: ~2.5GB base footprint

## 🛠️ Extensibility Points

### Plugin System
```python
# plugins/example_plugin.py
def on_ingest(notebook_id, file_path):
    """Called when documents are processed"""
    pass

def on_question(question):
    """Called when questions are asked"""
    pass

def get_ui_elements():
    """Add buttons to UI"""
    return [{"type": "button", "label": "Export PDF", "action": "export_pdf"}]
```

### Template System
```yaml
# templates/explain_simply.yaml
name: Explain Simply
prompt: |
  Explain as if to a 12-year-old.
  Context: {{context}}
  Question: {{query}}
variables: [context, query]
hotkey: Ctrl+E
```

## 📈 Use Cases

### Academic Research
- Literature review automation
- Argument analysis and counterpoint generation
- Citation management integration

### Business Intelligence
- Market research synthesis
- Competitor analysis workflows
- Executive summary generation

### Personal Knowledge Management
- Book/article digestion
- Idea organization and linking
- Learning path optimization

## 🎯 Future Roadmap

### Short Term
- Enhanced RAG algorithms
- Improved UI/UX design
- Additional document formats

### UX Improvements
- Copy-to-clipboard functionality for responses
- Enhanced Markdown rendering in chat
- Feedback form with log collection
- Update checking (opt-in)
- Changelog display on version change
- Mobile application development

### Long Term
- Distributed processing capabilities
- Collaborative features
- Advanced visualization tools
- Cross-platform desktop apps

## 📄 License Information

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

Commercial redistribution requires explicit permission from the maintainers.