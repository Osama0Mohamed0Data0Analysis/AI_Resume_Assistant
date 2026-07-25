# 📄 AI Resume Assistant

A modern, production-ready AI-powered application that helps users understand and optimize their resumes using advanced retrieval-augmented generation (RAG) powered by LangChain, ChromaDB, and OpenRouter.

## ✨ Features

- **Smart Resume Analysis**: Upload and analyze multiple resume PDFs
- **Intelligent Retrieval**: Uses semantic search to find relevant resume sections
- **AI-Powered Responses**: Leverages GPT-4 Turbo via OpenRouter for intelligent answers
- **Conversation History**: Maintains context across multiple questions
- **Modern UI**: Clean, intuitive Streamlit interface with professional styling
- **Error Handling**: Graceful error messages for missing configuration or database
- **API Integration**: Direct integration with OpenRouter (free tier supported)
- **Production-Ready**: Uses modern LangChain APIs with no deprecated code

## 🏗️ Architecture

### Components

1. **Document Processing** (`build_database.py`)
   - Loads PDF documents from `docs/` folder
   - Uses PyPDF for text extraction
   - Splits documents into semantic chunks
   - Creates vector embeddings with Sentence Transformers

2. **Vector Database** (ChromaDB)
   - Stores document embeddings
   - Enables semantic similarity search
   - Persisted locally in `chroma_db/` directory

3. **LLM Integration** (OpenRouter)
   - Uses GPT-4 Turbo for intelligent responses
   - Supports multiple models via OpenRouter
   - Temperature-controlled output (0.7)
   - 2000 token max response length

4. **Streamlit Application** (`app.py`)
   - Modern chat interface
   - Real-time message display
   - Sidebar configuration options
   - Session state management

### Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| **Framework** | Streamlit | 1.60.0 |
| **Vector DB** | ChromaDB | 1.5.9 |
| **LLM Framework** | LangChain | 1.3.14 |
| **Embeddings** | Sentence Transformers | 5.6.1 |
| **API Client** | OpenAI Python SDK | 2.48.0 |
| **PDF Processing** | PyPDF | 6.14.2 |
| **Environment** | Python-dotenv | 1.2.2 |

## 📋 Requirements

- Python 3.9+
- OpenRouter API Key (free or paid)
- 2GB RAM minimum
- Internet connection for LLM API calls

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/AI_Resume_Assistant.git
cd AI_Resume_Assistant
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

Create a `.env` file in the project root:

```env
OPENROUTER_API_KEY=sk-or-v1-your-api-key-here
```

