import json
import os
from datetime import datetime
from collections import defaultdict
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.cluster import KMeans
from config import ROOT_DIR

USER_PROFILE_PATH = os.path.join(ROOT_DIR, "user_profile.json")

# Default user profile structure
DEFAULT_PROFILE = {
    "created_at": None,
    "last_updated": None,
    "questions_asked": [],
    "feedback": [],
    "preferred_length": "medium",  # short, medium, long
    "common_topics": [],
    "topic_embeddings": [],
    "topic_clusters": [],
    "behavioral_insights": {
        "prefers_counterarguments": False,
        "prefers_examples": False,
        "prefers_technical_detail": False,
        "common_question_types": []
    }
}

class YouModel:
    def __init__(self):
        """Initialize the You Model with user profile."""
        self.model = SentenceTransformer('all-MiniLM-L6-v2')  # Lightweight model for embeddings
        self.profile = self._load_or_create_profile()
    
    def _load_or_create_profile(self):
        """Load existing profile or create a new one."""
        if os.path.exists(USER_PROFILE_PATH):
            try:
                with open(USER_PROFILE_PATH, 'r') as f:
                    profile = json.load(f)
                # Ensure all required fields exist
                for key in DEFAULT_PROFILE:
                    if key not in profile:
                        profile[key] = DEFAULT_PROFILE[key]
                return profile
            except Exception as e:
                print(f"Error loading profile: {e}")
                return self._create_new_profile()
        else:
            return self._create_new_profile()
    
    def _create_new_profile(self):
        """Create a new user profile."""
        profile = DEFAULT_PROFILE.copy()
        profile["created_at"] = datetime.now().isoformat()
        profile["last_updated"] = datetime.now().isoformat()
        self._save_profile(profile)
        return profile
    
    def _save_profile(self, profile=None):
        """Save the user profile to disk."""
        if profile is None:
            profile = self.profile
        
        profile["last_updated"] = datetime.now().isoformat()
        
        try:
            with open(USER_PROFILE_PATH, 'w') as f:
                json.dump(profile, f, indent=2)
        except Exception as e:
            print(f"Error saving profile: {e}")
    
    def log_question(self, question, context=None):
        """Log a question asked by the user."""
        question_entry = {
            "timestamp": datetime.now().isoformat(),
            "question": question,
            "context": context or "general"
        }
        
        self.profile["questions_asked"].append(question_entry)
        
        # Update common question types based on question patterns
        self._update_question_types(question)
        
        self._save_profile()
    
    def log_feedback(self, question, feedback, rating=None):
        """Log user feedback on an answer."""
        feedback_entry = {
            "timestamp": datetime.now().isoformat(),
            "question": question,
            "feedback": feedback,
            "rating": rating  # e.g., thumbs up/down or 1-5 scale
        }
        
        self.profile["feedback"].append(feedback_entry)
        
        # Update preferences based on feedback
        self._update_preferences_from_feedback(feedback)
        
        self._save_profile()
    
    def _update_question_types(self, question):
        """Update common question types based on question patterns."""
        question_lower = question.lower()
        types = self.profile["behavioral_insights"]["common_question_types"]
        
        # Simple pattern matching for question types
        if "why" in question_lower or "reason" in question_lower:
            if "why" not in types:
                types.append("why")
        if "how" in question_lower or "process" in question_lower:
            if "how" not in types:
                types.append("how")
        if "what" in question_lower:
            if "what" not in types:
                types.append("what")
        if "compare" in question_lower or "difference" in question_lower:
            if "comparison" not in types:
                types.append("comparison")
        if "best" in question_lower or "recommend" in question_lower:
            if "recommendation" not in types:
                types.append("recommendation")
    
    def _update_preferences_from_feedback(self, feedback):
        """Update user preferences based on feedback."""
        feedback_lower = feedback.lower()
        
        # Update preferred length
        if "too long" in feedback_lower or "concise" in feedback_lower:
            self.profile["preferred_length"] = "short"
        elif "too short" in feedback_lower or "more detail" in feedback_lower:
            self.profile["preferred_length"] = "long"
        
        # Update behavioral insights
        insights = self.profile["behavioral_insights"]
        if "counterargument" in feedback_lower or "opposing view" in feedback_lower:
            insights["prefers_counterarguments"] = True
        if "example" in feedback_lower or "instance" in feedback_lower:
            insights["prefers_examples"] = True
        if "technical" in feedback_lower or "detail" in feedback_lower:
            insights["prefers_technical_detail"] = True
    
    def update_preferred_length(self, length):
        """Update the user's preferred answer length."""
        if length in ["short", "medium", "long"]:
            self.profile["preferred_length"] = length
            self._save_profile()
    
    def get_personalized_prompt_modifiers(self):
        """Get prompt modifiers based on user preferences."""
        modifiers = []
        
        # Add length preference
        if self.profile["preferred_length"] == "short":
            modifiers.append("Answer concisely and briefly.")
        elif self.profile["preferred_length"] == "long":
            modifiers.append("Provide a detailed and comprehensive answer.")
        
        # Add behavioral preferences
        insights = self.profile["behavioral_insights"]
        if insights["prefers_counterarguments"]:
            modifiers.append("Include counterarguments or alternative perspectives.")
        if insights["prefers_examples"]:
            modifiers.append("Include concrete examples to illustrate points.")
        if insights["prefers_technical_detail"]:
            modifiers.append("Include technical details and specifications.")
        
        return modifiers
    
    def get_behavioral_insights(self):
        """Get insights about the user's questioning patterns."""
        insights = []
        
        # Preferred length
        insights.append(f"You usually prefer {self.profile['preferred_length']} answers.")
        
        # Common question types
        if self.profile["behavioral_insights"]["common_question_types"]:
            types = ", ".join(self.profile["behavioral_insights"]["common_question_types"])
            insights.append(f"You often ask {types} questions.")
        
        # Behavioral preferences
        if self.profile["behavioral_insights"]["prefers_counterarguments"]:
            insights.append("You often ask for counterarguments or alternative perspectives.")
        if self.profile["behavioral_insights"]["prefers_examples"]:
            insights.append("You prefer answers with concrete examples.")
        if self.profile["behavioral_insights"]["prefers_technical_detail"]:
            insights.append("You prefer technical details in answers.")
        
        # Common topics (will be updated by topic clustering)
        if self.profile["common_topics"]:
            topics = ", ".join(self.profile["common_topics"][:3])  # Top 3 topics
            insights.append(f"You usually ask about {topics}.")
        
        return insights
    
    def cluster_topics(self):
        """Cluster questions into topics using embeddings."""
        if len(self.profile["questions_asked"]) < 3:
            return  # Not enough questions to cluster
        
        try:
            # Extract questions
            questions = [q["question"] for q in self.profile["questions_asked"]]
            
            # Generate embeddings
            embeddings = self.model.encode(questions)
            self.profile["topic_embeddings"] = embeddings.tolist()
            
            # Determine number of clusters (max 5, or quarter the number of questions)
            n_clusters = min(5, max(2, len(questions) // 4))
            
            # Perform clustering
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            cluster_labels = kmeans.fit_predict(embeddings)
            
            # Group questions by cluster
            clusters = defaultdict(list)
            for i, label in enumerate(cluster_labels):
                clusters[label].append(questions[i])
            
            # Extract common topics from clusters
            common_topics = []
            for label, cluster_questions in clusters.items():
                # For simplicity, we'll use the first question as a representative
                # In a more advanced implementation, we could use centroid analysis
                if cluster_questions:
                    common_topics.append(f"Topic {label+1}")  # Placeholder names
            
            self.profile["common_topics"] = common_topics
            self.profile["topic_clusters"] = [{"label": int(k), "questions": v} for k, v in clusters.items()]
            
            self._save_profile()
        except Exception as e:
            print(f"Error clustering topics: {e}")

# Global instance
you_model = YouModel()