"""
AI Resume Assistant - Streamlit Application
Main application for querying resume documents using LangChain and OpenRouter
"""

import os
import sys
from pathlib import Path
from typing import Optional

import streamlit as st
from dotenv import load_dotenv

CHROMA_DB_PATH = os.environ.get("CHROMA_DB_PATH", "/tmp/chroma_db")

# LangChain imports (modern APIs - LangChain 1.3.14)
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

# Load environment variables
load_dotenv()

# ============================================================================
# Configuration
# ============================================================================

CHROMA_DB_PATH = "chroma_db"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
RETRIEVER_K = 5  # Number of chunks to retrieve


# ============================================================================
# Helper Functions
# ============================================================================

def validate_environment() -> tuple[Optional[str], Optional[str]]:
    """
    Validate that all required environment variables and files exist.
    
    Returns:
        (blocking_error, warning_message)
        blocking_error: stops the app if not None
        warning_message: shown to user if not None
    """
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key or api_key.strip() == "":
        return "❌ OPENROUTER_API_KEY not found in .env file", None
    
    if not Path(CHROMA_DB_PATH).exists():
        return None, f"⚠️ ChromaDB not found at '{CHROMA_DB_PATH}'. Please run build_database.py or upload a CV manually."
    
    return None, None


def initialize_retriever():
    """
    Initialize the ChromaDB retriever with HuggingFace embeddings.
    
    Returns:
        Retriever object for semantic search
        
    Raises:
        RuntimeError: If ChromaDB cannot be loaded
    """
    try:
        # Initialize embeddings
        embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"trust_remote_code": True}
        )
        
        # Load existing ChromaDB
        vector_store = Chroma(
            persist_directory=CHROMA_DB_PATH,
            embedding_function=embeddings
        )
        
        # Create retriever
        retriever = vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": RETRIEVER_K}
        )
        
        return retriever
    
    except Exception as e:
        raise RuntimeError(f"Failed to load ChromaDB: {str(e)}")


def initialize_llm():
    """
    Initialize the OpenRouter LLM using modern LangChain ChatOpenAI.
    
    Returns:
        ChatOpenAI language model instance
    """
    api_key = os.getenv("OPENROUTER_API_KEY")
    
    llm = ChatOpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
        model="openrouter/free",  # Free model on OpenRouter
        temperature=0.3,
        max_tokens=1000,
        timeout=120
    )
    
    return llm


def create_cv_evaluation_chain(retriever, llm):
    """
    Create a CV evaluation RAG chain with a resume-focused prompt.
    
    Args:
        retriever: ChromaDB retriever for uploaded CV
        llm: Language model instance
        
    Returns:
        RAG chain for CV evaluation
    """
    system_prompt = """You are an expert resume reviewer and career coach. 
    Your task is to evaluate the uploaded CV against resume best practices and industry standards.

    Use ONLY the provided CV context to evaluate. Do not make assumptions beyond the text.

    Provide structured feedback including:
    - Overall impression
    - Strengths
    - Weaknesses / areas for improvement
    - Specific actionable recommendations
    
    Be professional, constructive, and detailed. Use bullet points for clarity."""
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", """Uploaded CV Context:
    {context}

    User Request / Question: {input}

    Provide a thorough evaluation based on the uploaded CV above.""")
    ])
    
    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)
    
    rag_chain = (
        {
            "context": retriever | format_docs,
            "input": RunnablePassthrough()
        }
        | prompt
        | llm
        | StrOutputParser()
    )
    
    return rag_chain


def create_rag_chain(retriever, llm):
    """
    Create a Retrieval-Augmented Generation (RAG) chain using modern LangChain runnables.
    
    Args:
        retriever: ChromaDB retriever
        llm: Language model instance
        
    Returns:
        RAG chain ready for querying
    """
    system_prompt = """You are an expert resume assistant. Your role is to help users understand 
resume content, provide insights, and answer questions about resume best practices.

Use the provided resume context to answer questions accurately. If the context doesn't contain 
relevant information, clearly state that and provide general guidance based on resume best practices.

