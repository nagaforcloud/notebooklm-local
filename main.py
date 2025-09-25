import streamlit as st
st.set_page_config(page_title="Local RAG & Notebook Application", layout="centered", initial_sidebar_state="expanded")
import streamlit.components.v1 as components
import os
import sys
from datetime import datetime
from src.embedder import Embedder
from src.rag import RAG
from src.summarizer import Summarizer
from src.privacy import check_expired_notebooks
from src.error_handler import check_model_availability
from src.you_model import you_model
from src.obsidian_sync import obsidian_sync
from src.voice_utils import voice_processor
from src.template_manager import template_manager
from src.workflow_engine import workflow_engine
from src.plugin_manager import plugin_manager
from src.error_handler import logger, ModelError
from src.user_personas import get_persona_by_id, get_all_personas
from src.utils import PerformanceMonitor
from config import APP_TITLE, NOTEBOOKS_DIR, ENABLE_PLUGINS, MODEL_PATH, VERSION

# Import UI components
from ui.session_state import initialize_session_state
from ui.components import apply_dark_mode_css, show_onboarding_modal, apply_keyboard_shortcuts, load_persona_from_config
from ui.documents_tab import render_documents_tab
from ui.chat_tab import render_chat_tab
from ui.privacy_tab import render_privacy_tab
from ui.you_model_tab import render_you_model_tab
from ui.graph_view_tab import render_graph_view_tab
from ui.templates_tab import render_templates_tab
from src.notebook_manager import load_notebooks, create_notebook
from src.background_processor import cached_rag_ask, prewarm_llm
from src.ux_utils import send_feedback, check_for_updates, display_changelog_modal
import tempfile
from pathlib import Path
import json

# Check for demo mode
if 'demo' in sys.argv or 'demo=true' in sys.argv:
    DEMO_MODE = True
else:
    DEMO_MODE = False

# Initialize session state
initialize_session_state()

# Create necessary directories
os.makedirs(NOTEBOOKS_DIR, exist_ok=True)
os.makedirs("uploads", exist_ok=True)

# Demo mode setup
if DEMO_MODE:
    st.info("🎯 Demo Mode Active - Loading sample notebook...")
    
    # Create a sample notebook with sample data
    from src.ingest import ingest_document
    
    # Create a sample notebook if one doesn't exist yet
    if not hasattr(st.session_state, 'demo_notebook_created') or not st.session_state.demo_notebook_created:
        # Create a temporary sample file for demo
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as temp_file:
            temp_file.write("""
# Introduction to Machine Learning

Machine learning is a method of data analysis that automates analytical model building. 
It is a branch of artificial intelligence based on the idea that systems can learn from data, 
identify patterns and make decisions with minimal human intervention.

## Types of Machine Learning

1. Supervised Learning: The algorithm learns from labeled training data
2. Unsupervised Learning: The algorithm learns from unlabeled data
3. Reinforcement Learning: The algorithm learns by interacting with an environment

## Applications

- Image recognition
- Speech recognition  
- Medical diagnosis
- Financial analysis
- Recommendation systems

Machine learning algorithms build a model based on training data in order to make predictions 
or decisions without being explicitly programmed to do so.
            """)
            temp_filename = temp_file.name
        
        try:
            # Create a new notebook
            demo_notebook_id = create_notebook("Demo Notebook")
            
            # Process the sample file
            demo_chunks = ingest_document(temp_filename, demo_notebook_id)
            
            # Set the current notebook to the demo notebook
            st.session_state.current_notebook = demo_notebook_id
            st.session_state.chunks = demo_chunks
            
            # Create a summary
            if len(demo_chunks) > 0:
                summary_text = "This is a demo notebook about Machine Learning concepts. It covers introduction to ML, types of ML, and applications."
                st.session_state.summary = summary_text
                
                # Update notebook metadata with summary
                notebook_path = Path(NOTEBOOKS_DIR) / demo_notebook_id
                metadata_path = notebook_path / "metadata.json"
                if metadata_path.exists():
                    with open(metadata_path, 'r') as f:
                        metadata = json.load(f)
                    metadata['summary'] = summary_text
                    with open(metadata_path, 'w') as f:
                        json.dump(metadata, f, indent=2)
            
            st.session_state.demo_notebook_created = True
            st.success("Demo notebook loaded successfully!")
            
            # Clean up temp file
            os.unlink(temp_filename)
            
        except Exception as e:
            logger.error(f"Error creating demo notebook: {e}")
            st.error("Failed to load demo notebook")

