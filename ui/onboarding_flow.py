import streamlit as st
from datetime import datetime
from src.user_personas import PERSONAS, get_persona_by_id
from src.query_complexity import determine_context_size
import json
import os
from config import ROOT_DIR


def save_onboarding_complete():
    """Save onboarding completion status to config"""
    config_path = os.path.join(ROOT_DIR, "config.json")
    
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
    config_path = os.path.join(ROOT_DIR, "config.json")
    
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            return config.get("first_run_complete", False)
        except Exception as e:
            print(f"Error loading onboarding status from config: {e}")
            return False
    return False


def show_welcome_modal():
    """Show welcome modal for first-time users"""
    st.markdown("""
    <div style="text-align: center; padding: 20px;">
        <h1>📘 Welcome to NotebookLM-Local!</h1>
        <p style="font-size: 18px;">Your privacy-first, offline AI research assistant</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 🎯 **Goal-Oriented**")
        st.markdown("Focus on what matters most to you")
        
    with col2:
        st.markdown("### 🔒 **Privacy First**")
        st.markdown("All processing happens locally")
        
    with col3:
        st.markdown("### 🧠 **AI-Powered**")
        st.markdown("Smart answers grounded in your documents")
    
    st.markdown("---")
    
    # Show key features
    st.subheader("✨ Key Features")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**📚 Document Processing**")
        st.markdown("- Upload PDF, TXT, DOCX files")
        st.markdown("- Automatic text chunking and embedding")
        st.markdown("- AI-powered document summarization")
        
        st.markdown("**💬 Smart Chat**")
        st.markdown("- Ask questions about your documents")
        st.markdown("- Answers grounded in your uploaded sources (RAG)")
        st.markdown("- Personalized responses that adapt to your style")
        
    with col2:
        st.markdown("**🧠 Knowledge Management**")
        st.markdown("- Organize content into notebooks")
        st.markdown("- Extract entities and relationships")
        st.markdown("- Visualize knowledge graphs")
        
        st.markdown("**🎧 Voice Interface** *(Offline)*")
        st.markdown("- Speak questions with voice-to-text")
        st.markdown("- Listen to answers with text-to-speech")
        st.markdown("- Fully offline processing")
    
    st.markdown("---")
    
    # Navigation buttons
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.button("⬅️ Back"):
            st.session_state.onboarding_step = "welcome"
            st.rerun()
            
    with col2:
        st.markdown("<div style='text-align: center;'>Step 1 of 5</div>", unsafe_allow_html=True)
        
    with col3:
        if st.button("Next ➡️"):
            st.session_state.onboarding_step = "persona_selection"
            st.rerun()


def show_persona_selection_modal():
    """Show persona selection modal"""
    st.markdown("""
    <div style="text-align: center; padding: 20px;">
        <h2>👤 What kind of work do you do?</h2>
        <p style="font-size: 16px;">Help us personalize your experience</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Create persona cards
    cols = st.columns(len(PERSONAS))
    
    for i, persona in enumerate(PERSONAS):
        with cols[i]:
            # Create a card-like appearance
            st.markdown(f"""
            <div style="border: 1px solid #ddd; border-radius: 10px; padding: 15px; margin: 10px 0; text-align: center;">
                <h4>{persona['name']}</h4>
                <p style="font-size: 14px; color: #666;">{persona['description']}</p>
                <p style="font-size: 12px; color: #888;">Features: {', '.join(persona['suggested_features'][:2])}</p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button(f"Select {persona['name']}", key=f"select_{persona['id']}"):
                st.session_state.active_persona = persona['id']
                # Save to config
                from ui.components import save_persona_to_config
                save_persona_to_config(persona['id'])
                st.session_state.onboarding_step = "walkthrough_intro"
                st.rerun()
    
    # Show selected persona info
    if 'active_persona' in st.session_state:
        persona = get_persona_by_id(st.session_state.active_persona)
        if persona:
            st.info(f"Selected: **{persona['name']}** - Recommended features: {', '.join(persona['suggested_features'])}")
    
    st.markdown("---")
    
    # Navigation buttons
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.button("⬅️ Back"):
            st.session_state.onboarding_step = "welcome"
            st.rerun()
            
    with col2:
        st.markdown("<div style='text-align: center;'>Step 2 of 5</div>", unsafe_allow_html=True)
        
    with col3:
        if st.button("Next ➡️"):
            st.session_state.onboarding_step = "walkthrough_intro"
            st.rerun()


def show_walkthrough_intro_modal():
    """Show walkthrough introduction modal"""
    st.markdown("""
    <div style="text-align: center; padding: 20px;">
        <h2>🧭 Quick Tour</h2>
        <p style="font-size: 16px;">Learn the basics in 4 simple steps</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    ### 🚀 Let's get you started with NotebookLM-Local!
    
    In this quick tour, you'll learn how to:
    1. Upload documents
    2. Ask questions about your content
    3. Understand confidence indicators
    4. Copy responses for your work
    
    This should take less than 2 minutes.
    """)
    
    st.markdown("---")
    
    # Navigation buttons
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.button("⬅️ Back"):
            st.session_state.onboarding_step = "persona_selection"
            st.rerun()
            
    with col2:
        st.markdown("<div style='text-align: center;'>Step 3 of 5</div>", unsafe_allow_html=True)
        
    with col3:
        if st.button("Start Tour ➡️"):
            st.session_state.onboarding_step = "walkthrough_step1"
            st.rerun()


def show_walkthrough_step1_modal():
    """Show walkthrough step 1: Upload documents"""
    st.markdown("""
    <div style="text-align: center; padding: 20px;">
        <h2>📤 Step 1: Upload Documents</h2>
        <p style="font-size: 16px;">Add your PDF, TXT, or DOCX files</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    ### 📁 How to Upload Documents
    
    1. **Click the "Documents" tab** in the sidebar
    2. **Drag & drop files** or click "Browse files"
    3. **Supported formats**: PDF, TXT, DOCX
    4. **Automatic processing**: Files are chunked and embedded
    
    Your documents are processed locally and never leave your device.
    """)
    
    # Show animated upload example
    st.markdown("#### 💡 Try it now:")
    st.info("In the sidebar, click 'Documents' then drag a file here or click 'Browse files'")
    
    # Highlight the sidebar
    st.markdown("""
    <div style="background-color: #e8f4ff; padding: 15px; border-radius: 10px; border-left: 5px solid #2196F3;">
        <strong>👉 Pro Tip:</strong> Try uploading a short PDF document to follow along with the tour!
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Navigation buttons
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.button("⬅️ Back"):
            st.session_state.onboarding_step = "walkthrough_intro"
            st.rerun()
            
    with col2:
        st.markdown("<div style='text-align: center;'>Step 4 of 5: Upload Documents</div>", unsafe_allow_html=True)
        
    with col3:
        if st.button("Next: Ask Questions ➡️"):
            st.session_state.onboarding_step = "walkthrough_step2"
            st.rerun()


def show_walkthrough_step2_modal():
    """Show walkthrough step 2: Ask questions"""
    st.markdown("""
    <div style="text-align: center; padding: 20px;">
        <h2>❓ Step 2: Ask Questions</h2>
        <p style="font-size: 16px;">Get answers grounded in your documents</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    ### 💬 How to Ask Questions
    
    1. **Click the "Chat" tab** in the sidebar
    2. **Type your question** in the input box at the bottom
    3. **Press Enter** or click the send button
    4. **Watch as NotebookLM** retrieves relevant chunks and generates an answer
    
    #### Example Questions:
    - "What is the main topic of this document?"
    - "Compare the findings in sections 2 and 3"
    - "Why is this approach better than traditional methods?"
    """)
    
    # Show sample questions with confidence levels
    st.markdown("#### 💡 Sample Questions with Confidence Levels:")
    
    sample_questions = [
        ("What's this about?", "🟢 High"),
        ("Can you summarize the key points?", "🟢 High"),
        ("Compare the main arguments in this document", "🟡 Medium"),
        ("Why is this methodology better?", "🟡 Medium"),
        ("Explain how this relates to quantum computing", "🔴 Low")
    ]
    
    for question, confidence in sample_questions:
        col1, col2 = st.columns([4, 1])
        with col1:
            st.markdown(f"- {question}")
        with col2:
            st.markdown(f"{confidence}")
    
    st.markdown("---")
    
    # Navigation buttons
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.button("⬅️ Back"):
            st.session_state.onboarding_step = "walkthrough_step1"
            st.rerun()
            
    with col2:
        st.markdown("<div style='text-align: center;'>Step 4 of 5: Ask Questions</div>", unsafe_allow_html=True)
        
    with col3:
        if st.button("Next: Confidence Indicators ➡️"):
            st.session_state.onboarding_step = "walkthrough_step3"
            st.rerun()


def show_walkthrough_step3_modal():
    """Show walkthrough step 3: Confidence indicators"""
    st.markdown("""
    <div style="text-align: center; padding: 20px;">
        <h2>📊 Step 3: Confidence Indicators</h2>
        <p style="font-size: 16px;">Understand how well-supported answers are</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    ### 🟢 Confidence Levels
    
    NotebookLM shows how confident it is in each answer:
    
    - 🟢 **High**: Strong support from your documents
    - 🟡 **Medium**: Moderate support from your documents  
    - 🔴 **Low**: Weak support or speculative answer
    - ⚪ **Unknown**: Confidence assessment unavailable
    """)
    
    # Show confidence examples
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("#### 🟢 High Confidence")
        st.markdown("Answer is well-supported by multiple document chunks")
        st.success("This approach reduces processing time by 40% according to the benchmark results.")
        
    with col2:
        st.markdown("#### 🟡 Medium Confidence")
        st.markdown("Answer has some support but limited evidence")
        st.warning("The model suggests this method might be more efficient.")
        
    with col3:
        st.markdown("#### 🔴 Low Confidence")
        st.markdown("Answer is speculative or has minimal support")
        st.error("Based on general knowledge, this could work...")
    
    st.markdown("---")
    
    # Navigation buttons
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.button("⬅️ Back"):
            st.session_state.onboarding_step = "walkthrough_step2"
            st.rerun()
            
    with col2:
        st.markdown("<div style='text-align: center;'>Step 4 of 5: Confidence Indicators</div>", unsafe_allow_html=True)
        
    with col3:
        if st.button("Next: Copy Responses ➡️"):
            st.session_state.onboarding_step = "walkthrough_step4"
            st.rerun()


def show_walkthrough_step4_modal():
    """Show walkthrough step 4: Copy responses"""
    st.markdown("""
    <div style="text-align: center; padding: 20px;">
        <h2>📋 Step 4: Copy Responses</h2>
        <p style="font-size: 16px;">Easily save answers for your work</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    ### 📋 How to Copy Responses
    
    Every answer comes with a convenient "Copy" button:
    
    1. **Look for the clipboard icon** 📋 next to each response
    2. **Click to copy** the entire answer to your clipboard
    3. **Paste anywhere** in your documents or applications
    
    #### Additional Features:
    - **Real-time status updates** during processing
    - **Streaming text output** as answers are generated
    - **Expandable context panel** to see source chunks
    - **Feedback buttons** to rate answer quality
    """)
    
    # Show animated copy example
    st.markdown("#### 💡 Try it now:")
    response_example = "Based on the document, the main findings suggest that AI adoption increases productivity by 25% while reducing operational costs by 15%."
    st.code(response_example, language="markdown")
    
    if st.button("📋 Copy Example Response"):
        st.success("Response copied to clipboard! (In the real app, this would actually copy to your system clipboard)")
    
    st.markdown("---")
    
    # Navigation buttons
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.button("⬅️ Back"):
            st.session_state.onboarding_step = "walkthrough_step3"
            st.rerun()
            
    with col2:
        st.markdown("<div style='text-align: center;'>Step 4 of 5: Copy Responses</div>", unsafe_allow_html=True)
        
    with col3:
        if st.button("Finish Tour ➡️"):
            st.session_state.onboarding_step = "completion"
            st.rerun()


def show_completion_modal():
    """Show completion modal"""
    st.markdown("""
    <div style="text-align: center; padding: 20px;">
        <h2>🎉 You're Ready to Go!</h2>
        <p style="font-size: 18px;">Start exploring NotebookLM-Local</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🚀 What's Next?")
        st.markdown("- Upload your first document")
        st.markdown("- Ask questions about your content")
        st.markdown("- Explore advanced features")
        st.markdown("- Customize your experience")
        
    with col2:
        st.markdown("### 💡 Pro Tips")
        st.markdown("- Use specific questions for better results")
        st.markdown("- Enable multi-hop reasoning for complex queries")
        st.markdown("- Adjust context size in settings")
        st.markdown("- Provide feedback to improve answers")
    
    st.markdown("---")
    
    # Completion button
    if st.button("🚀 Start Using NotebookLM", type="primary", use_container_width=True):
        # Mark onboarding as complete
        save_onboarding_complete()
        st.session_state.first_run_complete = True
        st.session_state.show_onboarding = False
        st.rerun()
    
    # Skip button for advanced users
    if st.button(".Skip for now", key="skip_onboarding"):
        # Mark onboarding as complete
        save_onboarding_complete()
        st.session_state.first_run_complete = True
        st.session_state.show_onboarding = False
        st.rerun()


def show_guided_onboarding():
    """Show the complete guided onboarding flow"""
    # Initialize onboarding step if not set
    if 'onboarding_step' not in st.session_state:
        st.session_state.onboarding_step = "welcome"
    
    # Show the appropriate modal based on current step
    if st.session_state.onboarding_step == "welcome":
        show_welcome_modal()
    elif st.session_state.onboarding_step == "persona_selection":
        show_persona_selection_modal()
    elif st.session_state.onboarding_step == "walkthrough_intro":
        show_walkthrough_intro_modal()
    elif st.session_state.onboarding_step == "walkthrough_step1":
        show_walkthrough_step1_modal()
    elif st.session_state.onboarding_step == "walkthrough_step2":
        show_walkthrough_step2_modal()
    elif st.session_state.onboarding_step == "walkthrough_step3":
        show_walkthrough_step3_modal()
    elif st.session_state.onboarding_step == "walkthrough_step4":
        show_walkthrough_step4_modal()
    elif st.session_state.onboarding_step == "completion":
        show_completion_modal()
    
    # Add skip button in sidebar for advanced users
    with st.sidebar:
        st.markdown("---")
        if st.button("Skip Onboarding", key="skip_onboarding_sidebar"):
            # Mark onboarding as complete
            save_onboarding_complete()
            st.session_state.first_run_complete = True
            st.session_state.show_onboarding = False
            st.rerun()