import streamlit as st
import os
from src.ingest import ingest_document
from src.privacy import check_notebook_integrity
from src.obsidian_sync import obsidian_sync
from src.voice_utils import voice_processor
from src.error_handler import logger, safe_json_write, safe_json_read, AudioError, check_audio_tools
from datetime import datetime
from config import NOTEBOOKS_DIR
from src.background_processor import background_processor
from src.data_manager import export_notebook, import_notebook
import tempfile
import zipfile
from pathlib import Path
from datetime import datetime


def save_file_to_notebook(notebook_id, file_path):
    """Save file to notebook"""
    try:
        notebook_path = os.path.join(NOTEBOOKS_DIR, notebook_id)
        metadata_path = os.path.join(notebook_path, "metadata.json")
        
        # Check notebook integrity
        is_valid, error_msg, suggestion = check_notebook_integrity(notebook_path)
        if not is_valid:
            logger.error(f"Notebook integrity check failed: {error_msg}")
            raise Exception(f"Notebook corrupted: {error_msg}")
        
        # Load metadata with backup
        metadata = safe_json_read(metadata_path, {})
        if not metadata:
            logger.warning(f"Notebook metadata missing or corrupted, creating new metadata for {notebook_id}")
            metadata = {
                "id": notebook_id,
                "name": f"Notebook {notebook_id[:8]}",
                "created_at": datetime.now().isoformat(),
                "files": []
            }
        
        # Add file to metadata
        filename = os.path.basename(file_path)
        if filename not in metadata["files"]:
            metadata["files"].append(filename)
        
        # Save updated metadata with backup
        if not safe_json_write(metadata_path, metadata):
            error_msg = f"Failed to update metadata for notebook {notebook_id}"
            logger.error(error_msg)
            raise Exception(error_msg)
        
        # Copy file to notebook directory
        import shutil
        destination = os.path.join(notebook_path, filename)
        shutil.copy(file_path, destination)
        
        return True
    except PermissionError as e:
        error_msg = f"Permission denied when saving file to notebook {notebook_id}: {str(e)}"
        logger.error(error_msg)
        raise Exception(error_msg)
    except FileNotFoundError as e:
        error_msg = f"File not found when saving to notebook {notebook_id}: {str(e)}"
        logger.error(error_msg)
        raise Exception(error_msg)
    except Exception as e:
        error_msg = f"Failed to save file to notebook {notebook_id}: {str(e)}"
        logger.error(error_msg)
        raise Exception(error_msg)


def get_confidence_badge(confidence_level: str) -> str:
    """Get the appropriate emoji badge for confidence level"""
    if confidence_level == "High":
        return "🟢 High"
    elif confidence_level == "Medium":
        return "🟡 Medium"
    elif confidence_level == "Low":
        return "🔴 Low"
    else:
        return "⚪ Unknown"


def get_confidence_tooltip(confidence_level: str) -> str:
    """Get tooltip text for confidence level"""
    return "Confidence based on source support"


def render_context_panel(chunks, expanded=False):
    """Render an expandable context panel showing the chunks used"""
    if not chunks:
        return
    
    with st.expander("📄 Source Context", expanded=expanded):
        for i, chunk in enumerate(chunks[:5]):  # Show up to 5 chunks
            st.markdown(f"**Chunk {i+1}:**")
            st.markdown(chunk.get("text", "")[:200] + "..." if len(chunk.get("text", "")) > 200 else chunk.get("text", ""))
            st.markdown("---")


def simulate_typing_effect(text, container, delay=0.02):
    """Simulate typing effect for streaming text output"""
    displayed_text = ""
    placeholder = container.empty()
    
    # Split text into words for smoother display
    words = text.split()
    for i, word in enumerate(words):
        displayed_text += word + " "
        placeholder.markdown(displayed_text)
        # Small delay for typing effect
        import time
        time.sleep(delay)
    
    return displayed_text


