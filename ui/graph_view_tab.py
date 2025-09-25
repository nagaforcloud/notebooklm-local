import streamlit as st
import os
import json
from config import NOTEBOOKS_DIR
from src.graph_visualization import generate_graph_html, get_graph_entities, search_graph_entities


def render_graph_view_tab():
    """Render the graph view tab"""
    # Graph View
    st.subheader("Knowledge Graph View")
    
    # Check if graph data exists
    notebook_path = os.path.join(NOTEBOOKS_DIR, st.session_state.current_notebook)
    graph_file = os.path.join(notebook_path, "graph.json")
    
    if not os.path.exists(graph_file):
        st.info("No knowledge graph data found. Upload documents to generate a knowledge graph.")
    else:
        # Load graph data
        try:
            with open(graph_file, 'r') as f:
                graph_data = json.load(f)
            st.write(f"**Graph Statistics:** {len(graph_data)} relationships extracted")
        except Exception as e:
            st.error(f"Error loading graph data: {e}")
            graph_data = []
        
        # Search functionality
        st.markdown("---")
        st.subheader("Search Graph")
        search_term = st.text_input("Search for entities in the knowledge graph:")
        
        if search_term:
            related_triples = search_graph_entities(st.session_state.current_notebook, search_term)
            if related_triples:
                st.write(f"**Found {len(related_triples)} related facts:**")
                for triple in related_triples[:10]:  # Show first 10
                    st.write(f"• {triple['s']} **{triple['p']}** {triple['o']}")
                if len(related_triples) > 10:
                    st.write(f"... and {len(related_triples) - 10} more.")
            else:
                st.write("No related facts found.")
        
        # Entity list
        st.markdown("---")
        st.subheader("All Entities")
        entities = get_graph_entities(st.session_state.current_notebook)
        if entities:
            st.write(f"**{len(entities)} unique entities found:**")
            # Display entities in columns
            cols = st.columns(3)
            for i, entity in enumerate(entities):
                cols[i % 3].write(f"• {entity}")
        else:
            st.write("No entities found.")
        
        # Graph visualization
        st.markdown("---")
        st.subheader("Graph Visualization")
        
        # Button to generate visualization
        if st.button("Generate Graph Visualization"):
            try:
                # Generate HTML content
                html_content = generate_graph_html(st.session_state.current_notebook)
                
                # Save to temporary file
                viz_file = os.path.join(notebook_path, "graph_viz.html")
                with open(viz_file, 'w') as f:
                    f.write(html_content)
                
                # Display in iframe with proper alt text and accessibility attributes
                st.components.v1.html(
                    f"""
                    <div role="region" aria-label="Knowledge Graph Visualization" aria-describedby="graph-desc">
                        <div id="graph-desc" style="display: none;">Interactive knowledge graph showing relationships between entities extracted from your documents. Nodes represent entities and edges represent relationships.</div>
                        {html_content}
                    </div>
                    """, 
                    height=700, 
                    scrolling=True
                )
            except Exception as e:
                st.error(f"Error generating visualization: {e}")
        else:
            st.info("Click 'Generate Graph Visualization' to view the interactive knowledge graph.")