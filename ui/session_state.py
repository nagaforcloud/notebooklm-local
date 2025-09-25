import streamlit as st


def initialize_session_state():
    """Initialize all session state variables"""
    if 'current_notebook' not in st.session_state:
        st.session_state.current_notebook = None
    if 'notebooks' not in st.session_state:
        st.session_state.notebooks = []
    if 'summary' not in st.session_state:
        st.session_state.summary = ""
    if 'chunks' not in st.session_state:
        st.session_state.chunks = []
    if 'show_onboarding' not in st.session_state:
        st.session_state.show_onboarding = True
    if 'dark_mode' not in st.session_state:
        st.session_state.dark_mode = False
    if 'first_run' not in st.session_state:
        st.session_state.first_run = True
    if 'voice_input' not in st.session_state:
        st.session_state.voice_input = None
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'adapt_to_style' not in st.session_state:
        st.session_state.adapt_to_style = False
    if 'processing_documents' not in st.session_state:
        st.session_state.processing_documents = False
    if 'selected_template_id' not in st.session_state:
        st.session_state.selected_template_id = ""
    if 'running_workflow' not in st.session_state:
        st.session_state.running_workflow = None
    if 'running_custom_workflow' not in st.session_state:
        st.session_state.running_custom_workflow = False
    if 'workflow_steps' not in st.session_state:
        st.session_state.workflow_steps = []
    if 'active_persona' not in st.session_state:
        # Load persona from config or set default
        from ui.components import load_persona_from_config
        loaded_persona = load_persona_from_config()
        st.session_state.active_persona = loaded_persona if loaded_persona else None
    if 'chat_input_disabled' not in st.session_state:
        st.session_state.chat_input_disabled = False
    if 'enable_multi_hop' not in st.session_state:
        st.session_state.enable_multi_hop = True
    if 'max_context_size' not in st.session_state:
        st.session_state.max_context_size = 5
    if 'first_run_complete' not in st.session_state:
        # Load onboarding completion status from config
        from ui.components import load_onboarding_status
        st.session_state.first_run_complete = load_onboarding_status()
    if 'onboarding_step' not in st.session_state:
        st.session_state.onboarding_step = None
    if 'enable_multi_hop_reasoning' not in st.session_state:
        st.session_state.enable_multi_hop_reasoning = True
    
    # Accessibility settings
    if 'high_contrast_mode' not in st.session_state:
        st.session_state.high_contrast_mode = False
        
    if 'text_size' not in st.session_state:
        st.session_state.text_size = 'medium'
        
    if 'reduced_motion' not in st.session_state:
        st.session_state.reduced_motion = False
    
    # Performance settings
    if 'prioritize_speed' not in st.session_state:
        st.session_state.prioritize_speed = False