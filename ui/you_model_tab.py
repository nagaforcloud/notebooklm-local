import streamlit as st
from src.you_model import you_model


def render_you_model_tab():
    """Render the you model tab"""
    # You Model Insights
    st.subheader("Your Personal AI Insights")
    
    # Show behavioral insights
    insights = you_model.get_behavioral_insights()
    if insights:
        st.write("Based on your interactions, here's what I've learned about your preferences:")
        for insight in insights:
            st.info(insight)
    else:
        st.info("Interact more with the AI to build up insights about your preferences.")
    
    st.markdown("---")
    
    # Show recent questions
    if you_model.profile["questions_asked"]:
        st.write("**Recent Questions:**")
        recent_questions = you_model.profile["questions_asked"][-5:]  # Last 5 questions
        for q in reversed(recent_questions):
            st.write(f"- {q['question']}")
    else:
        st.write("No questions asked yet.")
    
    st.markdown("---")
    
    # Manual preference settings
    st.subheader("Manual Preferences")
    st.write("Adjust your preferences directly:")
    
    # Preferred length
    length_options = ["short", "medium", "long"]
    current_length = you_model.profile["preferred_length"]
    new_length = st.selectbox("Preferred answer length:", length_options, index=length_options.index(current_length))
    if new_length != current_length:
        you_model.update_preferred_length(new_length)
        st.success(f"Updated preferred length to {new_length}")
    
    # Behavioral preferences
    st.write("What types of responses do you prefer?")
    prefers_counter = st.checkbox(
        "Include counterarguments and alternative perspectives", 
        value=you_model.profile["behavioral_insights"]["prefers_counterarguments"]
    )
    prefers_examples = st.checkbox(
        "Include concrete examples", 
        value=you_model.profile["behavioral_insights"]["prefers_examples"]
    )
    prefers_technical = st.checkbox(
        "Include technical details", 
        value=you_model.profile["behavioral_insights"]["prefers_technical_detail"]
    )
    
    if (prefers_counter != you_model.profile["behavioral_insights"]["prefers_counterarguments"] or
        prefers_examples != you_model.profile["behavioral_insights"]["prefers_examples"] or
        prefers_technical != you_model.profile["behavioral_insights"]["prefers_technical_detail"]):
        
        you_model.profile["behavioral_insights"]["prefers_counterarguments"] = prefers_counter
        you_model.profile["behavioral_insights"]["prefers_examples"] = prefers_examples
        you_model.profile["behavioral_insights"]["prefers_technical_detail"] = prefers_technical
        you_model._save_profile()
        st.success("Updated your preferences!")