# Initialize components with error handling
try:
    embedder = Embedder()
except ModelError as e:
    error_msg = f"Failed to initialize Embedder: {e.message}"
    logger.error(error_msg)
    if e.suggestion:
        logger.info(f"Suggestion: {e.suggestion}")
    st.error(error_msg)
    if e.suggestion:
        st.info(f"💡 Suggestion: {e.suggestion}")
    embedder = None
except Exception as e:
    error_msg = f"Unexpected error initializing Embedder: {str(e)}"
    logger.error(error_msg)
    st.error(error_msg)
    embedder = None

from src.utils import PerformanceMonitor

try:
    # Initialize performance monitor
    perf_monitor = PerformanceMonitor()
    
    # Check memory before initializing models
    if perf_monitor.check_memory_usage(threshold_gb=10):
        st.warning("⚠️ High memory usage detected. Consider closing other applications.")
    
    # Initialize RAG with performance monitoring
    rag = perf_monitor.measure_duration("RAG model initialization", lambda: RAG())
    
    # Check if initialization took too long
    # The measure_duration function already logs this
    
except ModelError as e:
    error_msg = f"Failed to initialize RAG: {e.message}"
    logger.error(error_msg)
    if e.suggestion:
        logger.info(f"Suggestion: {e.suggestion}")
    st.error(error_msg)
    if e.suggestion:
        st.info(f"💡 Suggestion: {e.suggestion}")
    rag = None
except Exception as e:
    error_msg = f"Unexpected error initializing RAG: {str(e)}"
    logger.error(error_msg)
    st.error(error_msg)
    rag = None

try:
    summarizer = Summarizer()
except ModelError as e:
    error_msg = f"Failed to initialize Summarizer: {e.message}"
    logger.error(error_msg)
    if e.suggestion:
        logger.info(f"Suggestion: {e.suggestion}")
    st.error(error_msg)
    if e.suggestion:
        st.info(f"💡 Suggestion: {e.suggestion}")
    summarizer = None
except Exception as e:
    error_msg = f"Unexpected error initializing Summarizer: {str(e)}"
    logger.error(error_msg)
    st.error(error_msg)
    summarizer = None

# Check for expired notebooks at startup
check_expired_notebooks()

# Check model availability at startup
model_available, model_error, model_suggestion = check_model_availability(MODEL_PATH)
if not model_available:
    logger.warning(f"Model not available at startup: {model_error}")
    if model_suggestion:
        logger.info(f"Suggestion: {model_suggestion}")

# Check for Obsidian sync on startup
if obsidian_sync.should_sync_on_startup():
    # TODO: Implement vault scanning functionality
    pass

# Pre-warm LLM on startup to reduce cold-start latency
if rag:
    st.info("Pre-warming LLM...")
    perf_monitor.measure_duration("LLM pre-warming", prewarm_llm, rag)
    st.success("LLM pre-warming completed!")

# Initialize data manager and clean old trash items
from src.data_manager import data_manager
data_manager.clean_trash()

# Apply dark mode styling
apply_dark_mode_css()

# Show onboarding modal with persona selection
show_onboarding_modal()

# Add keyboard shortcut JavaScript
apply_keyboard_shortcuts()

# Add global drag and drop for .nblb files
st.markdown("### 📥 Import Notebook Bundle (Drag & Drop)")

# Custom CSS for better drag and drop styling
st.markdown("""
<style>
    .drop-area {
        border: 2px dashed #4a86e8;
        border-radius: 8px;
        padding: 20px;
        text-align: center;
        background-color: #f8f9fa;
        margin: 10px 0;
        transition: background-color 0.3s;
    }
    .drop-area:hover {
        background-color: #e9f0ff;
    }
</style>
""", unsafe_allow_html=True)

uploaded_bundle = st.file_uploader(
    "Drop .nblb file here or click to browse", 
    type=["nblb"],
    key="global_bundle_uploader"
)

