import os
import yaml
import json
from pathlib import Path
from config import ROOT_DIR

# Template directories
TEMPLATES_DIR = os.path.join(ROOT_DIR, "templates")
USER_TEMPLATES_DIR = os.path.join(ROOT_DIR, "user_templates")

class TemplateManager:
    def __init__(self):
        """Initialize template manager."""
        self._ensure_directories()
        self.templates = {}
        self.user_templates = {}
        self._load_templates()
    
    def _ensure_directories(self):
        """Ensure template directories exist."""
        os.makedirs(TEMPLATES_DIR, exist_ok=True)
        os.makedirs(USER_TEMPLATES_DIR, exist_ok=True)
    
    def _load_templates(self):
        """Load all templates from templates/ and user_templates/ directories."""
        # Load built-in templates
        self.templates = self._load_templates_from_directory(TEMPLATES_DIR)
        
        # Load user templates
        self.user_templates = self._load_templates_from_directory(USER_TEMPLATES_DIR)
    
    def _load_templates_from_directory(self, directory):
        """Load templates from a specific directory."""
        templates = {}
        
        if not os.path.exists(directory):
            return templates
        
        for filename in os.listdir(directory):
            if filename.endswith('.yaml') or filename.endswith('.yml'):
                file_path = os.path.join(directory, filename)
                try:
                    with open(file_path, 'r') as f:
                        template_data = yaml.safe_load(f)
                        template_id = os.path.splitext(filename)[0]
                        templates[template_id] = template_data
                except Exception as e:
                    print(f"Error loading template {filename}: {e}")
        
        return templates
    
    def get_all_templates(self):
        """Get all templates (built-in + user)."""
        all_templates = self.templates.copy()
        all_templates.update(self.user_templates)
        return all_templates
    
    def get_template(self, template_id):
        """Get a specific template by ID."""
        # Check user templates first
        if template_id in self.user_templates:
            return self.user_templates[template_id]
        # Then check built-in templates
        elif template_id in self.templates:
            return self.templates[template_id]
        else:
            return None
    
    def create_template(self, template_id, template_data):
        """Create a new user template."""
        # Validate template data
        required_fields = ['name', 'prompt']
        for field in required_fields:
            if field not in template_data:
                raise ValueError(f"Missing required field: {field}")
        
        # Save to user templates directory
        file_path = os.path.join(USER_TEMPLATES_DIR, f"{template_id}.yaml")
        try:
            with open(file_path, 'w') as f:
                yaml.dump(template_data, f, default_flow_style=False, allow_unicode=True)
            
            # Update in memory
            self.user_templates[template_id] = template_data
            return True
        except Exception as e:
            print(f"Error creating template {template_id}: {e}")
            return False
    
    def update_template(self, template_id, template_data):
        """Update an existing user template."""
        # Check if template exists
        if template_id not in self.user_templates:
            raise ValueError(f"Template {template_id} not found in user templates")
        
        # Validate template data
        required_fields = ['name', 'prompt']
        for field in required_fields:
            if field not in template_data:
                raise ValueError(f"Missing required field: {field}")
        
        # Save to user templates directory
        file_path = os.path.join(USER_TEMPLATES_DIR, f"{template_id}.yaml")
        try:
            with open(file_path, 'w') as f:
                yaml.dump(template_data, f, default_flow_style=False, allow_unicode=True)
            
            # Update in memory
            self.user_templates[template_id] = template_data
            return True
        except Exception as e:
            print(f"Error updating template {template_id}: {e}")
            return False
    
    def delete_template(self, template_id):
        """Delete a user template."""
        if template_id not in self.user_templates:
            raise ValueError(f"Template {template_id} not found in user templates")
        
        file_path = os.path.join(USER_TEMPLATES_DIR, f"{template_id}.yaml")
        try:
            os.remove(file_path)
            del self.user_templates[template_id]
            return True
        except Exception as e:
            print(f"Error deleting template {template_id}: {e}")
            return False
    
    def render_template(self, template_id, variables):
        """
        Render a template with provided variables.
        Returns the rendered prompt or None if template not found.
        """
        template = self.get_template(template_id)
        if not template:
            return None
        
        prompt = template.get('prompt', '')
        
        # Replace variables in the prompt
        for var_name, var_value in variables.items():
            placeholder = f"{{{{{var_name}}}}}"
            prompt = prompt.replace(placeholder, str(var_value))
        
        return prompt
    
    def get_template_categories(self):
        """Get all unique template categories."""
        all_templates = self.get_all_templates()
        categories = set()
        
        for template in all_templates.values():
            category = template.get('category', 'uncategorized')
            categories.add(category)
        
        return sorted(list(categories))

# Global instance
template_manager = TemplateManager()