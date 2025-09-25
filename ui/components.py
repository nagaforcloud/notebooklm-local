import streamlit as st
from datetime import datetime
from src.error_handler import logger, ModelError
from src.you_model import you_model
from src.template_manager import template_manager
from src.background_processor import cached_rag_ask, cached_rag_ask_with_confidence
from src.ux_utils import render_markdown_with_copy
import asyncio
import time
import os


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
    """Simulate typing effect for streaming text output with reduced motion support"""
    # Check if reduced motion is enabled
    reduced_motion = getattr(st.session_state, 'reduced_motion', False)
    
    displayed_text = ""
    placeholder = container.empty()
    
    if reduced_motion:
        # If reduced motion is enabled, show text instantly
        placeholder.markdown(text)
        return text
    else:
        # Split text into words for smoother display
        words = text.split()
        for i, word in enumerate(words):
            displayed_text += word + " "
            placeholder.markdown(displayed_text)
            time.sleep(delay)
        
        return displayed_text


def save_onboarding_complete():
    """Save onboarding completion status to config"""
    from config import NOTEBOOKS_DIR
    config_path = os.path.join(NOTEBOOKS_DIR, "..", "config.json")
    
    # Load existing config or create new one
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
        except:
            config = {}
    else:
        config = {}
    
    # Update onboarding status
    config["first_run_complete"] = True
    
    # Save config
    try:
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
    except Exception as e:
        print(f"Error saving onboarding status to config: {e}")


def load_onboarding_status():
    """Load onboarding completion status from config"""
    from config import NOTEBOOKS_DIR
    config_path = os.path.join(NOTEBOOKS_DIR, "..", "config.json")
    
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            return config.get("first_run_complete", False)
        except Exception as e:
            print(f"Error loading onboarding status from config: {e}")
            return False
    return False


def save_persona_to_config(persona_id):
    """Save selected persona to config file"""
    from config import NOTEBOOKS_DIR
    config_path = os.path.join(NOTEBOOKS_DIR, "..", "config.json")
    
    # Load existing config or create new one
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
        except:
            config = {}
    else:
        config = {}
    
    # Update persona setting
    config["active_persona"] = persona_id
    
    # Save config
    try:
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
    except Exception as e:
        print(f"Error saving persona to config: {e}")


def load_persona_from_config():
    """Load active persona from config file"""
    from config import NOTEBOOKS_DIR
    config_path = os.path.join(NOTEBOOKS_DIR, "..", "config.json")
    
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            return config.get("active_persona")
        except Exception as e:
            print(f"Error loading persona from config: {e}")
            return None
    return None


