import os
from dotenv import load_dotenv
load_dotenv()
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.prompts import PromptTemplate

INDEX_DIR = os.path.join(os.path.dirname(__file__), "..", "faiss_index")
USE_GROQ = os.getenv("GROQ_API_KEY") is not None
USE_OPENAI = os.getenv("OPENAI_API_KEY") is not None

RAG_PROMPT = PromptTemplate(
    input_variables=["context", "question"],
    template="""You are a helpful HR assistant. Answer using ONLY the context below.
If not found, say "I don't have that information."

Context:
{context}

Question: {question}

Answer:"""
)

def load_vector_store():
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    return FAISS.load_local(INDEX_DIR, embeddings, allow_dangerous_deserialization=True)

def get_llm():
    if USE_GROQ:
        from langchain_groq import ChatGroq
        return ChatGroq(model="openai/gpt-oss-20b", temperature=0)
    elif USE_OPENAI:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model="gpt-4o-mini", temperature=0)
    else:
        from langchain_huggingface import HuggingFacePipeline
        from transformers import pipeline
        pipe = pipeline("text2text-generation", model="google/flan-t5-base", max_new_tokens=256)
        return HuggingFacePipeline(pipeline=pipe)

def retrieve_context(query, vector_store, k=3):
    results = vector_store.similarity_search(query, k=k)
    context = "\n\n".join([doc.page_content for doc in results])
    return context, results

def answer_question(query, vector_store, llm):
    context, sources = retrieve_context(query, vector_store)
    prompt = RAG_PROMPT.format(context=context, question=query)
    response = llm.invoke(prompt)
    answer = response.content if hasattr(response, "content") else response
    return answer, sources