def render_documents_tab(embedder, summarizer, ENABLE_PLUGINS, MODEL_PATH, plugin_manager, voice_processor):
    """Render the documents tab"""
    # File uploader with ARIA labels
    uploaded_files = st.file_uploader(
        "Upload PDF, TXT, or DOCX files",
        type=["pdf", "txt", "docx"],
        accept_multiple_files=True,
        help="Select one or more PDF, TXT, or DOCX files to process"
    )
    
    # Progress placeholder for background processing
    progress_placeholder = st.empty()
    
    # Check if we're currently processing
    is_processing = st.session_state.get("processing_documents", False)
    
    # Process button (disabled during processing)
    if is_processing:
        # Show progress if processing is ongoing
        progress_info = background_processor.get_progress(st.session_state.current_notebook)
        progress_text = f"🔄 Processing: {progress_info['current']}/{progress_info['total']} files - {progress_info['message']}"
        progress_placeholder.info(progress_text)
        
        # Disable button while processing
        st.button("📥 Process Documents", disabled=True, type="primary", help="Processing in progress, please wait")
    else:
        # Enable button when not processing
        if uploaded_files and st.button("📥 Process Documents", disabled=False, type="primary", help="Process the uploaded documents"):
            st.session_state.processing_documents = True
            # Start background processing
            future = background_processor.process_documents_async(
                uploaded_files,
                st.session_state.current_notebook,
                embedder,
                summarizer,
                progress_callback=None  # We'll handle UI updates via session state
            )
            
            # Store future in session state to check completion
            st.session_state.processing_future = future
            st.rerun()
    
    # Check if background processing is complete
    if st.session_state.get("processing_documents", False):
        if hasattr(st, 'session_state') and 'processing_future' in st.session_state:
            future = st.session_state.processing_future
            if future.done():
                # Processing completed
                try:
                    result = future.result()
                    if result['success']:
                        # Store results in session state
                        st.session_state.chunks = result['chunks']
                        st.session_state.summary = result['summary']
                        st.toast("🎉 All documents processed successfully!", icon="🎉")
                    else:
                        st.toast(f"❌ Document processing failed: {result['error']}", icon="❌")
                except Exception as e:
                    st.toast(f"❌ Document processing failed: {str(e)}", icon="❌")
                
                # Reset processing state
                st.session_state.processing_documents = False
                if 'processing_future' in st.session_state:
                    del st.session_state.processing_future
                background_processor.clear_progress(st.session_state.current_notebook)
                st.rerun()
    
    # Display summary if available
    if st.session_state.summary:
        st.subheader("Document Summary")
        st.info(st.session_state.summary)
        
        # Save as Note button
        if obsidian_sync.is_enabled():
            if st.button("Save as Note"):
                # Get the source file name if available
                source_file = None
                if st.session_state.get("chunks") and len(st.session_state.chunks) > 0:
                    source_file = st.session_state.chunks[0].get("source_file", "unknown")
                
                # Save the summary as an Obsidian note
                note_path = obsidian_sync.save_summary_as_note(
                    summary=st.session_state.summary,
                    title=f"Summary-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
                    source_file=source_file,
                    tags=["ai", "summary", "notebooklm"]
                )
                
                if note_path:
                    st.success(f"Note saved to Obsidian vault: {os.path.basename(note_path)}")
                else:
                    st.error("Failed to save note to Obsidian vault")
    
    # Export/Import Section
    st.markdown("---")
    st.subheader("📦 Notebook Transfer")
    
    # Export section
    if st.session_state.current_notebook:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 📤 Export Notebook")
            if st.button("Export Notebook as .nblb", help="Export the current notebook as a .nblb bundle file"):
                try:
                    # Create export file name
                    notebook_name = f"notebook_{st.session_state.current_notebook[:8]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                    export_path = os.path.join(tempfile.gettempdir(), f"{notebook_name}.nblb")
                    
                    # Export the notebook
                    if export_notebook(st.session_state.current_notebook, export_path):
                        with open(export_path, "rb") as f:
                            st.download_button(
                                label="Download .nblb File",
                                data=f,
                                file_name=f"{notebook_name}.nblb",
                                mime="application/zip"
                            )
                        st.success("✅ Notebook exported successfully!")
                        # Clean up temp file
                        if os.path.exists(export_path):
                            os.unlink(export_path)
                    else:
                        st.error("❌ Failed to export notebook")
                except Exception as e:
                    st.error(f"❌ Export failed: {str(e)}")
        
        with col2:
            st.markdown("#### 📥 Import Notebook")
            uploaded_bundle = st.file_uploader(
                "Upload .nblb file",
                type=["nblb"],
                key="bundle_uploader",
                help="Select a .nblb bundle file to import"
            )
            
            if uploaded_bundle and st.button("Import Notebook", help="Import the selected notebook bundle"):
                try:
                    # Save uploaded file temporarily
                    with tempfile.NamedTemporaryFile(suffix=".nblb", delete=False) as tmp_file:
                        tmp_file.write(uploaded_bundle.getvalue())
                        tmp_path = tmp_file.name
                    
                    # Import the notebook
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
    
    # Voice input/output buttons
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🎤 Speak Question"):
            st.info("Recording for 10 seconds...")
            # Record audio
            audio_file = st.session_state.voice_processor.record_audio(duration=10)
            if audio_file:
                # Transcribe audio
                transcribed_text = st.session_state.voice_processor.transcribe_audio(audio_file)
                if transcribed_text:
                    st.success(f"Transcribed: {transcribed_text}")
                    # Add to chat input
                    st.session_state.voice_input = transcribed_text
                    st.rerun()
                else:
                    st.error("Failed to transcribe audio")
                # Clean up audio file
                if os.path.exists(audio_file):
                    os.unlink(audio_file)
            else:
                st.error("Failed to record audio")
    
    with col2:
        if st.button("🔊 Listen to Answer"):
            if st.session_state.summary:
                st.info("Generating audio...")
                try:
                    # Check if audio tools are available
                    audio_available, audio_error, audio_suggestion = check_audio_tools()
                    if not audio_available:
                        error_msg = f"Audio tools not available: {audio_error}"
                        st.error(error_msg)
                        if audio_suggestion:
                            st.info(f"💡 Suggestion: {audio_suggestion}")
                        logger.error(error_msg)
                        return
                
                    # Synthesize speech
                    audio_file = voice_processor.synthesize_speech(st.session_state.summary)
                    if audio_file and audio_file != "played":
                        try:
                            # Play audio
                            if voice_processor.play_audio(audio_file):
                                st.success("Audio played successfully")
                            else:
                                st.warning("Audio generated but playback failed")
                        except AudioError as e:
                            error_msg = f"Audio playback error: {e.message}"
                            st.error(error_msg)
                            if e.suggestion:
                                st.info(f"💡 Suggestion: {e.suggestion}")
                            logger.error(error_msg)
                        except Exception as e:
                            error_msg = f"Unexpected error during playback: {str(e)}"
                            st.error(error_msg)
                            logger.error(error_msg)
                        finally:
                            # Clean up audio file
                            if os.path.exists(audio_file):
                                try:
                                    os.unlink(audio_file)
                                except Exception as e:
                                    logger.warning(f"Failed to clean up audio file {audio_file}: {str(e)}")
                    elif audio_file == "played":
                        st.success("Audio played successfully")
                    else:
                        st.error("Failed to generate audio")
                        logger.error("Failed to generate audio")
                except AudioError as e:
                    error_msg = f"Audio synthesis error: {e.message}"
                    st.error(error_msg)
                    if e.suggestion:
                        st.info(f"💡 Suggestion: {e.suggestion}")
                    logger.error(error_msg)
                except Exception as e:
                    error_msg = f"Unexpected error during audio synthesis: {str(e)}"
                    st.error(error_msg)
                    logger.error(error_msg)
            else:
                st.warning("No summary available to listen to")
    
    # Listen button (stub)
    if st.button("Listen 🎧"):
        st.info("Audio generation is not implemented yet.")