# 📘 NotebookLM-Local: Project Specification

A privacy-first, offline alternative to Google's NotebookLM, running entirely on Apple Silicon (M1 Mac) with no cloud dependencies.

---

## 🎯 Goal

Build a local desktop/web application where users can:

1. Upload documents (PDF, TXT, DOCX).
2. Automatically generate summaries.
3. Ask questions about the content.
4. Get answers grounded in uploaded sources (RAG).
5. Organize knowledge into "notebooks".
6. (Optional) Listen to audio summaries.

All processing must happen **locally** — no data leaves the device.

---

## 💡 Core Features

| Feature | Description |
|-------|-------------|
| 📂 Document Ingestion | Parse PDF/TXT/DOCX into clean text chunks |
| 🔤 Text Chunking | Split into ~256-token segments for better retrieval |
| 🧠 Local LLM | Use ≤4B parameter model via MLX or llama.cpp |
| 🌐 Embeddings | Generate with lightweight local model (e.g., `bge-micro-v2`) |
| 🗃️ Vector Store | Prefer **RudraDB**; else use flat-file + cosine similarity |
| 🔍 RAG Engine | Retrieve relevant chunks → prompt LLM locally |
| 📝 Summarization | Auto-summarize each document after upload |
| 📚 Notebook Management | Create, delete, switch between notebooks |
| 🎧 Audio Output | Optional: TTS summary using Piper or pyttsx3 |
| 🖥️ UI | Streamlit-based web interface (lightweight, fast) |

---

## 🔧 Technical Constraints

| Requirement | Choice |
|----------|--------|
| Platform | macOS (Apple Silicon M1 Air, 16GB RAM) |
| LLM Backend | **MLX** (preferred) or **llama.cpp** (GGUF + Metal) |
| No Ollama | ❌ Do not use Ollama or Docker |
| Model Size | ≤ 4B parameters, quantized to **Q4_K_M** |
| Embedding Model | `BAAI/bge-micro-v2` or `all-MiniLM-L6-v2` |
| Vector DB | **RudraDB** *(if usable)*, else flat `.npy` + JSON |
| Language | Python (with optional Rust if RudraDB needed) |
| UI Framework | **Streamlit** (simple), or Tauri later |
| Audio | **Piper TTS** (small voice models) or `pyttsx3` |
| Offline Only | No network calls to OpenAI, Anthropic, etc. |

---

## 🧱 System Architecture

### 1. Document Ingestion Pipeline
- Input: PDF, TXT, DOCX
- Tools:
  - PDF: `PyMuPDF` (`fitz`)
  - TXT: built-in `open()`
  - DOCX: `python-docx`
- Output: Cleaned text → split into chunks (~256 tokens)
- Save: Per-notebook folder under `notebooks/{id}/sources/`

### 2. Embedding Generation
- Model: `sentence-transformers/BAAI-bge-micro-v2`
- For each chunk:
  - Generate embedding (384-dim)
  - Store in:
    - Primary: **RudraDB** collection per notebook
    - Fallback: `embeddings.npy` + `chunks.json` metadata
- Indexing: Include source filename, chunk ID, text

### 3. Retrieval-Augmented Generation (RAG)
- On user query:
  - Encode question → embedding
  - Query RudraDB (or local index) → top-3 similar chunks
  - Format prompt:
    ```
    [INST] Using only the context below, answer briefly and accurately.

    Context:
    {{chunk1}}
    {{chunk2}}

    Question: {{query}} [/INST]
    ```
  - Send to local LLM via:
    - MLX: direct inference
    - llama.cpp: Python bindings with Metal GPU layers
  - Stream response back to UI

### 4. Summarization Module
- After ingestion:
  - Combine key chunks or full text
  - Prompt: “Summarize this document in 3–5 sentences.”
  - Run on local LLM
  - Save result to `notebooks/{id}/summary.txt`

### 5. Notebook Management
- Each notebook has:
  - Unique ID
  - Name
  - Creation date
  - List of source files
  - Path to vector store or data folder
- Metadata stored in `notebooks/index.json`

### 6. Audio Summary (Optional)
- Use **Piper TTS**:
  - Pre-download small voice (e.g., `en_US-lessac-low`)
  - Convert summary → `.wav` file
  - Play in browser via Streamlit audio widget
- Fallback: `pyttsx3` (no internet, robotic voice)

### 7. User Interface
- Built with **Streamlit**
- Layout:
  - Sidebar: Notebook list + "New Notebook"
  - Main Area:
    - File uploader
    - Display auto-generated summary
    - Chat box: input question → show answer
    - Button: "Listen to Summary" (if enabled)
- Minimal design, mobile-friendly

---

## 📁 Project Structure

notebooklm-local/
├── PROJECT_SPEC.md ← This file
├── requirements.txt ← Python deps
├── main.py ← Streamlit entry point
├── config.py ← Paths, model settings
├── src/
│ ├── ingest.py ← Load & split docs
│ ├── embedder.py ← Generate/store embeddings
│ ├── rag.py ← Query + LLM call
│ ├── summarizer.py ← Summarize with LLM
│ └── utils.py ← Helpers (clean_text, cosine_sim, etc.)
├── models/
│ └── phi-3-mini-4k-instruct.Q4_K_M.gguf ← Example GGUF model
├── notebooks/
│ └── nb1/
│ ├── sources/
│ ├── chunks.json
│ ├── summary.txt
│ └── rudradb/ ← Or embeddings.npy + metadata
├── piper/ ← Optional: bundled TTS
│ └── piper_binary
│ └── voices/
└── README.md ← Setup guide


---

## ⚙️ Model Recommendations (≤4B, M1-Friendly)

| Model | Format | Size | Source |
|------|--------|------|--------|
| `phi-3-mini-4k-instruct` | GGUF Q4_K_M | ~2.2 GB | [TheBloke on HF](https://huggingface.co/TheBloke/Phi-3-mini-4k-instruct-GGUF) |
| `mlx-community/phi-3-mini-4k-instruct` | MLX | ~2.1 GB | [Hugging Face](https://huggingface.co/mlx-community/phi-3-mini-4k-instruct) |
| `TinyLlama-1.1B` | GGUF Q4_K_M | ~700 MB | Good speed, weaker reasoning |
| `SmolLM-360M` | GGUF | ~300 MB | Ultra-light, basic QA only |

> ✅ Download one and place in `models/`

---

## 📦 Required Python Dependencies

```txt
llama-cpp-python[metal]>=0.2.0
sentence-transformers>=2.5.0
pymupdf>=1.23.21        # for PDF
python-docx>=0.8.11     # for DOCX
streamlit>=1.30.0
torch>=2.0.0            # required by sentence-transformers
numpy>=1.24.0
pydub>=0.25.1           # for audio handling (if using Piper)


