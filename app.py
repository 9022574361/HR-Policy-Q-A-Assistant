import streamlit as st
import sys
import os
from datetime import datetime


# ============================================================
# ADD SRC DIRECTORY TO PYTHON PATH
# ============================================================

SRC_PATH = os.path.join(
    os.path.dirname(__file__),
    "src"
)

if SRC_PATH not in sys.path:
    sys.path.append(SRC_PATH)


# ============================================================
# IMPORT AGENT
# ============================================================

from agent import (
    answer,
    get_llm,
    load_vector_store
)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="HR Policy Q&A Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CUSTOM CSS — THEME, TYPOGRAPHY, COMPONENTS
# ============================================================

CUSTOM_CSS = """
<style>

/* ---------- Global font & background ---------- */
html, body, [class*="css"]  {
    font-family: 'Segoe UI', 'Inter', sans-serif;
}

.stApp {
    background: linear-gradient(180deg, #f7f9fc 0%, #eef1f8 100%);
}

/* ---------- Hide default Streamlit chrome ---------- */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* ---------- Hero header ---------- */
.hero-container {
    background: linear-gradient(135deg, #4b6cb7 0%, #182848 100%);
    padding: 2.5rem 2rem;
    border-radius: 18px;
    margin-bottom: 1.8rem;
    box-shadow: 0 10px 30px rgba(24, 40, 72, 0.25);
    text-align: center;
}

.hero-title {
    color: #ffffff;
    font-size: 2.4rem;
    font-weight: 800;
    margin-bottom: 0.3rem;
}

.hero-subtitle {
    color: #d7e0f7;
    font-size: 1.05rem;
    font-weight: 400;
}

.hero-badge {
    display: inline-block;
    background: rgba(255, 255, 255, 0.15);
    color: #ffffff;
    padding: 0.25rem 0.9rem;
    border-radius: 999px;
    font-size: 0.8rem;
    margin-top: 0.8rem;
    letter-spacing: 0.5px;
    border: 1px solid rgba(255,255,255,0.3);
}

/* ---------- Feature cards ---------- */
.feature-card {
    background: #ffffff;
    border-radius: 14px;
    padding: 1.1rem 1rem;
    text-align: center;
    box-shadow: 0 4px 14px rgba(0,0,0,0.06);
    border: 1px solid #eef0f6;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
    height: 100%;
}

.feature-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 22px rgba(75, 108, 183, 0.18);
}

.feature-icon {
    font-size: 1.8rem;
    margin-bottom: 0.4rem;
}

.feature-title {
    font-weight: 600;
    color: #182848;
    font-size: 0.95rem;
}

/* ---------- Input section ---------- */
.input-label {
    font-size: 1.05rem;
    font-weight: 600;
    color: #182848;
    margin-bottom: 0.4rem;
}

div[data-testid="stTextInput"] input {
    border-radius: 12px !important;
    border: 2px solid #dbe2f5 !important;
    padding: 0.75rem 1rem !important;
    font-size: 1rem !important;
    background-color: #ffffff !important;
}

div[data-testid="stTextInput"] input:focus {
    border-color: #4b6cb7 !important;
    box-shadow: 0 0 0 3px rgba(75, 108, 183, 0.15) !important;
}

/* ---------- Buttons ---------- */
.stButton > button {
    background: linear-gradient(135deg, #4b6cb7 0%, #182848 100%);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 0.55rem 1.3rem;
    font-weight: 600;
    transition: opacity 0.15s ease;
}

.stButton > button:hover {
    opacity: 0.88;
    color: white;
}

/* ---------- Example chip buttons ---------- */
.stButton.example-chip > button {
    background: #eef1f8;
    color: #182848;
    font-weight: 500;
    border: 1px solid #dbe2f5;
}

/* ---------- Answer card ---------- */
.answer-card {
    background: #ffffff;
    border-left: 5px solid #4b6cb7;
    border-radius: 12px;
    padding: 1.3rem 1.5rem;
    margin-top: 1rem;
    box-shadow: 0 4px 16px rgba(0,0,0,0.06);
    animation: fadeIn 0.4s ease-in;
}

.answer-header {
    font-weight: 700;
    color: #182848;
    font-size: 1.05rem;
    margin-bottom: 0.6rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

.answer-timestamp {
    font-size: 0.75rem;
    color: #9aa4bd;
    margin-top: 0.8rem;
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(6px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* ---------- History item ---------- */
.history-item {
    background: #ffffff;
    border-radius: 10px;
    padding: 0.7rem 1rem;
    margin-bottom: 0.6rem;
    border: 1px solid #eef0f6;
    font-size: 0.85rem;
}

.history-q {
    font-weight: 600;
    color: #182848;
}

.history-a {
    color: #5b6377;
    margin-top: 0.2rem;
}

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {
    background: #182848;
}

section[data-testid="stSidebar"] * {
    color: #e8ecf7 !important;
}

section[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.15);
}

/* ---------- Footer ---------- */
.custom-footer {
    text-align: center;
    color: #9aa4bd;
    font-size: 0.85rem;
    margin-top: 2rem;
    padding-top: 1rem;
    border-top: 1px solid #dbe2f5;
}

</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ============================================================
# SESSION STATE
# ============================================================

if "history" not in st.session_state:
    st.session_state.history = []

if "query_input" not in st.session_state:
    st.session_state.query_input = ""


def set_query(text):
    st.session_state.query_input = text


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:
    st.markdown("### 🤖 HR Assistant")
    st.markdown("A RAG + SQL Agent that answers questions about company policies and employee data.")
    st.divider()

    st.markdown("#### 📌 Try asking about")
    st.markdown(
        "- Leave balances\n"
        "- Reimbursement policy\n"
        "- Work-from-home rules\n"
        "- Employee records\n"
        "- Company holidays"
    )

    st.divider()
    st.markdown("#### 🕓 Recent Questions")

    if st.session_state.history:
        for item in reversed(st.session_state.history[-5:]):
            st.markdown(f"- {item['question'][:40]}{'...' if len(item['question']) > 40 else ''}")
    else:
        st.caption("No questions asked yet.")

    st.divider()
    if st.button("🗑️ Clear History", use_container_width=True):
        st.session_state.history = []
        st.rerun()

    st.caption("Built with Streamlit • RAG + SQL Agent")


# ============================================================
# HERO HEADER
# ============================================================

st.markdown(
    """
    <div class="hero-container">
        <div class="hero-title">🤖 HR Policy Q&A Assistant</div>
        <div class="hero-subtitle">Ask anything about policies, leave, reimbursements &amp; employee records</div>
        <div class="hero-badge">⚡ RAG + SQL Agent</div>
    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# FEATURE CARDS