if uploaded_bundle is not None:
    try:
        # Save uploaded file temporarily
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".nblb", delete=False) as tmp_file:
            tmp_file.write(uploaded_bundle.getvalue())
            tmp_path = tmp_file.name
        
        # Import the notebook using data manager
        from src.data_manager import import_notebook
        new_notebook_id = import_notebook(tmp_path)
        if new_notebook_id:
            st.success("✅ Notebook imported successfully!")
            st.session_state.current_notebook = new_notebook_id
            st.session_state.notebooks = load_notebooks()
            st.rerun()
        else:
            st.error("❌ Failed to import notebook")
        
        # Clean up temp file
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
    except Exception as e:
        st.error(f"❌ Import failed: {str(e)}")

# Add instructions for drag and drop
st.info("💡 You can drag and drop .nblb files directly onto the file uploader above to import notebooks from other devices.")

# Sidebar
with st.sidebar:
    st.header("Notebooks")
    
    # Demo mode indicator
    if DEMO_MODE:
        st.info("🎯 Demo Mode")
    
    # Model Status
    model_available, model_error, model_suggestion = check_model_availability(MODEL_PATH)
    if model_available:
        st.success("✅ Model Ready", icon="🧠")
    else:
        st.error("❌ Model Missing", icon="🧠")
        with st.expander("Model Error Details"):
            st.write(model_error)
            if model_suggestion:
                st.info(f"💡 {model_suggestion}")
    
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
        
        # Add export button for each notebook
        st.markdown("**Export Notebooks:**")
        for i, (nb_name, nb_id) in enumerate(zip(notebook_names, notebook_ids)):
            col1, col2 = st.columns([3, 1])
            with col1:
                if st.button(f"{nb_name}", key=f"select_nb_{nb_id}"):
                    st.session_state.current_notebook = nb_id
                    st.rerun()
            with col2:
                if st.button("📤", key=f"export_{nb_id}", help=f"Export {nb_name}"):
                    try:
                        # Create export file name
                        import tempfile
                        safe_name = "".join(c for c in nb_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
                        notebook_name = f"{safe_name}_{nb_id[:8]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                        export_path = os.path.join(tempfile.gettempdir(), f"{notebook_name}.nblb")
                        
                        # Export the notebook
                        from src.data_manager import export_notebook
                        if export_notebook(nb_id, export_path):
                            # Store the export path in session state to trigger download
                            st.session_state[f'exported_file_{nb_id}'] = export_path
                            st.session_state[f'exported_filename_{nb_id}'] = f"{notebook_name}.nblb"
                        else:
                            st.error(f"❌ Export failed for {nb_name}")
                    except Exception as e:
                        st.error(f"❌ Export error for {nb_name}: {str(e)}")
        
        # Check if there's an exported file to download
        for nb_id in notebook_ids:
            if f'exported_file_{nb_id}' in st.session_state:
                export_path = st.session_state[f'exported_file_{nb_id}']
                filename = st.session_state[f'exported_filename_{nb_id}']
                
                if os.path.exists(export_path):
                    with open(export_path, "rb") as f:
                        st.download_button(
                            label=f"Download {filename}",
                            data=f,
                            file_name=filename,
                            mime="application/zip",
                            key=f"dl_{nb_id}"
                        )
                    
                    # Clean up temp file after download button is shown
                    del st.session_state[f'exported_file_{nb_id}']
                    del st.session_state[f'exported_filename_{nb_id}']
                    os.unlink(export_path)
                    break  # Only show one download at a time
    else:
        st.info("No notebooks yet. Create one above!")

    # Obsidian Sync Settings
    st.markdown("---")
    st.header("Obsidian Sync")
    
    # Enable sync
    obsidian_sync.settings["enabled"] = st.checkbox(
        "Enable Obsidian Sync", 
        value=obsidian_sync.settings["enabled"]
    )
    
    if obsidian_sync.settings["enabled"]:
        # Vault path
        vault_path = st.text_input(
            "Vault Path", 
            value=obsidian_sync.settings["vault_path"],
            help="Path to your Obsidian vault or markdown folder"
        )
        
        if vault_path != obsidian_sync.settings["vault_path"]:
            obsidian_sync.update_settings({"vault_path": vault_path})
        
        # Sync on startup
        sync_on_startup = st.checkbox(
            "Sync on Startup",
            value=obsidian_sync.settings["sync_on_startup"]
        )
        
        if sync_on_startup != obsidian_sync.settings["sync_on_startup"]:
            obsidian_sync.update_settings({"sync_on_startup": sync_on_startup})
        
        # Auto-save summaries
        auto_save = st.checkbox(
            "Auto-save Summaries",
            value=obsidian_sync.settings["auto_save_summaries"]
        )
        
        if auto_save != obsidian_sync.settings["auto_save_summaries"]:
            obsidian_sync.update_settings({"auto_save_summaries": auto_save})
        
        # Parse links
        parse_links = st.checkbox(
            "Parse Markdown Links",
            value=obsidian_sync.settings["parse_links"]
        )
        
        if parse_links != obsidian_sync.settings["parse_links"]:
            obsidian_sync.update_settings({"parse_links": parse_links})
        
        # Create backlinks
        create_backlinks = st.checkbox(
            "Create Backlinks",
            value=obsidian_sync.settings["create_backlinks"]
        )
        
        if create_backlinks != obsidian_sync.settings["create_backlinks"]:
            obsidian_sync.update_settings({"create_backlinks": create_backlinks})
        
        # Show vault info
        vault_path_expanded = obsidian_sync.get_vault_path()
        if os.path.exists(vault_path_expanded):
            note_count = len([f for f in os.listdir(vault_path_expanded) if f.endswith('.md')])
            st.info(f"Vault found: {note_count} notes")
        else:
            st.warning("Vault path not found")
    
    # Plugin UI Elements
    if ENABLE_PLUGINS and plugin_manager.get_loaded_plugins():
        st.markdown("---")
        st.header("Plugins")
        st.write(f"Loaded plugins: {len(plugin_manager.get_loaded_plugins())}")
        
        # Get UI elements from plugins
        ui_elements = plugin_manager.get_all_ui_elements()
        
        # Group elements by location
        sidebar_elements = [elem for elem in ui_elements if elem.get('location', 'sidebar') == 'sidebar']
        other_elements = [elem for elem in ui_elements if elem.get('location', 'sidebar') != 'sidebar']
        
        # Add sidebar elements
        for element in sidebar_elements:
            if element['type'] == 'button':
                if st.button(element['label']):
                    try:
                        result = plugin_manager.execute_plugin_action(
                            element['plugin'], 
                            element['action']
                        )
                        st.success(f"Plugin action executed: {element['label']}")
                        # Optionally handle result
                    except Exception as e:
                        st.error(f"Plugin action failed: {e}")
    
    # UI Enhancements
    st.markdown("---")
    st.header("UI Settings")
    
    # Dark mode toggle
    dark_mode_changed = st.checkbox("🌙 Dark Mode", value=st.session_state.dark_mode)
    if dark_mode_changed != st.session_state.dark_mode:
        st.session_state.dark_mode = dark_mode_changed
        st.rerun()
    
    # High-contrast mode toggle
    if 'high_contrast_mode' not in st.session_state:
        st.session_state.high_contrast_mode = False
    
    high_contrast_changed = st.checkbox("🎨 High Contrast Mode", value=st.session_state.high_contrast_mode)
    if high_contrast_changed != st.session_state.high_contrast_mode:
        st.session_state.high_contrast_mode = high_contrast_changed
        st.rerun()
    
    # Text size adjustment
    if 'text_size' not in st.session_state:
        st.session_state.text_size = "medium"  # Default size
    
    text_size = st.selectbox(
        "📝 Text Size", 
        options=["small", "medium", "large"],
        index=["small", "medium", "large"].index(st.session_state.text_size)
    )
    if text_size != st.session_state.text_size:
        st.session_state.text_size = text_size
        st.rerun()
    
    # Check current memory usage
    import psutil
    memory_percent = psutil.virtual_memory().percent
    memory_used_gb = psutil.virtual_memory().used / (1024 ** 3)
    memory_total_gb = psutil.virtual_memory().total / (1024 ** 3)
    
    # Display current RAM usage
    st.metric(
        label="RAM Usage", 
        value=f"{memory_percent:.1f}%", 
        delta=f"{memory_used_gb:.1f}GB / {memory_total_gb:.1f}GB"
    )
    
    # Performance optimization option
    if 'prioritize_speed' not in st.session_state:
        st.session_state.prioritize_speed = False
    
    prioritize_speed = st.checkbox(
        "⚡ Prioritize Speed Over Depth",
        value=st.session_state.prioritize_speed,
        help="Reduce context size for faster response times"
    )
    
    if prioritize_speed != st.session_state.prioritize_speed:
        st.session_state.prioritize_speed = prioritize_speed
        if prioritize_speed:
            # If prioritizing speed, reduce max context size to 3
            if getattr(st.session_state, 'max_context_size', 5) > 3:
                st.session_state.max_context_size = 3
        st.rerun()
    
    # RAG Settings
    st.markdown("---")
    st.header("RAG Settings")
    
    # Multi-hop reasoning toggle
    st.session_state.enable_multi_hop = st.checkbox(
        "Enable Multi-hop Reasoning", 
        value=getattr(st.session_state, 'enable_multi_hop', True),
        help="Enable complex query decomposition for better answers"
    )
    
    # Max context size slider
    st.session_state.max_context_size = st.slider(
        "Max Context Size", 
        min_value=1, 
        max_value=10, 
        value=getattr(st.session_state, 'max_context_size', 5),
        help="Maximum number of document chunks to use for context"
    )
    
    # Dynamic context sizing toggle
    st.session_state.enable_dynamic_context = st.checkbox(
        "Enable Dynamic Context Sizing", 
        value=getattr(st.session_state, 'enable_dynamic_context', True),
        help="Automatically adjust context size based on query complexity"
    )
    
    # Demo mode option
    if not DEMO_MODE:
        if st.button("Run in Demo Mode"):
            # This is just for UI - the actual demo mode needs to be set via command line
            st.markdown("<span style='color: blue;'>Restart the app with `python -m streamlit run main.py demo=true` to enable demo mode.</span>", unsafe_allow_html=True)
    
    # Import Notebook Section
    st.markdown("---")
    st.header("📥 Import Notebook")
    
    # File uploader for .nblb files
    uploaded_bundle = st.file_uploader(
        "Upload .nblb file",
        type=["nblb"],
        key="sidebar_bundle_uploader"
    )
    
    if uploaded_bundle and st.button("Import Notebook Bundle"):
        try:
            # Save uploaded file temporarily
            import tempfile
            with tempfile.NamedTemporaryFile(suffix=".nblb", delete=False) as tmp_file:
                tmp_file.write(uploaded_bundle.getvalue())
                tmp_path = tmp_file.name
            
            # Import the notebook using data manager
            from src.data_manager import import_notebook
            new_notebook_id = import_notebook(tmp_path)
            if new_notebook_id:
                st.success("✅ Notebook imported successfully!")
                st.session_state.current_notebook = new_notebook_id
                st.rerun()
            else:
                st.error("❌ Failed to import notebook")
            
            # Clean up temp file
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
        except Exception as e:
            st.error(f"❌ Import failed: {str(e)}")
    
    # Update check
    new_version = check_for_updates()
    
    # Feedback button
    send_feedback()
    
    # Keyboard shortcuts info
    with st.expander("⌨️ Keyboard Shortcuts"):
        st.markdown("""
        - **Ctrl+Enter**: Submit chat message
        - **Escape**: Clear current input
        - **Tab**: Navigate between UI elements
        """)
    
    # Display changelog modal if needed
    display_changelog_modal(new_version)

# Main content
st.title(APP_TITLE)

if st.session_state.current_notebook:
    # Create tabs
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["Documents", "Chat", "Privacy", "You Model", "Graph View", "Templates"])
    
    with tab1:
        render_documents_tab(embedder, summarizer, ENABLE_PLUGINS, MODEL_PATH, plugin_manager, voice_processor)
    
    with tab2:
        render_chat_tab(rag, embedder, ENABLE_PLUGINS, plugin_manager)
    
    with tab3:
        render_privacy_tab()
    
    with tab4:
        render_you_model_tab()
    
    with tab5:
        render_graph_view_tab()
    
    with tab6:
        render_templates_tab()

else:
    st.info("Please create or select a notebook to get started.")

# Check for updates and display changelog if needed
new_version = check_for_updates() 
display_changelog_modal(new_version)

# Footer
st.markdown("---")
st.caption("NotebookLM Local - Your private AI research assistant")