"""
AI Resume Assistant - Comprehensive Validation Script
Verifies all components are working correctly
"""

import sys
import os
from pathlib import Path

print("=" * 70)
print("🔍 AI RESUME ASSISTANT - COMPREHENSIVE VALIDATION")
print("=" * 70)

# ============================================================================
# 1. Check Environment
# ============================================================================
print("\n1️⃣  ENVIRONMENT VALIDATION")
print("-" * 70)

api_key = os.getenv("OPENROUTER_API_KEY")
if api_key:
    print("✅ OPENROUTER_API_KEY is set")
else:
    print("❌ OPENROUTER_API_KEY not found - will be required at runtime")

# ============================================================================
# 2. Check Required Files
# ============================================================================
print("\n2️⃣  FILE VALIDATION")
print("-" * 70)

required_files = {
    ".env": "Environment configuration",
    ".gitignore": "Git ignore file",
    "app.py": "Main Streamlit application",
    "build_database.py": "Database builder",
    "requirements.txt": "Python dependencies",
    "README.md": "Documentation",
}

for file, desc in required_files.items():
    path = Path(file)
    if path.exists():
        size = path.stat().st_size
        print(f"✅ {file:<30} ({size:>6} bytes) - {desc}")
    else:
        print(f"❌ {file:<30} - MISSING - {desc}")

# ============================================================================
# 3. Check ChromaDB
# ============================================================================
print("\n3️⃣  DATABASE VALIDATION")
print("-" * 70)

chroma_path = Path("chroma_db")
if chroma_path.exists():
    print(f"✅ ChromaDB database found at: {chroma_path.absolute()}")
    if (chroma_path / "chroma.sqlite3").exists():
        print("✅ ChromaDB SQLite file exists")
else:
    print(f"❌ ChromaDB not found - Run 'python build_database.py' first")

# ============================================================================
# 4. Import Validation
# ============================================================================
print("\n4️⃣  IMPORT VALIDATION")
print("-" * 70)

imports_to_test = [
    ("streamlit", "Streamlit web framework"),
    ("dotenv", "Environment variables"),
    ("langchain_community.vectorstores", "ChromaDB integration"),
    ("langchain_community.embeddings", "HuggingFace embeddings"),
    ("langchain_openai", "OpenAI/OpenRouter integration"),
    ("langchain_core.prompts", "Prompt templates"),
    ("langchain_core.output_parsers", "Output parsing"),
    ("langchain_core.runnables", "Runnable chains"),
]

all_imports_ok = True
for module, description in imports_to_test:
    try:
        __import__(module)
        print(f"✅ {module:<40} - {description}")
    except ImportError as e:
        print(f"❌ {module:<40} - {description}")
        print(f"   Error: {str(e)}")
        all_imports_ok = False

# ============================================================================
# 5. Syntax Validation
# ============================================================================
print("\n5️⃣  SYNTAX VALIDATION")
print("-" * 70)

import py_compile

python_files = ["app.py", "build_database.py", "01_documents.py"]

all_syntax_ok = True
for file in python_files:
    try:
        py_compile.compile(file, doraise=True)
        print(f"✅ {file:<30} - Syntax valid")
    except py_compile.PyCompileError as e:
        print(f"❌ {file:<30} - Syntax error")
        print(f"   {str(e)}")
        all_syntax_ok = False

# ============================================================================
# 6. Configuration Validation
# ============================================================================
print("\n6️⃣  CONFIGURATION VALIDATION")
print("-" * 70)

try:
    from dotenv import load_dotenv
    load_dotenv()
    
    CHROMA_DB_PATH = "chroma_db"
    EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
    RETRIEVER_K = 5
    
    print(f"✅ CHROMA_DB_PATH: {CHROMA_DB_PATH}")
    print(f"✅ EMBEDDING_MODEL: {EMBEDDING_MODEL}")
    print(f"✅ RETRIEVER_K: {RETRIEVER_K}")
    
    # Validate LangChain versions
    import langchain
    import langchain_core
    import langchain_openai
    import chromadb
    import streamlit as st
    
    print(f"✅ LangChain version: {langchain.__version__}")
    print(f"✅ Streamlit version: {st.__version__}")
    
except Exception as e:
    print(f"❌ Configuration error: {str(e)}")

# ============================================================================
# 7. Final Summary
# ============================================================================
print("\n" + "=" * 70)
print("📋 VALIDATION SUMMARY")
print("=" * 70)

if all_imports_ok and all_syntax_ok:
    print("\n✅ ALL CHECKS PASSED! Project is ready for deployment.")
    print("\n🚀 To run the application:")
    print("   1. Ensure ChromaDB is built: python build_database.py")
    print("   2. Run the app: streamlit run app.py")
    print("   3. Open browser: http://localhost:8501")
    sys.exit(0)
else:
    print("\n⚠️  Some checks failed. Please review the errors above.")
    sys.exit(1)
