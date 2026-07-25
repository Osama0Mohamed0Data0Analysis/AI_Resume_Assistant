print("Step 1")

from langchain_community.document_loaders import PyPDFDirectoryLoader
print("Step 2")

from langchain_text_splitters import RecursiveCharacterTextSplitter
print("Step 3")

from langchain_community.embeddings import HuggingFaceEmbeddings
print("Step 4")

from langchain_community.vectorstores import Chroma
print("Step 5")

loader = PyPDFDirectoryLoader("docs")
print("Step 6")

documents = loader.load()
print(f"Loaded {len(documents)} pages")

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)

print("Step 7")

chunks = text_splitter.split_documents(documents)

print("Step 8")

embedding = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

print("Step 9")

db = Chroma.from_documents(
    documents=chunks,
    embedding=embedding,
    persist_directory="chroma_db"
)

print("Database Created Successfully!")