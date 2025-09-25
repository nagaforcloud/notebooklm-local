# config.py — Updated for Qwen3-4B-Instruct

import os

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(ROOT_DIR, "models")
NOTEBOOKS_DIR = os.path.join(ROOT_DIR, "notebooks")
INDEX_FILE = os.path.join(NOTEBOOKS_DIR, "index.json")

# 🔁 Updated Model Settings
MODEL_PATH = os.path.join(MODELS_DIR, "Qwen3-4B-Instruct-2507-Q4_K_M.gguf")
MODEL_N_CTX = 8192              # Can go up to 32k, but 8k is safer for RAM
MODEL_N_THREADS = 4
MODEL_N_GPU_LAYERS = 1          # Offload to GPU via Metal
MODEL_ROPE_SCALING = True       # Required for longer contexts

# Embedding model (still lightweight)
EMBEDDING_MODEL_NAME = "BAAI/bge-micro-v2"
EMBEDDING_SIZE = 384

# Chunking
CHUNK_SIZE = 512                # Qwen handles longer context better
CHUNK_OVERLAP = 64

# Plugins
ENABLE_PLUGINS = True          # Set to True to enable plugin system

# App
APP_TITLE = "Local RAG & Notebook Application"

# Version
VERSION = "1.0.0"