**How to get an OpenRouter API Key:**
1. Visit [https://openrouter.ai](https://openrouter.ai)
2. Sign up for a free account
3. Go to the API Keys section
4. Create a new API key
5. Copy and paste it into your `.env` file

### 5. Prepare Resume Documents

Place your resume PDF files in the `docs/` folder:

```
AI_Resume_Assistant/
├── docs/
│   ├── resume_1.pdf
│   ├── resume_2.pdf
│   └── ...
├── app.py
├── build_database.py
└── ...
```

### 6. Build the Vector Database

```bash
python build_database.py
```

This will:
- Read all PDFs from `docs/`
- Extract text and split into chunks
- Generate embeddings using Sentence Transformers
- Create `chroma_db/` with persisted vectors

Expected output:
```
Step 1
Step 2
...
Step 9
Loaded N pages
Database Created Successfully!
```

### 7. Run the Application

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

## 💻 Usage

### Starting the Application

1. Ensure your virtual environment is activated
2. Run: `streamlit run app.py`
3. The Streamlit app opens automatically in your browser

### Asking Questions

1. Type your question in the input box
2. Click "🚀 Ask" or press Enter
3. Wait for the AI to retrieve relevant context and generate a response
4. View the response in the conversation history

### Example Questions

- "What are the key sections in a good resume?"
- "How should I format my work experience?"
- "What skills should I highlight?"
- "How do I make my resume ATS-friendly?"
- "What is the best resume length?"

### Managing Conversation

- **Clear Chat**: Removes all messages but keeps the connection
- **Reset**: Clears all session state

## 📁 Project Structure

```
AI_Resume_Assistant/
├── app.py                           # Main Streamlit application
├── build_database.py                # Database builder script
├── requirements.txt                 # Python dependencies
├── .env                             # Environment variables (not in git)
├── .gitignore                       # Git ignore file
├── README.md                        # This file
├── docs/                            # Resume PDF files
│   ├── resume_1.pdf
│   ├── resume_2.pdf
│   └── ...
├── chroma_db/                       # Vector database (auto-generated)
│   ├── chroma.sqlite3
│   └── ...
└── [other-processing-files].py      # Utility files (empty templates)
```

## 🔧 Configuration

### Customization

Edit `app.py` to customize:

```python
# Number of chunks to retrieve
RETRIEVER_K = 5

# Embedding model
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# ChromaDB location
CHROMA_DB_PATH = "chroma_db"

# LLM model (in initialize_llm function)
model="openai/gpt-4-turbo"

# Temperature (0.0 = deterministic, 1.0 = creative)
temperature=0.7
```

### System Prompt

Modify the system prompt in `create_rag_chain()` function to change AI behavior:

```python
system_prompt = """Your custom system prompt here..."""
```

## 🌐 Deployment

### Streamlit Cloud

1. Push your repository to GitHub (without `.env` and `chroma_db/`)
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click "New app"
4. Select your repository and `app.py`
5. Add secrets in the Streamlit Cloud console:
   - Key: `OPENROUTER_API_KEY`
   - Value: Your OpenRouter API key
6. Click "Deploy"

**Note**: The vector database will need to be built on the cloud instance. You can:
- Pre-build locally and upload to cloud storage
- Run `build_database.py` in a setup script
- Store pre-computed embeddings

### Docker Deployment

Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py"]
```

Build and run:

```bash
docker build -t ai-resume-assistant .
docker run -p 8501:8501 -e OPENROUTER_API_KEY=your-key ai-resume-assistant
```

## 📊 Performance Considerations

- **Embedding Model**: Uses `sentence-transformers/all-MiniLM-L6-v2` (22M parameters)
- **Retrieval**: Top 5 chunks by similarity
- **LLM**: GPT-4 Turbo with 2000 token limit
- **Typical Response Time**: 2-5 seconds

## 🐛 Troubleshooting

### Issue: "ChromaDB not found"
**Solution**: Run `python build_database.py` first

### Issue: "OPENROUTER_API_KEY not found"
**Solution**: 
1. Create `.env` file in project root
2. Add `OPENROUTER_API_KEY=your-key`
3. Restart the app

### Issue: Empty responses
**Possible causes**:
- Insufficient resume content in database
- API rate limiting
- Network issues

**Solution**: Check:
1. PDF files are in `docs/` folder
2. `build_database.py` ran successfully
3. API key is valid and has credits
4. Network connection is stable

### Issue: Slow responses
**Solutions**:
- Check internet connection
- Verify API credits on OpenRouter
- Reduce `RETRIEVER_K` value
- Use a faster embedding model

### Issue: Memory errors
**Solutions**:
- Reduce document chunk size in `build_database.py`
- Process fewer PDFs
- Use a lighter embedding model

## 🔐 Security

- Never commit `.env` file
- Never share API keys
- Use `.gitignore` to protect sensitive files
- For production: Use environment variables instead of `.env`
- Validate user input
- Implement rate limiting for production deployments

## 📜 Modern LangChain APIs Used

This project uses the latest LangChain 1.3.14 APIs:

- `ChatOpenAI` (v1 API, not `OpenAI`)
- `ChatPromptTemplate.from_messages()` (modern syntax)
- `create_retrieval_chain()` (latest RAG pattern)
- `create_stuff_documents_chain()` (modern document combining)
- `langchain_core` imports (official split)
- `langchain_community` for integrations
- No deprecated `LLMChain` or old prompt syntax

## 🚀 Advanced Features (Roadmap)

- [ ] Multi-document retrieval comparison
- [ ] Resume scoring system
- [ ] Export generated feedback as PDF
- [ ] Custom RAG parameters UI
- [ ] Support for additional document formats
- [ ] Resume templates library
- [ ] Batch processing for multiple users
- [ ] Analytics dashboard
- [ ] Fine-tuned models for specific industries

## 📚 Learning Resources

- [LangChain Documentation](https://python.langchain.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [ChromaDB Guide](https://docs.trychroma.com/)
- [OpenRouter API](https://openrouter.ai/docs)
- [RAG Patterns](https://python.langchain.com/docs/modules/data_connection/retrieval_augmented_generation/)

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 💬 Support

For issues, questions, or suggestions:

1. Check existing GitHub Issues
2. Create a new Issue with:
   - Clear title and description
   - Steps to reproduce
   - Python version
   - Error messages/logs
3. Provide environment details

## 🙏 Acknowledgments

- LangChain team for the modern framework
- Streamlit for the amazing UI library
- OpenRouter for LLM API access
- ChromaDB for vector storage
- Hugging Face for embedding models

---

**Made with ❤️ for resume optimization** | [⬆ back to top](#-ai-resume-assistant)
