import time
from src.template_manager import template_manager
from src.rag import RAG

class WorkflowEngine:
    def __init__(self):
        """Initialize workflow engine."""
        self.rag = RAG()
    
    def execute_workflow(self, workflow_steps, initial_variables, progress_callback=None):
        """
        Execute a workflow with multiple template steps.
        
        Args:
            workflow_steps: List of template IDs to execute in order
            initial_variables: Initial variables dictionary
            progress_callback: Optional callback function to report progress
            
        Returns:
            Dictionary with results from each step
        """
        results = {}
        current_variables = initial_variables.copy()
        
        for i, template_id in enumerate(workflow_steps):
            # Report progress
            if progress_callback:
                progress_callback(i, len(workflow_steps), template_id)
            
            # Get template
            template = template_manager.get_template(template_id)
            if not template:
                results[f"step_{i}"] = {
                    "template_id": template_id,
                    "error": f"Template not found: {template_id}"
                }
                continue
            
            # Render template with current variables
            prompt = template_manager.render_template(template_id, current_variables)
            if not prompt:
                results[f"step_{i}"] = {
                    "template_id": template_id,
                    "error": "Failed to render template"
                }
                continue
            
            # Execute step (this would typically call the LLM)
            try:
                # For now, simulate execution
                result = self._execute_step(prompt, template)
                
                # Store result
                results[f"step_{i}"] = {
                    "template_id": template_id,
                    "template_name": template.get('name', template_id),
                    "prompt": prompt,
                    "result": result
                }
                
                # Add result to variables for next step
                current_variables[f"step_{i}_result"] = result
                current_variables["previous_result"] = result
                
            except Exception as e:
                results[f"step_{i}"] = {
                    "template_id": template_id,
                    "error": str(e)
                }
        
        return results
    
    def _execute_step(self, prompt, template):
        """
        Execute a single workflow step.
        In a real implementation, this would call the LLM.
        """
        # Simulate LLM call with a delay
        time.sleep(0.1)
        
        # For demonstration, return a mock response
        return f"Response to: {prompt[:50]}..."
    
    def get_sample_workflows(self):
        """Get sample workflows for common tasks."""
        return {
            "summarize_analyze_rebuttal": {
                "name": "Summarize → Analyze → Rebuttal",
                "description": "Summarize document, analyze arguments, write rebuttal",
                "steps": ["explain_simply", "find_arguments", "write_rebuttal"]
            },
            "research_analysis": {
                "name": "Research → Analysis",
                "description": "Research topic and analyze findings",
                "steps": ["explain_simply", "find_arguments"]
            }
        }

# Global instance
workflow_engine = WorkflowEngine()