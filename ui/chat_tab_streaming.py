import streamlit as st
from datetime import datetime
from src.error_handler import logger, ModelError
from src.you_model import you_model
from src.template_manager import template_manager
from src.background_processor import cached_rag_ask
from src.ux_utils import render_markdown_with_copy
import asyncio


def render_chat_tab(rag, embedder, ENABLE_PLUGINS, plugin_manager):
    """Render the chat tab"""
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
                
                # Use the new streaming RAG response
                try:
                    # Create placeholders for status updates and final response
                    status_placeholder = st.empty()
                    response_container = st.container()
                    
                    # Disable chat input during response
                    if 'chat_input_disabled' not in st.session_state:
                        st.session_state.chat_input_disabled = False
                    st.session_state.chat_input_disabled = True
                    
                    # Initialize response_text variable
                    response_text = ""
                    
                    # Get relevant chunks based on dynamic context sizing
                    from src.query_complexity import determine_context_size
                    dynamic_chunks_size = determine_context_size(prompt)
                    
                    # Override with session state setting if available and dynamic context is disabled
                    if not getattr(st.session_state, 'enable_dynamic_context', True):
                        max_chunks = getattr(st.session_state, 'max_context_size', 5)
                        dynamic_chunks_size = min(dynamic_chunks_size, max_chunks)
                    
                    # Ensure the size is reasonable (1-10)
                    dynamic_chunks_size = max(1, min(10, dynamic_chunks_size))
                    
                    relevant_chunks = st.session_state.chunks[:dynamic_chunks_size] if st.session_state.chunks else []
                    
                    # Stream generator with context
                    stream_generator = rag.stream_rag_response_with_context(prompt, relevant_chunks, st.session_state.adapt_to_style)
                    
                    # Process the stream events
                    for event in stream_generator:
                        if event["type"] == "status":
                            status_placeholder.info(event["content"])
                        elif event["type"] == "context":
                            # Optionally display context chunks (or just log them)
                            # We can implement context display if needed
                            pass
                        elif event["type"] == "start_answer":
                            status_placeholder.info("Generating response...")
                        elif event["type"] == "token":
                            response_text += event["content"]
                            
                            # Update the display in real-time
                            with response_container:
                                render_markdown_with_copy(response_text, show_copy=False)
                        elif event["type"] == "done":
                            status_placeholder.empty()  # Clear status when done
                            # Set the response as completed
                            st.session_state.chat_input_disabled = False
                            break
                    
                    # Add confidence level to the response
                    # First, extract the actual response without any ethical warnings for confidence assessment
                    response_for_confidence = response_text
                    warning_start = response_text.find("

⚠️")
                    if warning_start != -1:
                        response_for_confidence = response_text[:warning_start]
                    
                    from src.rag import RAG
                    rag_instance = rag  # Use the rag instance passed to the function
                    context = "

".join([chunk.get("text", "") for chunk in relevant_chunks]) if relevant_chunks else ""
                    confidence_level = rag_instance._assess_confidence(response_for_confidence, context)
                    confidence_badge = get_confidence_badge(confidence_level)
                    confidence_tooltip = get_confidence_tooltip(confidence_level)
                    st.caption(f"{confidence_badge}", help=confidence_tooltip)
                    
                    st.toast("✅ Response generated!", icon="🤖")
                    
                    # Display final response with copy functionality
                    render_markdown_with_copy(response_text, show_copy=True)
                    
                    # Show context panel (expandable)
                    render_context_panel(relevant_chunks, expanded=False)
                    
                    # Add to chat history
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": response_text,
                        "question": prompt,
                        "confidence": confidence_level,
                        "chunks": [f"Chunk {i+1}" for i in range(len(relevant_chunks))] if relevant_chunks else [],
                        "timestamp": datetime.now().isoformat()
                    })
                    
                except ModelError as e:
                    st.session_state.chat_input_disabled = False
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