Be professional, concise, and helpful. Format your responses clearly with bullet points when appropriate."""
    
    # Create the prompt template
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", """Context from resumes:
{context}

User Question: {input}

Please provide a helpful and detailed answer based on the resume context provided.""")
    ])
    
    # Build the RAG chain using runnables
    
    def format_docs(docs):
        """Format retrieved documents into a context string."""
        return "\n\n".join(doc.page_content for doc in docs)
    
    # Create the chain
    rag_chain = (
        {
            "context": retriever | format_docs,
            "input": RunnablePassthrough()
        }
        | prompt
        | llm
        | StrOutputParser()
    )
    
    return rag_chain


# ============================================================================
# Page Configuration
# ============================================================================

st.set_page_config(
    page_title="AI Resume Assistant",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .main-header h1 {
        margin: 0;
        font-size: 2.5rem;
    }
    .stats-box {
        background: #f0f2f6;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    .error-box {
        background: #ffe5e5;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #ff6b6b;
    }
    </style>
    """, unsafe_allow_html=True)

# ============================================================================
# Sidebar Configuration
# ============================================================================

with st.sidebar:
    st.title("📚 Settings")
    
    st.markdown("---")
    
    # Display app info
    st.subheader("About")
    st.info("""
    **AI Resume Assistant** uses advanced AI to help you:
    - Understand resume content
    - Get resume feedback
    - Learn best practices
    - Optimize your resume
    """)
    
    st.markdown("---")
    
    # Configuration options
    st.subheader("Configuration")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
    
    with col2:
        if st.button("🔄 Reset", use_container_width=True):
            st.session_state.clear()
            st.rerun()
    
    st.markdown("---")
    
    # Display retrieval settings
    st.subheader("Retrieval Settings")
    st.caption(f"📊 Retrieving {RETRIEVER_K} most relevant chunks")
    st.caption(f"🤖 Model: Sentence Transformers")
    
    st.markdown("---")
    
    # Display API info
    st.subheader("API Status")
    api_key = os.getenv("OPENROUTER_API_KEY")
    if api_key:
        st.success("✅ OpenRouter API Key loaded")
    else:
        st.error("❌ OpenRouter API Key missing")
    
    if Path(CHROMA_DB_PATH).exists():
        st.success("✅ ChromaDB loaded")
    else:
        st.error("❌ ChromaDB not found")
    
    st.markdown("---")
    
    # CV Upload and Evaluation
    st.subheader("📤 Upload CV for Evaluation")
    uploaded_file = st.file_uploader("Upload a PDF resume to evaluate", type=["pdf"])
    
    if uploaded_file is not None:
        with st.spinner("Reading and indexing your CV..."):
            try:
                pdf_reader = PdfReader(uploaded_file)
                text = ""
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                
                if text.strip():
                    text_splitter = RecursiveCharacterTextSplitter(
                        chunk_size=500,
                        chunk_overlap=100
                    )
                    chunks = text_splitter.split_text(text)
                    
                    documents = [Document(page_content=chunk) for chunk in chunks]
                    
                    embeddings = HuggingFaceEmbeddings(
                        model_name=EMBEDDING_MODEL,
                        model_kwargs={"trust_remote_code": True}
                    )
                    
                    uploaded_vector_store = Chroma.from_documents(
                        documents=documents,
                        embedding=embeddings
                    )
                    
                    uploaded_retriever = uploaded_vector_store.as_retriever(
                        search_type="similarity",
                        search_kwargs={"k": RETRIEVER_K}
                    )
                    
                    st.session_state.uploaded_cv_retriever = uploaded_retriever
                    st.session_state.uploaded_cv_name = uploaded_file.name
                    st.success(f"✅ CV evaluated: {uploaded_file.name}")
                else:
                    st.error("❌ Could not extract text from the uploaded PDF")
            except Exception as e:
                st.error(f"❌ Error processing CV: {str(e)}")
    
    if "uploaded_cv_retriever" in st.session_state:
        st.caption(f"📄 Active evaluation: {st.session_state.uploaded_cv_name}")
        if st.button("🧐 Auto-Evaluate CV", use_container_width=True, type="primary"):
            with st.spinner("🤔 Evaluating your CV..."):
                try:
                    cv_chain = create_cv_evaluation_chain(
                        st.session_state.uploaded_cv_retriever,
                        st.session_state.llm
                    )
                    evaluation = cv_chain.invoke(
                        "Please evaluate this CV comprehensively: overall impression, strengths, weaknesses, and actionable recommendations."
                    )
                    st.session_state.messages.append({
                        "role": "user",
                        "content": "Auto-evaluate uploaded CV"
                    })
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": evaluation
                    })
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Error evaluating CV: {str(e)}")
        
        if st.button("Clear Uploaded CV", use_container_width=True):
            del st.session_state.uploaded_cv_retriever
            if "uploaded_cv_name" in st.session_state:
                del st.session_state.uploaded_cv_name
            st.rerun()


