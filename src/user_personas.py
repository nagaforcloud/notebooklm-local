# src/user_personas.py

# Define user personas for personalized onboarding and feature recommendations

RESEARCHER = {
    "id": "researcher",
    "name": "Academic Researcher",
    "description": "Works with papers, needs deep analysis",
    "suggested_features": ["Knowledge Graph", "Multi-hop Reasoning", "Compare Documents", "Citation Tracking"]
}

EXECUTIVE = {
    "id": "executive",
    "name": "Business Executive",
    "description": "Needs quick insights from reports",
    "suggested_features": ["Executive Summaries", "Key Points Extraction", "Time-saving Templates", "Data Visualization"]
}

LEARNER = {
    "id": "learner",
    "name": "Student/Lifelong Learner",
    "description": "Learning new topics, needs explanations",
    "suggested_features": ["Concept Simplification", "Learning Pathways", "Flashcards Generator", "Progress Tracking"]
}

PRIVACY_CONSCIOUS = {
    "id": "privacy_conscious",
    "name": "Privacy-Conscious User",
    "description": "Values data security and local processing",
    "suggested_features": ["Local Processing Only", "Automatic Data Expiration", "Encryption Options", "No Cloud Sync"]
}

# List of all personas for easy iteration
PERSONAS = [RESEARCHER, EXECUTIVE, LEARNER, PRIVACY_CONSCIOUS]

# Mapping for quick lookup by ID
PERSONA_MAP = {persona["id"]: persona for persona in PERSONAS}


def get_persona_by_id(persona_id):
    """Get persona by ID"""
    return PERSONA_MAP.get(persona_id)


def get_all_personas():
    """Get all personas"""
    return PERSONAS


def get_persona_suggestions(persona_id):
    """Get suggested features for a persona"""
    persona = get_persona_by_id(persona_id)
    if persona:
        return persona.get("suggested_features", [])
    return []


def get_persona_description(persona_id):
    """Get description for a persona"""
    persona = get_persona_by_id(persona_id)
    if persona:
        return persona.get("description", "")
    return ""