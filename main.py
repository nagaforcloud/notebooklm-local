import streamlit as st
import os
import json
import uuid
from datetime import datetime
from src.ingest import ingest_document
from src.embedder import Embedder
from src.rag import RAG
from src.summarizer import Summarizer
from config import APP_TITLE, NOTEBOOKS_DIR

# Initialize session state
if 'current_notebook' not in st.session_state:
    st.session_state.current_notebook = None
if 'notebooks' not in st.session_state:
    st.session_state.notebooks = []
if 'summary' not in st.session_state:
    st.session_state.summary = ""
if 'chunks' not in st.session_state:
    st.session_state.chunks = []

# Create necessary directories
os.makedirs(NOTEBOOKS_DIR, exist_ok=True)
os.makedirs("uploads", exist_ok=True)

# Initialize components
embedder = Embedder()
rag = RAG()
summarizer = Summarizer()

# Function to load notebooks
def load_notebooks():
    notebooks = []
    if os.path.exists(NOTEBOOKS_DIR):
        for item in os.listdir(NOTEBOOKS_DIR):
            item_path = os.path.join(NOTEBOOKS_DIR, item)
            if os.path.isdir(item_path):
                # Try to read the notebook name from metadata
                metadata_path = os.path.join(item_path, "metadata.json")
                try:
                    with open(metadata_path, "r") as f:
                        metadata = json.load(f)
                        notebook_name = metadata.get("name", item)
                except:
                    # If metadata file doesn't exist or is invalid, use the ID
                    notebook_name = item
                notebooks.append({"id": item, "name": notebook_name})
    return notebooks

# Function to create a new notebook
def create_notebook(name):
    notebook_id = str(uuid.uuid4())
    notebook_path = os.path.join(NOTEBOOKS_DIR, notebook_id)
    os.makedirs(notebook_path, exist_ok=True)
    
    # Create notebook metadata
    metadata = {
        "id": notebook_id,
        "name": name,
        "created_at": datetime.now().isoformat(),
        "files": []
    }
    
    with open(os.path.join(notebook_path, "metadata.json"), "w") as f:
        json.dump(metadata, f)
    
    return notebook_id

# Function to save file to notebook
def save_file_to_notebook(notebook_id, file_path):
    notebook_path = os.path.join(NOTEBOOKS_DIR, notebook_id)
    metadata_path = os.path.join(notebook_path, "metadata.json")
    
    # Load metadata
    with open(metadata_path, "r") as f:
        metadata = json.load(f)
    
    # Add file to metadata
    filename = os.path.basename(file_path)
    metadata["files"].append(filename)
    
    # Save updated metadata
    with open(metadata_path, "w") as f:
        json.dump(metadata, f, indent=2)
    
    # Copy file to notebook directory
    import shutil
    shutil.copy(file_path, os.path.join(notebook_path, filename))

# Function to process uploaded files
def process_files(uploaded_files, notebook_id):
    all_chunks = []
    for uploaded_file in uploaded_files:
        # Save temporarily to process
        temp_path = os.path.join("uploads", uploaded_file.name)
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        try:
            # Process file through ingest pipeline
            chunks = ingest_document(temp_path)
            all_chunks.extend(chunks)
            
            # Save file to notebook
            save_file_to_notebook(notebook_id, temp_path)
            
            st.success(f"Processed {uploaded_file.name}")
        except Exception as e:
            st.error(f"Error processing {uploaded_file.name}: {str(e)}")
        finally:
            # Clean up temp file
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    if all_chunks:
        # Store chunks in session state
        st.session_state.chunks = all_chunks
        
        # Generate embeddings
        with st.spinner("Generating embeddings..."):
            embeddings = embedder.embed_chunks(all_chunks)
        
        # Generate summary
        with st.spinner("Generating summary..."):
            summary = summarizer.summarize_chunks(all_chunks)
            st.session_state.summary = summary
            
        st.success("Documents processed successfully!")
        return True
    return False

# Streamlit UI
st.set_page_config(page_title=APP_TITLE, layout="wide")

# Title
st.title(APP_TITLE)

# Sidebar
with st.sidebar:
    st.header("Notebooks")
    
    # Load notebooks
    st.session_state.notebooks = load_notebooks()
    
    # Create new notebook
    with st.form("new_notebook_form"):
        notebook_name = st.text_input("New Notebook Name")
        create_notebook_btn = st.form_submit_button("Create Notebook")
        
        if create_notebook_btn and notebook_name:
            notebook_id = create_notebook(notebook_name)
            st.session_state.current_notebook = notebook_id
            st.session_state.notebooks = load_notebooks()
            st.success(f"Created notebook: {notebook_name}")
            st.rerun()
    
    # Notebook selection
    if st.session_state.notebooks:
        # Create lists for display names and IDs
        notebook_names = [nb["name"] for nb in st.session_state.notebooks]
        notebook_ids = [nb["id"] for nb in st.session_state.notebooks]
        
        # Find the index of the currently selected notebook
        current_index = 0
        if st.session_state.current_notebook:
            for i, nb_id in enumerate(notebook_ids):
                if nb_id == st.session_state.current_notebook:
                    current_index = i
                    break
        
        selected_index = st.selectbox(
            "Select Notebook",
            range(len(notebook_names)),
            format_func=lambda i: notebook_names[i],
            index=current_index
        )
        st.session_state.current_notebook = notebook_ids[selected_index]
    else:
        st.info("No notebooks yet. Create one above!")

# Main content
if st.session_state.current_notebook:
    # File uploader
    uploaded_files = st.file_uploader(
        "Upload PDF, TXT, or DOCX files",
        type=["pdf", "txt", "docx"],
        accept_multiple_files=True
    )
    
    if uploaded_files:
        with st.spinner("Processing documents..."):
            process_files(uploaded_files, st.session_state.current_notebook)
    
    # Display summary if available
    if st.session_state.summary:
        st.subheader("Document Summary")
        st.info(st.session_state.summary)
        
        # Listen button (stub)
        if st.button("Listen 🎧"):
            st.info("Audio generation is not implemented yet.")
    
    # Chat interface
    st.subheader("Ask Questions About Your Documents")
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask a question about your documents..."):
        # Add user message to chat
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate response
        if st.session_state.chunks:
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    # Get relevant chunks
                    relevant_chunks = embedder.retrieve_similar(prompt, top_k=3)
                    
                    # Get answer from RAG
                    answer = rag.ask(prompt, relevant_chunks)
                    
                    # Display response
                    st.markdown(answer)
                    
                    # Add to chat history
                    st.session_state.messages.append({"role": "assistant", "content": answer})
        else:
            with st.chat_message("assistant"):
                st.warning("Please upload documents first to ask questions.")
                st.session_state.messages.append({"role": "assistant", "content": "Please upload documents first to ask questions."})
else:
    st.info("Please create or select a notebook to get started.")

# Footer
st.markdown("---")
st.caption("NotebookLM Local - Your private AI research assistant")