# ============================================================================
# Main Application
# ============================================================================

# Header
st.markdown("""
    <div class="main-header">
        <h1>📄 AI Resume Assistant</h1>
        <p>Ask questions about resumes and get intelligent, context-aware answers</p>
    </div>
    """, unsafe_allow_html=True)

st.info("✅ App.py is loading correctly - validating environment...")

# Validate environment
blocking_error, warning_msg = validate_environment()

if blocking_error:
    st.error(blocking_error)
    st.stop()

if warning_msg:
    st.warning(warning_msg)

# Initialize session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

if "retriever" not in st.session_state:
    if Path(CHROMA_DB_PATH).exists():
        with st.spinner("⏳ Loading ChromaDB..."):
            try:
                st.session_state.retriever = initialize_retriever()
                st.session_state.llm = initialize_llm()
                st.session_state.rag_chain = create_rag_chain(
                    st.session_state.retriever,
                    st.session_state.llm
                )
            except Exception as e:
                st.error(f"❌ Failed to initialize: {str(e)}")
                st.stop()
    else:
        st.session_state.retriever = None
        st.session_state.llm = initialize_llm()
        st.session_state.rag_chain = None

# Display chat history
mode = "📄 General Resume Assistant"
if "uploaded_cv_retriever" in st.session_state:
    mode = f"🔎 CV Evaluation: {st.session_state.uploaded_cv_name}"

st.subheader(f"💬 Conversation — {mode}")

chat_container = st.container(height=400, border=True)

for message in st.session_state.messages:
    if message["role"] == "user":
        chat_container.chat_message("user").write(message["content"])
    else:
        chat_container.chat_message("assistant").write(message["content"])

# Input section
st.markdown("---")

col1, col2 = st.columns([1, 0.15])

with col1:
    user_question = st.text_input(
        "Ask a question about resumes:",
        placeholder="e.g., What are the key sections in a good resume?",
        label_visibility="collapsed"
    )

with col2:
    ask_button = st.button("🚀 Ask", use_container_width=True, type="primary")

# Process user input
if ask_button:
    if not user_question or user_question.strip() == "":
        st.warning("⚠️ Please enter a question first")
    else:
        # Add user message to history
        st.session_state.messages.append({
            "role": "user",
            "content": user_question
        })
        
        # Generate response
        with st.spinner("🤔 Thinking..."):
            try:
                if "uploaded_cv_retriever" in st.session_state:
                    cv_chain = create_cv_evaluation_chain(
                        st.session_state.uploaded_cv_retriever,
                        st.session_state.llm
                    )
                    answer = cv_chain.invoke(user_question)
                elif st.session_state.get("rag_chain") is not None:
                    answer = st.session_state.rag_chain.invoke(user_question)
                else:
                    answer = "I don't have access to any resume documents yet. Please upload a CV in the sidebar, or run build_database.py to index the local docs."
                
                # Add assistant message to history
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })
                
                st.rerun()
            
            except Exception as e:
                st.error(f"❌ Error generating response: {str(e)}")

# Display helpful footer
st.markdown("---")

col1, col2, col3 = st.columns(3)

with col1:
    st.caption("💡 Tip: Ask specific questions for better results")

with col2:
    st.caption("📖 Use context from your resume documents")

with col3:
    st.caption("🔍 System retrieves most relevant sections")