# ============================================================

features = [
    ("🏢", "Company Policies"),
    ("🏠", "Work-From-Home"),
    ("💰", "Reimbursements"),
    ("👨‍💼", "Employee Records"),
    ("🌴", "Leave Information"),
]

cols = st.columns(len(features))

for col, (icon, label) in zip(cols, features):
    with col:
        st.markdown(
            f"""
            <div class="feature-card">
                <div class="feature-icon">{icon}</div>
                <div class="feature-title">{label}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

st.write("")


# ============================================================
# LOAD MODEL AND VECTOR STORE
# ============================================================

@st.cache_resource
def load_resources():
    llm = get_llm()
    vector_store = load_vector_store()
    return llm, vector_store


with st.spinner("🔧 Warming up the assistant..."):
    llm, vs = load_resources()


# ============================================================
# EXAMPLE QUESTION CHIPS
# ============================================================

st.markdown('<div class="input-label">💬 Ask a question</div>', unsafe_allow_html=True)

example_questions = [
    "Which employee has the highest number of remaining leaves?",
    "What is the work-from-home policy?",
    "How do I claim a travel reimbursement?",
]

chip_cols = st.columns(len(example_questions))
for col, ex in zip(chip_cols, example_questions):
    with col:
        st.button(ex, key=f"chip_{ex}", on_click=set_query, args=(ex,), use_container_width=True)


# ============================================================
# USER INPUT
# ============================================================

query = st.text_input(
    "Ask a question:",
    value=st.session_state.query_input,
    placeholder="Example: Which employee has the highest number of remaining leaves?",
    label_visibility="collapsed",
    key="main_query_box"
)

ask_col, _ = st.columns([1, 4])
with ask_col:
    submit = st.button("🔍 Ask", use_container_width=True)


# ============================================================
# PROCESS QUESTION
# ============================================================

if (query and submit) or (query and query != st.session_state.get("last_processed", "")):

    if submit or query != st.session_state.get("last_processed", ""):

        with st.spinner("🤔 Thinking..."):

            try:

                response = answer(
                    query,
                    llm,
                    vs
                )

                st.markdown(
                    f"""
                    <div class="answer-card">
                        <div class="answer-header">✅ Answer</div>
                        <div>{response}</div>
                        <div class="answer-timestamp">Answered at {datetime.now().strftime('%I:%M %p')}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                st.session_state.history.append({
                    "question": query,
                    "answer": response
                })
                st.session_state.last_processed = query

            except Exception as e:

                st.error(f"⚠️ Something went wrong: {str(e)}")


# ============================================================
# CONVERSATION HISTORY
# ============================================================

if st.session_state.history:
    with st.expander("📜 View conversation history", expanded=False):
        for item in reversed(st.session_state.history):
            st.markdown(
                f"""
                <div class="history-item">
                    <div class="history-q">Q: {item['question']}</div>
                    <div class="history-a">A: {item['answer']}</div>
                </div>
                """,
                unsafe_allow_html=True
            )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    '<div class="custom-footer">HR Policy Q&A Assistant • RAG + SQL Agent • Powered by Streamlit</div>',
    unsafe_allow_html=True
)