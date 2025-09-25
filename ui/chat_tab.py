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
    \"\"\"Get the appropriate emoji badge for confidence level\"\"\"
    if confidence_level == \"High\":
        return \"🟢 High\"
    elif confidence_level == \"Medium\":
        return \"🟡 Medium\"
    elif confidence_level == \"Low\":
        return \"🔴 Low\"
    else:
        return \"⚪ Unknown\"


def get_confidence_tooltip(confidence_level: str) -> str:
    \"\"\"Get tooltip text for confidence level\"\"\"
    return \"Confidence based on source support\"


def render_context_panel(chunks, expanded=False):
    \"\"\"Render an expandable context panel showing the chunks used\"\"\"
    if not chunks:
        return
    
    with st.expander(\"📄 Source Context\", expanded=expanded):
        for i, chunk in enumerate(chunks[:5]):  # Show up to 5 chunks
            st.markdown(f\"**Chunk {i+1}:**\")
            st.markdown(chunk.get(\"text\", \"\")[:200] + \"...\" if len(chunk.get(\"text\", \"\")) > 200 else chunk.get(\"text\", \"\"))
            st.markdown(\"---\")


def simulate_typing_effect(text, container, delay=0.02):
    \"\"\"Simulate typing effect for streaming text output\"\"\"
    displayed_text = \"\"
    placeholder = container.empty()
    
    # Split text into words for smoother display
    words = text.split()
    for i, word in enumerate(words):
        displayed_text += word + \" \"
        placeholder.markdown(displayed_text)
        time.sleep(delay)
    
    return displayed_text


def render_chat_tab(rag, embedder, ENABLE_PLUGINS, plugin_manager):
    \"\"\"Render the chat tab\"\"\"
    # Chat interface
    st.subheader(\"Ask Questions About Your Documents\")
    
    # Plugin toolbar buttons
    if ENABLE_PLUGINS and plugin_manager.get_loaded_plugins():
        ui_elements = plugin_manager.get_all_ui_elements()
        chat_toolbar_elements = [elem for elem in ui_elements if elem.get('location', 'sidebar') == 'chat_toolbar']
        
        if chat_toolbar_elements:
            cols = st.columns(len(chat_toolbar_elements))
            for i, element in enumerate(chat_toolbar_elements):
                with cols[i]:
                    if element['type'] == 'button':
                        if st.button(element['label'], key=f\"plugin_btn_{i}\"):
                            try:
                                result = plugin_manager.execute_plugin_action(
                                    element['plugin'], 
                                    element['action']
                                )
                                st.success(f\"Plugin action executed: {element['label']}\")
                                # Optionally handle result
                            except Exception as e:
                                st.error(f\"Plugin action failed: {e}\")
    
    # Template selection
    all_templates = template_manager.get_all_templates()
    if all_templates:
        template_names = [\"None\"] + [f\"{template['name']} ({tid})\" for tid, template in all_templates.items()]
        template_ids = [\"\"] + list(all_templates.keys())
        
        selected_template_name = st.selectbox(
            \"Use Template...\",
            template_names,
            key=\"template_selector\"
        )
        
        # Get selected template ID
        selected_template_id = \"\"
        if selected_template_name != \"None\":
            # Extract template ID from name (format: \"Name (id)\")
            for i, name in enumerate(template_names):
                if name == selected_template_name:
                    selected_template_id = template_ids[i]
                    break
    else:
        selected_template_id = \"\"
    
    # Voice input button
    if st.button(\"🎤 Speak Question\"):
        st.info(\"Recording for 10 seconds...\")
        # Record audio
        audio_file = st.session_state.voice_processor.record_audio(duration=10)
        if audio_file:
            # Transcribe audio
            transcribed_text = st.session_state.voice_processor.transcribe_audio(audio_file)
            if transcribed_text:
                st.success(f\"Transcribed: {transcribed_text}\")
                # Add to chat input
                st.session_state.voice_input = transcribed_text
                st.rerun()
            else:
                st.error(\"Failed to transcribe audio\")
            # Clean up audio file
            if os.path.exists(audio_file):
                os.unlink(audio_file)
        else:
            st.error(\"Failed to record audio\")
    
    # Adapt to my style toggle
    st.session_state.adapt_to_style = st.checkbox(
        \"Adapt to my style\", 
        value=st.session_state.adapt_to_style,
        help=\"Personalize responses based on your preferences and question patterns\"
    )
    
    # Display chat messages with screen reader accessibility
    # Add ARIA live region for chat updates
    st.html('<div aria-live="polite" aria-atomic="true" id="chat-log">')
    
    for message in st.session_state.messages:
        with st.chat_message(message["role"], avatar=("🧑" if message["role"] == "user" else "🤖")):
            # Add role="log" equivalent through container
            st.markdown(
                f'<div role="log" aria-label="Chat message from {message["role"]}">{message["content"]}</div>',
                unsafe_allow_html=True
            )
            # Show feedback options for assistant messages
            if message["role"] == "assistant" and "question" in message:
                col1, col2, col3 = st.columns([1, 1, 4])
                with col1:
                    # Add ARIA label to like button
                    if st.button("👍", key=f"up_{message['timestamp']}", help="Like this response"):
                        you_model.log_feedback(message["question"], "Positive feedback - answer was helpful")
                        st.success("Thanks for your feedback!")
                with col2:
                    # Add ARIA label to dislike button
                    if st.button("👎", key=f"down_{message['timestamp']}", help="Dislike this response"):
                        feedback = st.text_input("What would you improve about this answer?", key=f"feedback_{message['timestamp']}")
                        if feedback:
                            you_model.log_feedback(message["question"], feedback)
                            st.success("Thanks for your feedback!")
    
    st.html('</div>')
    
    # Chat input
    if prompt := st.chat_input(\"Ask a question about your documents...\"):
        # Apply template if selected
        if selected_template_id:
            # Prepare variables for template
            variables = {
                \"query\": prompt,
                \"context\": \"\\n\\n\".join([chunk.get(\"text\", \"\") for chunk in st.session_state.chunks[:3]]) if st.session_state.chunks else \"\",
                \"summary\": st.session_state.summary if st.session_state.summary else \"\"
            }
            
            # Render template
            rendered_prompt = template_manager.render_template(selected_template_id, variables)
            if rendered_prompt:
                prompt = rendered_prompt
                st.info(f\"Using template: {all_templates[selected_template_id]['name']}\")
        
        # Add user message to chat
        st.session_state.messages.append({
            \"role\": \"user\", 
            \"content\": prompt,
            \"timestamp\": datetime.now().isoformat()
        })
        with st.chat_message(\"user\"):
            st.markdown(prompt)
        
        # Generate response
        if st.session_state.chunks:
            with st.chat_message(\"assistant\"):
                # Call plugin hook for question processing
                if ENABLE_PLUGINS:
                    plugin_manager.call_hook(\"on_question\", prompt)
                
                # Use the enhanced RAG response with real-time status and streaming
                try:
                    # Create containers for different UI elements
                    status_placeholder = st.empty()
                    progress_bar = st.progress(0)
                    response_container = st.container()
                    confidence_container = st.empty()
                    context_container = st.container()
                    
                    # Disable chat input during response
                    if 'chat_input_disabled' not in st.session_state:
                        st.session_state.chat_input_disabled = False
                    st.session_state.chat_input_disabled = True
                    
                    # Initialize response tracking
                    response_text = \"\"
                    confidence_level = \"Low\"
                    used_chunks = []
                    
                    # Show initial status
                    status_placeholder.info(\"🔄 Initializing...\")
                    progress_bar.progress(10)
                    
                    # Get relevant chunks based on dynamic context sizing
                    from src.query_complexity import determine_context_size
                    dynamic_chunks_size = determine_context_size(prompt)
                    
                    # Override with session state setting if available and dynamic context is disabled
                    if not getattr(st.session_state, 'enable_dynamic_context', True):
                        max_chunks = getattr(st.session_state, 'max_context_size', 5)
                        dynamic_chunks_size = min(dynamic_chunks_size, max_chunks)
                    
                    # If speed is prioritized, limit the context size further
                    if getattr(st.session_state, 'prioritize_speed', False):
                        dynamic_chunks_size = min(dynamic_chunks_size, 3)  # Limit to 3 chunks for speed
                    
                    # Ensure the size is reasonable (1-10)
                    dynamic_chunks_size = max(1, min(10, dynamic_chunks_size))
                    
                    relevant_chunks = st.session_state.chunks[:dynamic_chunks_size] if st.session_state.chunks else []
                    
                    # Log the decision
                    print(f"Query complexity: {dynamic_chunks_size} → retrieving {dynamic_chunks_size} chunks")
                    
                    # Show retrieval status
                    time.sleep(0.5)  # Simulate processing time
                    status_placeholder.info(\"🔍 Retrieving relevant documents...\")
                    progress_bar.progress(30)
                    
                    # Check if multi-hop reasoning is enabled
                    if getattr(st.session_state, 'enable_multi_hop', True) and len(prompt.split()) > 10:
                        status_placeholder.info(\"🧠 Planning complex query...\")
                        progress_bar.progress(50)
                        time.sleep(0.3)  # Simulate planning time
                        
                        # Use planning if enabled for complex queries
                        if hasattr(rag, 'retrieve_with_planning'):
                            planned_chunks = rag.retrieve_with_planning(prompt, max_hops=2)
                            if planned_chunks:
                                relevant_chunks = planned_chunks[:max_chunks]
                    
                    # Show thinking status
                    status_placeholder.info(\"🤔 Generating response...\")
                    progress_bar.progress(70)
                    
                    # Get response with confidence using cached function
                    rag_response = cached_rag_ask_with_confidence(
                        rag, 
                        prompt, 
                        relevant_chunks, 
                        st.session_state.adapt_to_style
                    )
                    
                    # Extract response components
                    response_text = rag_response.get(\"answer\", \"No answer generated\")
                    confidence_level = rag_response.get(\"confidence\", \"Low\")
                    used_chunks = rag_response.get(\"sources\", [])
                    
                    # Update progress
                    progress_bar.progress(90)
                    
                    # Display confidence indicator
                    confidence_badge = get_confidence_badge(confidence_level)
                    confidence_tooltip = get_confidence_tooltip(confidence_level)
                    confidence_container.caption(f\"{confidence_badge}\", help=confidence_tooltip)
                    
                    # Show typing effect for streaming output
                    status_placeholder.info(\"💨 Streaming response...\")
                    final_text = simulate_typing_effect(response_text, response_container)
                    
                    # Complete progress
                    progress_bar.progress(100)
                    status_placeholder.empty()
                    progress_bar.empty()
                    
                    # Show context panel
                    render_context_panel(relevant_chunks, expanded=False)
                    
                    # Re-enable chat input
                    st.session_state.chat_input_disabled = False
                    
                    st.toast(\"✅ Response generated!\", icon=\"🤖\")
                    
                    # Display final response with copy functionality
                    render_markdown_with_copy(final_text, show_copy=True)
                    
                    # Add to chat history
                    st.session_state.messages.append({
                        \"role\": \"assistant\", 
                        \"content\": final_text,
                        \"question\": prompt,
                        \"confidence\": confidence_level,
                        \"chunks\": used_chunks,
                        \"timestamp\": datetime.now().isoformat()
                    })
                    
                except ModelError as e:
                    st.session_state.chat_input_disabled = False
                    status_placeholder.empty()
                    progress_bar.empty()
                    error_msg = f\"Model error: {e.message}\"
                    st.error(error_msg)
                    if e.suggestion:
                        st.info(f\"💡 Suggestion: {e.suggestion}\")
                    logger.error(error_msg)
                    response_text = \"Sorry, I encountered a model error. Please check the logs for details.\"
                    
                    # Add error message to chat history
                    st.session_state.messages.append({
                        \"role\": \"assistant\", 
                        \"content\": response_text,
                        \"question\": prompt,
                        \"timestamp\": datetime.now().isoformat()
                    })
                except Exception as e:
                    st.session_state.chat_input_disabled = False
                    status_placeholder.empty()
                    progress_bar.empty()
                    error_msg = f\"Error generating response: {str(e)}\"
                    st.error(error_msg)
                    logger.error(error_msg)
                    response_text = \"Sorry, I encountered an unexpected error. Please try again.\"
                    
                    # Add error message to chat history
                    st.session_state.messages.append({
                        \"role\": \"assistant\", 
                        \"content\": response_text,
                        \"question\": prompt,
                        \"timestamp\": datetime.now().isoformat()
                    })
        else:
            with st.chat_message(\"assistant\"):
                st.warning(\"Please upload documents first to ask questions.\")
                st.session_state.messages.append({
                    \"role\": \"assistant\", 
                    \"content\": \"Please upload documents first to ask questions.\",
                    \"timestamp\": datetime.now().isoformat()
                })