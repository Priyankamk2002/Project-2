"""
Career Advisor Chatbot — Main Streamlit UI
==========================================
Domain: Career Advisory
API: Google Gemini GenAI
Architecture: Modular (UI ↔ Backend ↔ Prompt ↔ API)
"""

import streamlit as st
import time
from modules.gemini_client import GeminiClient
from modules.session_manager import SessionManager
from modules.logger import get_logger
from config import AppConfig

logger = get_logger(__name__)

# ── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CareerCompass AI",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Load CSS ───────────────────────────────────────────────────────────────────
with open("assets/styles.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ── Initialize ─────────────────────────────────────────────────────────────────
config = AppConfig()

@st.cache_resource
def get_client():
    return GeminiClient(api_key=config.GEMINI_API_KEY, model=config.GEMINI_MODEL)

if "session" not in st.session_state:
    st.session_state.session = SessionManager()
if "loading" not in st.session_state:
    st.session_state.loading = False

client = get_client()

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <span class="brand-icon">🧭</span>
        <div>
            <div class="brand-name">CareerCompass</div>
            <div class="brand-tag">AI Career Advisor</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Career Focus selector
    st.markdown("### 🎯 Career Focus")
    focus = st.selectbox(
        "Advising mode",
        options=[
            "General Career Advice",
            "Resume & CV Review",
            "Interview Preparation",
            "Career Change Guidance",
            "Salary Negotiation",
            "Job Search Strategy",
            "Skills Development",
            "Leadership & Growth",
        ],
        label_visibility="collapsed",
    )
    st.session_state.session.set_focus(focus)

    st.markdown("---")

    # Experience level
    st.markdown("### 👤 Your Level")
    level = st.radio(
        "Experience",
        options=["Student / Fresher", "Early Career (1–3 yrs)", "Mid-Level (4–8 yrs)", "Senior (8+ yrs)"],
        label_visibility="collapsed",
    )
    st.session_state.session.set_level(level)

    st.markdown("---")

    # Session stats
    st.markdown("### 📊 Session")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Messages", st.session_state.session.message_count())
    with col2:
        st.metric("Tokens", st.session_state.session.total_tokens())

    st.markdown("---")

    # Quick topics
    st.markdown("### 💡 Quick Topics")
    quick_topics = [
        "How to write a strong resume?",
        "Tips for salary negotiation",
        "How to prepare for interviews?",
        "How to switch careers at 30?",
        "Best skills to learn in 2025",
    ]
    for topic in quick_topics:
        if st.button(topic, key=f"qt_{topic}", use_container_width=True):
            st.session_state.pending_query = topic
            st.rerun()

    st.markdown("---")

    if st.button("🗑️ New Conversation", use_container_width=True):
        st.session_state.session.clear()
        st.rerun()

# ── Main Header ────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <div class="header-left">
        <h1>Career<span class="accent">Compass</span> AI</h1>
        <p>Your intelligent career advisor — resume, interviews, growth & more</p>
    </div>
    <div class="header-badge">
        <span class="badge-dot"></span> Powered by Gemini
    </div>
</div>
""", unsafe_allow_html=True)

# Focus indicator
st.markdown(f"""
<div class="focus-bar">
    <span class="focus-label">Current Focus:</span>
    <span class="focus-value">🎯 {focus}</span>
    <span class="focus-sep">·</span>
    <span class="focus-value">👤 {level}</span>
</div>
""", unsafe_allow_html=True)

# ── Welcome Screen ─────────────────────────────────────────────────────────────
if st.session_state.session.message_count() == 0:
    st.markdown("""
    <div class="welcome-grid">
        <div class="welcome-card">
            <div class="card-icon">📄</div>
            <div class="card-title">Resume Review</div>
            <div class="card-desc">Get expert feedback on your CV and cover letters</div>
        </div>
        <div class="welcome-card">
            <div class="card-icon">🎤</div>
            <div class="card-title">Interview Prep</div>
            <div class="card-desc">Practice answers and master tough questions</div>
        </div>
        <div class="welcome-card">
            <div class="card-icon">🔀</div>
            <div class="card-title">Career Switch</div>
            <div class="card-desc">Navigate transitions with a clear roadmap</div>
        </div>
        <div class="welcome-card">
            <div class="card-icon">💰</div>
            <div class="card-title">Salary Advice</div>
            <div class="card-desc">Negotiate better offers with confidence</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ── Chat History ───────────────────────────────────────────────────────────────
for msg in st.session_state.session.get_history():
    if msg["role"] == "user":
        st.markdown(f"""
        <div class="chat-row user-row">
            <div class="chat-bubble user-bubble">
                <div class="bubble-text">{msg["content"]}</div>
                <div class="bubble-meta">{msg.get("time", "")}</div>
            </div>
            <div class="chat-avatar user-avatar">👤</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="chat-row ai-row">
            <div class="chat-avatar ai-avatar">🧭</div>
            <div class="chat-bubble ai-bubble">
                <div class="bubble-text">{msg["content"]}</div>
                <div class="bubble-meta">{msg.get("time", "")} · {msg.get("tokens", 0)} tokens</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

# ── Loading Indicator ──────────────────────────────────────────────────────────
if st.session_state.loading:
    st.markdown("""
    <div class="typing-indicator">
        <div class="chat-avatar ai-avatar">🧭</div>
        <div class="typing-bubble">
            <span></span><span></span><span></span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ── Input Area ─────────────────────────────────────────────────────────────────
st.markdown("---")
pending = st.session_state.pop("pending_query", None)

col_in, col_btn = st.columns([6, 1])
with col_in:
    user_input = st.text_input(
        "Message",
        value=pending or "",
        placeholder="Ask me anything about your career...",
        label_visibility="collapsed",
        key="chat_input",
    )
with col_btn:
    send = st.button("Send →", type="primary", use_container_width=True)

# ── Process Message ────────────────────────────────────────────────────────────
if (send or pending) and user_input.strip():
    query = user_input.strip()
    logger.info(f"User query: {query[:100]}")

    # Add user message
    st.session_state.session.add_user_message(query)
    st.session_state.loading = True
    st.rerun()

if st.session_state.loading:
    last_user = st.session_state.session.get_last_user_message()
    if last_user:
        try:
            response = client.generate(
                user_message=last_user,
                history=st.session_state.session.get_gemini_history(),
                focus=st.session_state.session.focus,
                level=st.session_state.session.level,
            )
            st.session_state.session.add_assistant_message(
                content=response["text"],
                tokens=response["tokens"],
            )
            logger.info(f"Response generated. Tokens: {response['tokens']}")
        except Exception as e:
            logger.error(f"Generation error: {e}")
            st.session_state.session.add_assistant_message(
                content=f"⚠️ I encountered an error: {str(e)}. Please try again.",
                tokens=0,
            )
        finally:
            st.session_state.loading = False
            st.rerun()
