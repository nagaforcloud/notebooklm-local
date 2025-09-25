import streamlit as st
from src.template_manager import template_manager
from src.workflow_engine import workflow_engine
from config import NOTEBOOKS_DIR


def render_templates_tab():
    \"\"\"Render the templates tab\"\"\"
    # Templates Management
    st.subheader(\"Prompt Templates\")
    
    # Template management interface
    template_tabs = st.tabs([\"Browse Templates\", \"Create Template\", \"Workflows\"])
    
    with template_tabs[0]:
        # Browse Templates
        st.write(\"Browse and use existing templates:\")
        
        all_templates = template_manager.get_all_templates()
        if not all_templates:
            st.info(\"No templates found. Create your first template!\")
        else:
            # Group templates by category
            categories = template_manager.get_template_categories()
            for category in categories:
                st.markdown(f\"### {category.title()}\")
                category_templates = {k: v for k, v in all_templates.items() if v.get('category', 'uncategorized') == category}
                
                for template_id, template in category_templates.items():
                    with st.expander(f\"{template['name']} ({template_id})\", expanded=False):
                        st.write(f\"**Description:** {template.get('description', 'No description')}\")
                        st.write(f\"**Hotkey:** {template.get('hotkey', 'None')}\")
                        st.write(\"**Variables:**\")
                        for var in template.get('variables', []):
                            st.write(f\"  • {{{{{var}}}}}\")
                        
                        st.markdown(\"**Prompt Template:**\")
                        st.code(template['prompt'], language=\"markdown\")
                        
                        # Use template button
                        if st.button(f\"Use {template['name']}\", key=f\"use_{template_id}\"):
                            st.session_state.selected_template_id = template_id
                            st.success(f\"Selected template: {template['name']}\")
                            st.rerun()
    
    with template_tabs[1]:
        # Create/Edit Template
        st.write(\"Create or edit templates:\")
        
        # Template editor
        with st.form(\"template_editor\"):
            template_name = st.text_input(\"Template Name\")
            template_description = st.text_area(\"Description\")
            template_category = st.selectbox(\"Category\", [\"explanation\", \"analysis\", \"writing\", \"research\", \"other\"])
            template_hotkey = st.text_input(\"Hotkey (e.g., Ctrl+E)\")
            
            st.markdown(\"**Prompt Template:**\")
            template_prompt = st.text_area(
                \"Prompt Template (use {{variable}} for placeholders)\",
                height=200,
                help=\"Available variables: {{context}}, {{query}}, {{summary}}\"
            )
            
            st.markdown(\"**Variables:**\")
            col1, col2, col3 = st.columns(3)
            with col1:
                use_context = st.checkbox(\"Use {{context}}\", value=\"{{context}}\" in template_prompt)
            with col2:
                use_query = st.checkbox(\"Use {{query}}\", value=\"{{query}}\" in template_prompt)
            with col3:
                use_summary = st.checkbox(\"Use {{summary}}\", value=\"{{summary}}\" in template_prompt)
            
            # Template ID (auto-generated or custom)
            template_id = st.text_input(\"Template ID (leave blank for auto-generate)\")
            
            submitted = st.form_submit_button(\"Save Template\")
            
            if submitted:
                if not template_name:
                    st.error(\"Template name is required\")
                elif not template_prompt:
                    st.error(\"Prompt template is required\")
                else:
                    # Generate template ID if not provided
                    if not template_id:
                        template_id = template_name.lower().replace(\" \", \"_\").replace(\"-\", \"_\")
                    
                    # Build variables list
                    variables = []
                    if use_context:
                        variables.append(\"context\")
                    if use_query:
                        variables.append(\"query\")
                    if use_summary:
                        variables.append(\"summary\")
                    
                    # Create template data
                    template_data = {
                        \"name\": template_name,
                        \"description\": template_description,
                        \"category\": template_category,
                        \"hotkey\": template_hotkey,
                        \"prompt\": template_prompt,
                        \"variables\": variables
                    }
                    
                    # Save template
                    try:
                        if template_manager.create_template(template_id, template_data):
                            st.success(f\"Template '{template_name}' saved successfully!\")
                            st.rerun()
                        else:
                            st.error(\"Failed to save template\")
                    except Exception as e:
                        st.error(f\"Error saving template: {e}\")
    
    with template_tabs[2]:
        # Workflows
        st.write(\"Create and run template workflows:\")
        
        # Sample workflows
        sample_workflows = workflow_engine.get_sample_workflows()
        if sample_workflows:
            st.markdown(\"### Sample Workflows\")
            for wf_id, wf in sample_workflows.items():
                with st.expander(wf[\"name\"], expanded=False):
                    st.write(f\"**Description:** {wf['description']}\")
                    st.write(\"**Steps:**\")
                    for i, step in enumerate(wf[\"steps\"]):
                        template = template_manager.get_template(step)
                        if template:
                            st.write(f\"{i+1}. {template.get('name', step)}\")
                        else:
                            st.write(f\"{i+1}. {step} (template not found)\")
                    
                    if st.button(f\"Run {wf['name']}\", key=f\"run_wf_{wf_id}\"):
                        st.session_state.running_workflow = wf_id
                        st.success(f\"Starting workflow: {wf['name']}\")
                        st.rerun()
        
        st.markdown(\"---\")
        
        # Custom workflow builder
        st.markdown(\"### Custom Workflow Builder\")
        
        # Available templates for workflow
        all_templates = template_manager.get_all_templates()
        if not all_templates:
            st.info(\"No templates available. Create templates first.\")
        else:
            # Workflow steps
            if \"workflow_steps\" not in st.session_state:
                st.session_state.workflow_steps = []
            
            # Add step button
            template_options = [(k, f\"{v['name']} ({k})\") for k, v in all_templates.items()]
            template_options.insert(0, (\"\", \"Select a template...\"))
            
            selected_template = st.selectbox(
                \"Add template to workflow\",
                [opt[1] for opt in template_options],
                key=\"workflow_template_selector\"
            )
            
            if selected_template and selected_template != \"Select a template...\":
                # Find template ID
                template_id = None
                for tid, name in template_options:
                    if name == selected_template:
                        template_id = tid
                        break
                
                if template_id and template_id not in st.session_state.workflow_steps:
                    st.session_state.workflow_steps.append(template_id)
                    st.success(f\"Added {all_templates[template_id]['name']} to workflow\")
                    st.rerun()
            
            # Display current workflow steps
            if st.session_state.workflow_steps:
                st.markdown(\"**Current Workflow Steps:**\")
                for i, step_id in enumerate(st.session_state.workflow_steps):
                    template = all_templates.get(step_id, {})
                    col1, col2 = st.columns([4, 1])
                    with col1:
                        st.write(f\"{i+1}. {template.get('name', step_id)}\")
                    with col2:
                        if st.button(\"❌\", key=f\"remove_step_{i}\"):
                            st.session_state.workflow_steps.pop(i)
                            st.rerun()
                
                # Run workflow button
                if st.button(\"▶️ Run Workflow\"):
                    st.session_state.running_custom_workflow = True
                    st.rerun()
            
            # Run custom workflow if triggered
            if st.session_state.get(\"running_custom_workflow\", False):
                st.markdown(\"---\")
                st.subheader(\"Running Custom Workflow\")
                
                # Prepare initial variables
                initial_variables = {
                    \"context\": \"\\n\\n\".join([chunk.get(\"text\", \"\") for chunk in st.session_state.chunks[:3]]) if st.session_state.chunks else \"\",
                    \"query\": \"Analyze the provided content\",
                    \"summary\": st.session_state.summary if st.session_state.summary else \"\"
                }
                
                # Execute workflow
                with st.spinner(\"Executing workflow...\"):
                    results = workflow_engine.execute_workflow(
                        st.session_state.workflow_steps,
                        initial_variables,
                        lambda step, total, template_id: st.info(f\"Step {step+1}/{total}: {template_manager.get_template(template_id, {}).get('name', template_id)}\")
                    )
                
                # Display results
                st.success(\"Workflow completed!\")
                for step_key, step_result in results.items():
                    with st.expander(f\"Step {int(step_key.split('_')[1])+1}: {step_result.get('template_name', step_result.get('template_id', 'Unknown'))}\", expanded=True):
                        if \"error\" in step_result:
                            st.error(f\"Error: {step_result['error']}\")
                        else:
                            st.markdown(\"**Result:**\")
                            st.write(step_result.get(\"result\", \"No result\"))
                            
                            # Show prompt used
                            st.markdown(\"**Prompt used:**\")
                            st.code(step_result.get(\"prompt\", \"No prompt\"), language=\"markdown\")
                
                # Reset workflow state
                st.session_state.running_custom_workflow = False
                st.rerun()