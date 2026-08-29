"""
RAG Ingestion Pipeline
----------------------
Loads documents, splits into chunks, embeds them, and stores in a FAISS vector store.

Why chunking matters: LLMs have limited context windows and retrieval works better
on focused chunks (not entire documents). We use overlapping chunks so context
isn't lost at chunk boundaries.
"""

import os
from langchain_community.document_loaders import TextLoader, PyPDFLoader
try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
except ImportError:
    from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
INDEX_DIR = os.path.join(os.path.dirname(__file__), "..", "faiss_index")


def load_documents(data_dir=DATA_DIR):
    """Load all .txt and .pdf files from the data directory."""
    docs = []
    for fname in os.listdir(data_dir):
        path = os.path.join(data_dir, fname)
        if fname.endswith(".txt"):
            loader = TextLoader(path)
            docs.extend(loader.load())
        elif fname.endswith(".pdf"):
            loader = PyPDFLoader(path)
            docs.extend(loader.load())
    print(f"Loaded {len(docs)} raw document(s) from {data_dir}")
    return docs


def split_documents(docs, chunk_size=500, chunk_overlap=100):
    """
    Split documents into overlapping chunks.
    chunk_size=500 chars is a reasonable default for policy/FAQ style text.
    chunk_overlap=100 ensures sentences split across chunks aren't lost.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    chunks = splitter.split_documents(docs)
    print(f"Split into {len(chunks)} chunks")
    return chunks


def build_vector_store(chunks, save_path=INDEX_DIR):
    """
    Embed chunks using a free, local sentence-transformer model
    (no API key needed) and store in a FAISS index on disk.
    """
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
    vector_store = FAISS.from_documents(chunks, embeddings)
    vector_store.save_local(save_path)
    print(f"Vector store saved to {save_path}")
    return vector_store


if __name__ == "__main__":
    docs = load_documents()
    chunks = split_documents(docs)
    build_vector_store(chunks)
