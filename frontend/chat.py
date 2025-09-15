import streamlit as st
import sys
import os
from pathlib import Path
import json
import pandas as pd
from datetime import datetime

# Add the parent directory to the path
current_dir = Path(__file__).parent
parent_dir = current_dir.parent
sys.path.append(str(parent_dir))

# Load .env file from root directory (GenAI folder)
# Go up from frontend -> multisource_rag -> agents -> GenAI
root_dir = Path(__file__).parent.parent.parent.parent.resolve()
env_path = root_dir / ".env"
if env_path.exists():
    from dotenv import load_dotenv
    load_dotenv(env_path)
    print(f"✅ Loaded .env file from: {env_path}")
else:
    print(f"⚠️  .env file not found at: {env_path}")

from agent.multisource_rag import MultiSourceRAG
from constants import EXCEL_DIRECTORY, DOCS_DIRECTORY, GRADING_DIRECTORY

# Page configuration
st.set_page_config(
    page_title="Multi-Source RAG System",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .source-header {
        font-size: 1.2rem;
        font-weight: bold;
        color: #2e8b57;
        margin-top: 1rem;
        margin-bottom: 0.5rem;
    }
    .grading-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .source-box {
        background-color: #f8f9fa;
        padding: 0.8rem;
        border-radius: 0.3rem;
        border-left: 3px solid #28a745;
        margin-bottom: 0.5rem;
    }
    .metric-box {
        background-color: #e3f2fd;
        padding: 0.5rem;
        border-radius: 0.3rem;
        text-align: center;
        margin: 0.2rem;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_rag_system():
    """Get the RAG system instance (cached)."""
    return MultiSourceRAG()

def display_system_summary():
    """Display system summary in sidebar."""
    st.sidebar.markdown("## 📊 System Overview")
    
    try:
        rag = get_rag_system()
        summary = rag.get_system_summary()
        
        # Excel data summary
        excel_summary = summary.get("excel_summary", {})
        st.sidebar.markdown(f"**Excel Files:** {excel_summary.get('total_files', 0)}")
        
        # Document summary
        doc_summary = summary.get("document_summary", {})
        st.sidebar.markdown(f"**Documents:** {doc_summary.get('total_documents', 0)}")
        
        # Public corpus summary
        public_summary = summary.get("public_corpus_summary", {})
        st.sidebar.markdown(f"**Web Results:** {public_summary.get('total_web_results', 0)}")
        
    except Exception as e:
        st.sidebar.error(f"Error loading system summary: {e}")

def display_sources_tab(sources):
    """Display sources tab content."""
    st.markdown("### 📚 Retrieved Sources")
    
    # Excel sources
    if sources.get("excel"):
        st.markdown('<div class="source-header">📊 Excel Data Sources</div>', unsafe_allow_html=True)
        for i, source in enumerate(sources["excel"], 1):
            with st.expander(f"Excel Source {i} (Score: {source['score']:.3f})"):
                st.markdown(f"**Content:** {source['content'][:500]}...")
                st.markdown(f"**Metadata:** {source['metadata']}")
    
    # Document sources
    if sources.get("documents"):
        st.markdown('<div class="source-header">📄 Document Sources</div>', unsafe_allow_html=True)
        for i, source in enumerate(sources["documents"], 1):
            with st.expander(f"Document Source {i} (Score: {source['score']:.3f})"):
                st.markdown(f"**Content:** {source['content'][:500]}...")
                st.markdown(f"**Metadata:** {source['metadata']}")
    
    # Public corpus sources
    if sources.get("public_corpus"):
        st.markdown('<div class="source-header">🌐 Public Corpus Sources</div>', unsafe_allow_html=True)
        for i, source in enumerate(sources["public_corpus"], 1):
            with st.expander(f"Public Source {i} (Score: {source['score']:.3f})"):
                st.markdown(f"**Content:** {source['content'][:500]}...")
                st.markdown(f"**Metadata:** {source['metadata']}")

def display_grading_tab(grading):
    """Display grading tab content."""
    if not grading:
        st.info("No grading information available.")
        return
    
    if grading.get("error"):
        st.error(f"Grading error: {grading['error']}")
        return
    
    st.markdown("### 📊 Response Grading")
    
    # Overall score
    overall_score = grading.get("overall_score", 0)
    score_color = "green" if overall_score >= 7 else "orange" if overall_score >= 5 else "red"
    st.markdown(f'<div class="grading-box"><h3>Overall Score: <span style="color: {score_color}">{overall_score}/10</span></h3></div>', unsafe_allow_html=True)
    
    # Individual scores
    col1, col2, col3 = st.columns(3)
    
    with col1:
        accuracy = grading.get("accuracy_score", 0)
        st.markdown(f'<div class="metric-box"><strong>Accuracy</strong><br>{accuracy}/10</div>', unsafe_allow_html=True)
    
    with col2:
        completeness = grading.get("completeness_score", 0)
        st.markdown(f'<div class="metric-box"><strong>Completeness</strong><br>{completeness}/10</div>', unsafe_allow_html=True)
    
    with col3:
        relevance = grading.get("relevance_score", 0)
        st.markdown(f'<div class="metric-box"><strong>Relevance</strong><br>{relevance}/10</div>', unsafe_allow_html=True)
    
    # Feedback sections
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### ✅ Strengths")
        strengths = grading.get("strengths", [])
        if strengths:
            for strength in strengths:
                st.markdown(f"• {strength}")
        else:
            st.info("No strengths identified.")
        
        st.markdown("#### 💡 Suggestions")
        suggestions = grading.get("suggestions", [])
        if suggestions:
            for suggestion in suggestions:
                st.markdown(f"• {suggestion}")
        else:
            st.info("No suggestions provided.")
    
    with col2:
        st.markdown("#### ⚠️ Weaknesses")
        weaknesses = grading.get("weaknesses", [])
        if weaknesses:
            for weakness in weaknesses:
                st.markdown(f"• {weakness}")
        else:
            st.info("No weaknesses identified.")
        
        st.markdown("#### 📈 Source Utilization")
        source_util = grading.get("source_utilization", {})
        if source_util:
            st.markdown(f"• Excel sources: {source_util.get('excel_sources_used', 0)}")
            st.markdown(f"• Document sources: {source_util.get('document_sources_used', 0)}")
            st.markdown(f"• Public sources: {source_util.get('public_sources_used', 0)}")
            st.markdown(f"• Balance: {source_util.get('source_balance', 'N/A')}")
    
    # Detailed feedback
    st.markdown("#### 📝 Detailed Feedback")
    
    accuracy_feedback = grading.get("accuracy_feedback", "")
    if accuracy_feedback:
        st.markdown(f"**Accuracy:** {accuracy_feedback}")
    
    completeness_feedback = grading.get("completeness_feedback", "")
    if completeness_feedback:
        st.markdown(f"**Completeness:** {completeness_feedback}")
    
    relevance_feedback = grading.get("relevance_feedback", "")
    if relevance_feedback:
        st.markdown(f"**Relevance:** {relevance_feedback}")

def main():
    """Main Streamlit application."""
    # Header
    st.markdown('<div class="main-header">🔍 Multi-Source RAG System</div>', unsafe_allow_html=True)
    st.markdown("**Intelligent retrieval from Excel data, documents, and public corpus with response grading**")
    
    # Sidebar
    st.sidebar.markdown("## ⚙️ Configuration")
    
    # Display system summary
    display_system_summary()
    
    # Grading toggle
    enable_grading = st.sidebar.checkbox("Enable Response Grading", value=True)
    
    # Initialize button
    if st.sidebar.button("🔄 Initialize All Sources"):
        with st.spinner("Initializing all data sources..."):
            try:
                rag = get_rag_system()
                rag.initialize_all_sources()
                st.sidebar.success("All sources initialized successfully!")
            except Exception as e:
                st.sidebar.error(f"Error initializing sources: {e}")
    
    # Main chat interface
    st.markdown("## 💬 Chat Interface")
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask a question about your data..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("Retrieving from multiple sources and generating response..."):
                try:
                    rag = get_rag_system()
                    result = rag.query(prompt, enable_grading=enable_grading)
                    
                    # Display response
                    st.markdown(result["response"])
                    
                    # Add assistant message to chat history
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": result["response"]
                    })
                    
                    # Create tabs for detailed information
                    tab1, tab2, tab3 = st.tabs(["📚 Sources", "📊 Grading", "🔍 Raw Data"])
                    
                    with tab1:
                        display_sources_tab(result["sources"])
                    
                    with tab2:
                        display_grading_tab(result["grading"])
                    
                    with tab3:
                        st.json(result)
                    
                except Exception as e:
                    error_msg = f"Error processing query: {e}"
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": error_msg
                    })
    
    # Footer
    st.markdown("---")
    st.markdown("**Multi-Source RAG System** - Combines Excel data, documents, and public corpus with intelligent response grading")

if __name__ == "__main__":
    main()