def show_onboarding_modal():
    \"\"\"Show first-run onboarding modal with persona selection\"\"\"
    if st.session_state.show_onboarding and st.session_state.first_run:
        # Check if we're in the middle of the guided tour
        if hasattr(st.session_state, 'onboarding_step'):
            # Show the appropriate step of the guided tour
            from ui.onboarding_flow import show_guided_onboarding
            show_guided_onboarding()
            return
        
        # Otherwise show the initial welcome screen
        with st.expander(\"📘 Welcome to NotebookLM-Local!\", expanded=True):
            st.markdown(\"\"\"
            ### 🎯 Core Features
            
            **📚 Document Processing**
            - Upload PDF, TXT, DOCX files
            - Automatic text chunking and embedding
            - AI-powered document summarization
            
            **💬 Smart Chat**
            - Ask questions about your documents
            - Answers grounded in your uploaded sources (RAG)
            - Personalized responses that adapt to your style
            
            **🧠 Knowledge Management**
            - Organize content into notebooks
            - Extract entities and relationships
            - Visualize knowledge graphs
            
            **🎧 Voice Interface** *(Offline)*
            - Speak questions with voice-to-text
            - Listen to answers with text-to-speech
            - Fully offline processing
            
            **🔌 Extensible**
            - Custom prompt templates
            - Plugin system for extended functionality
            - Workflow chaining for complex tasks
            
            **🔒 Privacy First**
            - All processing happens locally
            - No data leaves your device
            - Secure document deletion
            
            ---
            \"\"\")
            
            # Persona selection
            st.subheader(\"👤 What kind of work do you do?\")
            
            # Import personas
            from src.user_personas import PERSONAS
            
            # Create columns for persona cards
            cols = st.columns(len(PERSONAS))
            selected_persona = None
            
            for i, persona in enumerate(PERSONAS):
                with cols[i]:
                    # Format the button label with proper escaping
                    name_part = persona[\"name\"]
                    desc_part = persona[\"description\"]
                    button_label = f\"**{name_part}**\n\n_{desc_part}_\"
                    if st.button(button_label, key=f\"persona_{persona['id']}\"):
                        selected_persona = persona['id']
                        st.session_state.active_persona = persona['id']
                        # Save to config
                        save_persona_to_config(persona['id'])
            
            # Show suggestions for selected persona
            if 'active_persona' in st.session_state:
                from src.user_personas import get_persona_by_id
                persona = get_persona_by_id(st.session_state.active_persona)
                if persona:
                    suggestions = ', '.join(persona.get('suggested_features', []))
                    st.info(f\"Selected: **{persona['name']}** - Recommended features: {suggestions}\")
            
            st.markdown(\"\"\"
            ### 🚀 Getting Started
            
            1. **Create a Notebook** - Use the sidebar to create your first notebook
            2. **Upload Documents** - Add PDF/TXT/DOCX files to process
            3. **Ask Questions** - Use the Chat tab to query your content
            4. **Explore Features** - Try different tabs for advanced functionality
            \"\"\")
            
            # Start guided tour button
            if st.button(\"🎯 Start Guided Tour\"):
                # Initialize the guided tour
                st.session_state.onboarding_step = \"welcome\"
                st.rerun()
            
            # Skip onboarding button
            if st.button(\"Skip Onboarding\"):
                # Mark onboarding as complete
                save_onboarding_complete()
                st.session_state.show_onboarding = False
                st.session_state.first_run = False
                st.rerun()


def apply_dark_mode_css():
    """Apply dark mode CSS styling with high contrast and text size options"""
    # Get current text size from session state
    text_size = getattr(st.session_state, 'text_size', 'medium')
    high_contrast = getattr(st.session_state, 'high_contrast_mode', False)
    reduced_motion = getattr(st.session_state, 'reduced_motion', False)
    
    # Define font sizes
    font_sizes = {
        'small': '14px',
        'medium': '16px', 
        'large': '18px'
    }
    
    # Base CSS
    css = f"""
    <style>
    /* Base styles */
    body {{
        font-size: {font_sizes[text_size]};
        {"" if not reduced_motion else "animation-duration: 0.01ms !important; animation-iteration-count: 1 !important; transition-duration: 0.01ms !important;"} 
    }}
    
    /* Dark mode styles */
    .stApp {{
        background-color: {"#000000" if high_contrast else "#0e1117"};
    }}
    
    body {{
        background-color: {"#000000" if high_contrast else "#0e1117"};
        color: {"#ffffff" if high_contrast else "#fafafa"};
    }}
    
    .stMarkdown {{
        color: {"#ffffff" if high_contrast else "#fafafa"};
    }}
    
    .stExpander {{
        background-color: {"#333333" if high_contrast else "#1e1e1e"};
        border: 2px solid {"#ffffff" if high_contrast else "#333"};
    }}
    
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div,
    .stMultiSelect > div > div {{
        background-color: {"#444444" if high_contrast else "#262730"};
        color: {"#ffffff" if high_contrast else "#fafafa"};
        border: 2px solid {"#ffffff" if high_contrast else "#444"};
    }}
    
    /* High contrast styles */
    {""
    """button, .stButton > button, .stDownloadButton > button {
        background-color: #ffffff !important;
        color: #000000 !important;
        border: 2px solid #000000 !important;
    }
    
    .stSelectbox > div > div, .stMultiSelect > div > div {
        background-color: #ffffff !important;
        color: #000000 !important;
    }
    
    input, textarea {
        background-color: #ffffff !important;
        color: #000000 !important;
    }
    
    .stChatMessage {
        border: 2px solid #ffffff !important;
    }""" if high_contrast else ""}
    
    /* Reduced motion styles */
    {"" if not reduced_motion else 
    """* {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
    }
    
    .st-emotion-cache-1v0mbdj {
        animation: none !important;
    }"""}
    
    /* Focus indicators for accessibility */
    button:focus, input:focus, select:focus, textarea:focus, [tabindex]:focus {{
        outline: 3px solid {"#ffff00" if high_contrast else "#4a86e8"} !important;
        outline-offset: 2px;
    }}
    
    /* Better contrast for interactive elements */
    .stButton > button {{
        border: 1px solid {"#ffffff" if high_contrast else "#87CEEB"};
        {"" if not high_contrast else "background-color: #ffffff !important; color: #000000 !important;"}
    }}
    
    /* Chat message accessibility */
    .stChatMessage {{
        border-radius: 8px;
        padding: 1rem;
        margin-bottom: 1rem;
        border: 1px solid {"#ffffff" if high_contrast else "#3c4f65"};
    }}
    
    /* Improved contrast for various elements */
    .stMetric, .stAlert, .stInfo, .stSuccess, .stWarning, .stError {{
        border: 2px solid {"#ffffff" if high_contrast else "#555"};
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def apply_keyboard_shortcuts():
    """Add keyboard shortcut JavaScript"""
    keyboard_shortcuts_js = """
    <script>
    document.addEventListener('keydown', function(e) {
        // Ctrl+Enter to submit chat
        if (e.ctrlKey && e.key === 'Enter') {
            const chatInput = document.querySelector('textarea[data-testid="stTextInput"]') || 
                             document.querySelector('input[aria-label*="question" i]');
            if (chatInput) {
                // Find the submit button associated with the chat input
                const form = chatInput.closest('form');
                if (form) {
                    const submitButton = form.querySelector('button[data-testid="baseButton-secondaryFormSubmit"]');
                    if (submitButton) {
                        submitButton.click();
                        e.preventDefault();
                        return;
                    }
                }
                // Alternative: look for buttons near the input
                const nextButton = chatInput.nextElementSibling;
                if (nextButton && nextButton.tagName === 'BUTTON') {
                    nextButton.click();
                    e.preventDefault();
                }
            }
        }
        // Escape to clear focused input
        else if (e.key === 'Escape') {
            const activeElement = document.activeElement;
            if ((activeElement.tagName === 'INPUT' || activeElement.tagName === 'TEXTAREA') && 
                activeElement.type !== 'checkbox' && activeElement.type !== 'radio') {
                activeElement.value = '';
                e.preventDefault();
            }
        }
        // Tab navigation enhancement (in case of issues with default tab behavior)
        else if (e.key === 'Tab') {
            // Allow default tab behavior but potentially enhance it
        }
    });
    
    // Add focus indicators for better keyboard navigation visibility
    document.addEventListener('DOMContentLoaded', function() {
        const style = document.createElement('style');
        style.textContent = `
            button:focus, input:focus, select:focus, textarea:focus, [tabindex]:focus {
                outline: 2px solid #4a90e2;
                outline-offset: 2px;
            }
            div:focus {
                outline: 2px solid #4a90e2;
                outline-offset: 2px;
            }
        `;
        document.head.appendChild(style);
    });
    </script>
    """
    st.components.v1.html(keyboard_shortcuts_js, height=0)


def render_chat_tab(rag, embedder, ENABLE_PLUGINS, plugin_manager):
    """Render the chat tab with enhanced streaming and context features"""
    # Chat interface
    st.subheader("Ask Questions About Your Documents")
    
    # Plugin toolbar buttons
    if ENABLE_PLUGINS and plugin_manager.get_loaded_plugins():
        ui_elements = plugin_manager.get_all_ui_elements()
        chat_toolbar_elements = [elem for elem in ui_elements if elem.get('location', 'sidebar') == 'chat_toolbar']
        
        if chat_toolbar_elements:
            cols = st.columns(len(chat_toolbar_elements))
            for i, element in enumerate(chat_toolbar_elements):
                with cols[i]:
                    if element['type'] == 'button':
                        if st.button(element['label'], key=f"plugin_btn_{i}"):
                            try:
                                result = plugin_manager.execute_plugin_action(
                                    element['plugin'], 
                                    element['action']
                                )
                                st.success(f"Plugin action executed: {element['label']}")
                                # Optionally handle result
                            except Exception as e:
                                st.error(f"Plugin action failed: {e}")
    
    # Template selection
    all_templates = template_manager.get_all_templates()
    if all_templates:
        template_names = ["None"] + [f"{template['name']} ({tid})" for tid, template in all_templates.items()]
        template_ids = [""] + list(all_templates.keys())
        
        selected_template_name = st.selectbox(
            "Use Template...",
            template_names,
            key="template_selector"
        )
        
        # Get selected template ID
        selected_template_id = ""
        if selected_template_name != "None":
            # Extract template ID from name (format: "Name (id)")
            for i, name in enumerate(template_names):
                if name == selected_template_name:
                    selected_template_id = template_ids[i]
                    break
    else:
        selected_template_id = ""
    
    # Voice input button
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
    
    # Adapt to my style toggle
    st.session_state.adapt_to_style = st.checkbox(
        "Adapt to my style", 
        value=st.session_state.adapt_to_style,
        help="Personalize responses based on your preferences and question patterns"
    )
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            # Show feedback options for assistant messages
            if message["role"] == "assistant" and "question" in message:
                col1, col2, col3 = st.columns([1, 1, 4])
                with col1:
                    if st.button("👍", key=f"up_{message['timestamp']}"):
                        you_model.log_feedback(message["question"], "Positive feedback - answer was helpful")
                        st.success("Thanks for your feedback!")
                with col2:
                    if st.button("👎", key=f"down_{message['timestamp']}"):
                        feedback = st.text_input("What would you improve about this answer?", key=f"feedback_{message['timestamp']}")
                        if feedback:
                            you_model.log_feedback(message["question"], feedback)
                            st.success("Thanks for your feedback!")
    
    # Chat input
    if prompt := st.chat_input("Ask a question about your documents..."):
        # Apply template if selected
        if selected_template_id:
            # Prepare variables for template
            variables = {
                "query": prompt,
                "context": "\n\n".join([chunk.get("text", "") for chunk in st.session_state.chunks[:3]]) if st.session_state.chunks else "",
                "summary": st.session_state.summary if st.session_state.summary else ""
            }
            
            # Render template
            rendered_prompt = template_manager.render_template(selected_template_id, variables)
            if rendered_prompt:
                prompt = rendered_prompt
                st.info(f"Using template: {all_templates[selected_template_id]['name']}")
        
        # Add user message to chat
        st.session_state.messages.append({
            "role": "user", 
            "content": prompt,
            "timestamp": datetime.now().isoformat()
        })
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate response
        if st.session_state.chunks:
            with st.chat_message("assistant"):
                # Call plugin hook for question processing
                if ENABLE_PLUGINS:
                    plugin_manager.call_hook("on_question", prompt)
                
                # Use the enhanced streaming RAG response
                try:
                    # Create containers for different UI elements
                    status_placeholder = st.empty()
                    progress_bar = st.progress(0)
                    response_container = st.container()
                    confidence_container = st.empty()
                    context_container = st.container()
                    
                    # Disable chat input during response
                    st.session_state.chat_input_disabled = True
                    
                    # Initialize response tracking
                    response_text = ""
                    confidence_level = "Low"
                    used_chunks = []
                    
                    # Show initial status
                    status_placeholder.info("🔄 Initializing...")
                    progress_bar.progress(10)
                    
                    # Get relevant chunks based on max context size setting
                    max_chunks = getattr(st.session_state, 'max_context_size', 5)
                    relevant_chunks = st.session_state.chunks[:max_chunks] if st.session_state.chunks else []
                    
                    # Show retrieval status
                    time.sleep(0.5)  # Simulate processing time
                    status_placeholder.info("🔍 Retrieving relevant documents...")
                    progress_bar.progress(30)
                    
                    # Check if multi-hop reasoning is enabled
                    if getattr(st.session_state, 'enable_multi_hop', True) and len(prompt.split()) > 10:
                        status_placeholder.info("🧠 Planning complex query...")
                        progress_bar.progress(50)
                        time.sleep(0.3)  # Simulate planning time
                        
                        # Use planning if enabled for complex queries
                        if hasattr(rag, 'retrieve_with_planning'):
                            planned_chunks = rag.retrieve_with_planning(prompt, max_hops=2)
                            if planned_chunks:
                                relevant_chunks = planned_chunks[:max_chunks]
                    
                    # Show thinking status
                    status_placeholder.info("🤔 Generating response...")
                    progress_bar.progress(70)
                    
                    # Get response with confidence using cached function
                    rag_response = cached_rag_ask_with_confidence(
                        rag, 
                        prompt, 
                        relevant_chunks, 
                        st.session_state.adapt_to_style
                    )
                    
                    # Extract response components
                    response_text = rag_response.get("answer", "No answer generated")
                    confidence_level = rag_response.get("confidence", "Low")
                    used_chunks = rag_response.get("sources", [])
                    
                    # Update progress
                    progress_bar.progress(90)
                    
                    # Display confidence indicator
                    confidence_badge = get_confidence_badge(confidence_level)
                    confidence_tooltip = get_confidence_tooltip(confidence_level)
                    confidence_container.caption(f"{confidence_badge}", help=confidence_tooltip)
                    
                    # Show typing effect for streaming output
                    status_placeholder.info("💨 Streaming response...")
                    final_text = simulate_typing_effect(response_text, response_container)
                    
                    # Complete progress
                    progress_bar.progress(100)
                    status_placeholder.empty()
                    progress_bar.empty()
                    
                    # Show context panel
                    render_context_panel(relevant_chunks, expanded=False)
                    
                    # Re-enable chat input
                    st.session_state.chat_input_disabled = False
                    
                    st.toast("✅ Response generated!", icon="🤖")
                    
                    # Display final response with copy functionality
                    render_markdown_with_copy(final_text, show_copy=True)
                    
                    # Add to chat history
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": final_text,
                        "question": prompt,
                        "confidence": confidence_level,
                        "chunks": used_chunks,
                        "timestamp": datetime.now().isoformat()
                    })
                    
                except ModelError as e:
                    st.session_state.chat_input_disabled = False
                    status_placeholder.empty()
                    progress_bar.empty()
                    error_msg = f"Model error: {e.message}"
                    st.error(error_msg)
                    if e.suggestion:
                        st.info(f"💡 Suggestion: {e.suggestion}")
                    logger.error(error_msg)
                    response_text = "Sorry, I encountered a model error. Please check the logs for details."
                    
                    # Add error message to chat history
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": response_text,
                        "question": prompt,
                        "timestamp": datetime.now().isoformat()
                    })
                except Exception as e:
                    st.session_state.chat_input_disabled = False
                    status_placeholder.empty()
                    progress_bar.empty()
                    error_msg = f"Error generating response: {str(e)}"
                    st.error(error_msg)
                    logger.error(error_msg)
                    response_text = "Sorry, I encountered an unexpected error. Please try again."
                    
                    # Add error message to chat history
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": response_text,
                        "question": prompt,
                        "timestamp": datetime.now().isoformat()
                    })
        else:
            with st.chat_message("assistant"):
                st.warning("Please upload documents first to ask questions.")
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": "Please upload documents first to ask questions.",
                    "timestamp": datetime.now().isoformat()
                })