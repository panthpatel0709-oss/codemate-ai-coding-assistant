import hashlib
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List

import ollama
import streamlit as st


# ---------------------------------------------------------------------
# Page configuration and theme
# ---------------------------------------------------------------------
st.set_page_config(
    page_title="CodeMate — AI Coding Assistant",
    page_icon="💻",
    layout="wide",
    initial_sidebar_state="expanded",
)

USER_DATA_FILE = Path(__file__).with_name("user_data.json")

SYSTEM_PROMPT = """
You are CodeMate, a patient and practical AI coding tutor.
Focus on programming, software development, debugging, algorithms,
data structures, computer science, and technical learning.
Explain solutions clearly and step by step. Use readable code blocks,
mention assumptions, point out common mistakes, and provide examples
when useful. If a request is unrelated to coding or computer science,
politely explain that this assistant is specialized for coding help.
"""

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

    :root {
        --cm-bg: #0b1020;
        --cm-panel: #111a2e;
        --cm-panel-2: #16223a;
        --cm-border: rgba(148, 163, 184, .16);
        --cm-text: #e8eefc;
        --cm-muted: #94a3b8;
        --cm-accent: #7c8cff;
        --cm-accent-2: #5eead4;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }
    .stApp {
        background:
          radial-gradient(ellipse at 15% 0%, rgba(91, 107, 255, .13), transparent 32%),
          radial-gradient(ellipse at 90% 12%, rgba(45, 212, 191, .08), transparent 28%),
          var(--cm-bg);
        color: var(--cm-text);
    }
    [data-testid="stHeader"] { background: rgba(11,16,32,.72); }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #10192c 0%, #0d1526 100%);
        border-right: 1px solid var(--cm-border);
    }
    [data-testid="stSidebar"] > div { padding-top: 1.1rem; }
    .block-container {
        max-width: 1180px;
        padding-top: 2rem;
        padding-bottom: 7rem;
    }
    h1, h2, h3, .brand-title {
        font-family: 'Space Grotesk', sans-serif !important;
        letter-spacing: -.035em;
    }
    .brand {
        display:flex; align-items:center; gap:11px;
        padding: 4px 2px 22px 2px;
    }
    .brand-mark {
        width:42px; height:42px; border-radius:14px;
        display:flex; align-items:center; justify-content:center;
        color:white; font-size:21px;
        background:linear-gradient(135deg,#818cf8,#4f46e5);
        box-shadow:0 8px 24px rgba(99,102,241,.28);
    }
    .brand-title { font-size:21px; font-weight:700; color:#f8fafc; }
    .brand-sub { color:var(--cm-muted); font-size:11px; margin-top:1px; }
    .eyebrow {
        color:#a5b4fc; text-transform:uppercase; letter-spacing:.15em;
        font-size:10px; font-weight:700;
    }
    .hero-title {
        font-family:'Space Grotesk',sans-serif; font-size:clamp(2rem,4vw,3.1rem);
        font-weight:700; line-height:1.08; letter-spacing:-.055em;
        color:#f8fafc; margin:8px 0 10px 0;
    }
    .hero-copy { color:#a8b4ca; font-size:15px; line-height:1.65; }
    .hero-glow {
        border:1px solid var(--cm-border); border-radius:24px;
        padding:28px 30px; margin-bottom:22px;
        background:linear-gradient(135deg,rgba(99,102,241,.16),rgba(17,26,46,.75) 55%,rgba(45,212,191,.07));
        box-shadow:0 18px 55px rgba(0,0,0,.16);
    }
    .status-pill {
        display:inline-flex; align-items:center; gap:7px;
        border:1px solid rgba(94,234,212,.22); border-radius:999px;
        padding:6px 10px; color:#99f6e4; font-size:11px;
        background:rgba(20,184,166,.08);
    }
    .status-dot { width:7px;height:7px;border-radius:50%;background:#5eead4;display:inline-block; }
    .feature-card {
        background:rgba(22,34,58,.78); border:1px solid var(--cm-border);
        border-radius:16px; padding:16px; min-height:118px;
    }
    .feature-icon { font-size:20px; margin-bottom:9px; }
    .feature-title { color:#e5eaf5; font-weight:700; font-size:13px; }
    .feature-copy { color:#91a0b8; font-size:11px; line-height:1.5; margin-top:4px; }
    .section-label {
        color:#94a3b8; font-size:10px; font-weight:700;
        letter-spacing:.14em; text-transform:uppercase;
        margin:18px 0 8px 2px;
    }
    .user-card {
        border:1px solid var(--cm-border); border-radius:14px;
        background:rgba(22,34,58,.7); padding:12px 13px; margin:8px 0 16px;
    }
    .user-name { color:#f1f5f9; font-weight:700; font-size:13px; }
    .user-meta { color:#94a3b8; font-size:10px; margin-top:3px; }
    .chat-heading { color:#f8fafc; font-family:'Space Grotesk',sans-serif; font-size:25px; font-weight:700; }
    .chat-caption { color:#94a3b8; font-size:12px; margin-top:3px; }
    .stButton > button {
        border-radius:11px; border:1px solid var(--cm-border);
        min-height:39px; font-weight:600; transition:all .18s ease;
    }
    .stButton > button[kind="primary"] {
        background:linear-gradient(135deg,#818cf8,#6366f1);
        border:0; color:white; box-shadow:0 7px 18px rgba(99,102,241,.2);
    }
    .stButton > button:hover { border-color:rgba(129,140,248,.65); transform:translateY(-1px); }
    .stTextInput input, .stTextArea textarea, [data-baseweb="select"] > div {
        background:#111a2e !important; border-color:var(--cm-border) !important;
        border-radius:11px !important; color:#e8eefc !important;
    }
    [data-testid="stChatMessage"] {
        background:rgba(17,26,46,.62); border:1px solid var(--cm-border);
        border-radius:17px; padding:15px 17px; margin-bottom:13px;
    }
    [data-testid="stChatInput"] {
        background:#111a2e; border:1px solid rgba(129,140,248,.35);
        border-radius:17px; box-shadow:0 12px 35px rgba(0,0,0,.22);
    }
    [data-testid="stChatInput"] textarea { color:#f1f5f9 !important; }
    [data-testid="stMarkdownContainer"] code {
        color:#c4b5fd; background:rgba(99,102,241,.12);
        border-radius:5px; padding:2px 5px;
    }
    [data-testid="stMarkdownContainer"] pre {
        border:1px solid var(--cm-border); border-radius:12px;
    }
    .login-shell {
        max-width:760px; margin:4vh auto 0 auto;
        border:1px solid var(--cm-border); border-radius:24px;
        padding:30px; background:rgba(17,26,46,.82);
        box-shadow:0 25px 80px rgba(0,0,0,.25);
    }
    .login-aside {
        border-radius:18px; padding:22px; height:100%;
        background:linear-gradient(155deg,rgba(99,102,241,.2),rgba(45,212,191,.07));
        border:1px solid var(--cm-border);
    }
    .muted { color:#94a3b8; font-size:12px; }
    footer { visibility:hidden; }
    #MainMenu { visibility:hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------
# User data helpers — retain compatibility with existing user_data.json
# ---------------------------------------------------------------------
def read_users() -> dict:
    if not USER_DATA_FILE.exists():
        USER_DATA_FILE.write_text("{}", encoding="utf-8")
    try:
        return json.loads(USER_DATA_FILE.read_text(encoding="utf-8") or "{}")
    except json.JSONDecodeError:
        st.error("user_data.json is not valid JSON. Restore a backup before continuing.")
        st.stop()


def write_users(users: dict) -> None:
    temp_file = USER_DATA_FILE.with_suffix(".tmp")
    temp_file.write_text(json.dumps(users, indent=2), encoding="utf-8")
    temp_file.replace(USER_DATA_FILE)


def hash_password(password: str) -> str:
    # Kept unchanged so existing accounts remain compatible.
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def user_exists(username: str) -> bool:
    return username in read_users()


def register_user(username: str, password: str, email: str) -> bool:
    users = read_users()
    if username in users:
        return False
    users[username] = {
        "password": hash_password(password),
        "email": email,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "chat_history": [],
    }
    write_users(users)
    return True


def authenticate_user(username: str, password: str) -> bool:
    user = read_users().get(username)
    return bool(user and user.get("password") == hash_password(password))


def get_user_data(username: str) -> dict:
    return read_users().get(username, {})


def persist_chat_history() -> None:
    if not st.session_state.get("logged_in"):
        return
    users = read_users()
    username = st.session_state.username
    if username in users:
        users[username]["chat_history"] = st.session_state.chat_history
        write_users(users)


# ---------------------------------------------------------------------
# Session state and Ollama
# ---------------------------------------------------------------------
def init_session_state() -> None:
    defaults = {
        "logged_in": False,
        "username": None,
        "messages": [],
        "chat_history": [],
        "current_chat_id": None,
        "selected_model": "qwen3:latest",
        "auto_save_enabled": True,
        "show_clear_confirm": False,
        "show_delete_confirm": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def get_installed_models() -> List[str]:
    try:
        response = ollama.list()
        models = response.get("models", []) if isinstance(response, dict) else response.models
        names = []
        for model in models:
            if isinstance(model, dict):
                name = model.get("model") or model.get("name")
            else:
                name = getattr(model, "model", None) or getattr(model, "name", None)
            if name:
                names.append(name)
        return sorted(set(names))
    except Exception:
        return []


def stream_answer(messages: List[Dict[str, str]], model: str):
    prompt_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + [
        {"role": item["role"], "content": item["content"]}
        for item in messages
        if item.get("role") in ("user", "assistant")
    ]
    return ollama.chat(model=model, messages=prompt_messages, stream=True)


# ---------------------------------------------------------------------
# Chat history actions
# ---------------------------------------------------------------------
def get_chat_title(messages: List[Dict[str, str]]) -> str:
    first_user_message = next((m["content"] for m in messages if m["role"] == "user"), "")
    if not first_user_message:
        return "New conversation"
    return first_user_message[:42] + ("…" if len(first_user_message) > 42 else "")


def save_current_chat() -> None:
    if not st.session_state.messages or not st.session_state.current_chat_id:
        return
    chat = {
        "id": st.session_state.current_chat_id,
        "title": get_chat_title(st.session_state.messages),
        "messages": st.session_state.messages,
        "model": st.session_state.selected_model,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    history = [c for c in st.session_state.chat_history if c.get("id") != chat["id"]]
    history.append(chat)
    st.session_state.chat_history = history
    if st.session_state.auto_save_enabled:
        persist_chat_history()


def start_new_chat() -> None:
    st.session_state.messages = []
    st.session_state.current_chat_id = None


def load_chat(chat_id: str) -> None:
    for chat in st.session_state.chat_history:
        if chat.get("id") == chat_id:
            st.session_state.messages = chat.get("messages", [])
            st.session_state.current_chat_id = chat_id
            st.session_state.selected_model = chat.get("model", st.session_state.selected_model)
            return


def delete_chat(chat_id: str) -> None:
    st.session_state.chat_history = [
        chat for chat in st.session_state.chat_history if chat.get("id") != chat_id
    ]
    if st.session_state.current_chat_id == chat_id:
        start_new_chat()
    st.session_state.show_delete_confirm = None
    persist_chat_history()


def clear_all_chats() -> None:
    st.session_state.chat_history = []
    start_new_chat()
    st.session_state.show_clear_confirm = False
    persist_chat_history()


# ---------------------------------------------------------------------
# Authentication screen
# ---------------------------------------------------------------------
def login_page() -> None:
    left, right = st.columns([1.05, 1], gap="large")
    with left:
        st.markdown(
            """
            <div style="padding:8vh 10px 0 5px;">
              <div class="brand">
                <div class="brand-mark">⌘</div>
                <div><div class="brand-title">CodeMate</div>
                <div class="brand-sub">YOUR AI CODING COMPANION</div></div>
              </div>
              <div class="eyebrow">THINK · BUILD · DEBUG</div>
              <div class="hero-title">Your next coding breakthrough starts here.</div>
              <div class="hero-copy">A focused space to ask technical questions, understand concepts,
              debug errors and build better software — powered by local AI models.</div>
              <br><br>
              <div class="login-aside">
                <div style="font-size:28px;">⌁</div>
                <h3 style="color:#f8fafc;margin:8px 0;">Built for curious developers.</h3>
                <div class="muted">Get clear explanations, practical code examples and a conversation
                history that stays on your machine.</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        st.markdown('<div class="login-shell">', unsafe_allow_html=True)
        st.markdown("### Welcome to CodeMate")
        st.markdown('<div class="muted">Sign in to continue or create a new account.</div>', unsafe_allow_html=True)
        tab_signin, tab_signup = st.tabs(["Sign in", "Create account"])

        with tab_signin:
            with st.form("signin_form"):
                username = st.text_input("Username", placeholder="Enter your username")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                submitted = st.form_submit_button("Sign in →", type="primary", use_container_width=True)
            if submitted:
                if not username.strip() or not password:
                    st.error("Enter your username and password.")
                elif authenticate_user(username.strip(), password):
                    st.session_state.logged_in = True
                    st.session_state.username = username.strip()
                    st.session_state.chat_history = get_user_data(username.strip()).get("chat_history", [])
                    st.session_state.messages = []
                    st.rerun()
                else:
                    st.error("The username or password is incorrect.")

        with tab_signup:
            with st.form("signup_form"):
                new_username = st.text_input("Username", placeholder="Choose a username")
                email = st.text_input("Email address", placeholder="you@example.com")
                new_password = st.text_input("Password", type="password", placeholder="At least 6 characters")
                confirm = st.text_input("Confirm password", type="password", placeholder="Enter password again")
                submitted = st.form_submit_button("Create account →", type="primary", use_container_width=True)
            if submitted:
                if not all([new_username.strip(), email.strip(), new_password, confirm]):
                    st.error("Please complete every field.")
                elif "@" not in email or "." not in email.rsplit("@", 1)[-1]:
                    st.error("Enter a valid email address.")
                elif new_password != confirm:
                    st.error("Your passwords do not match.")
                elif len(new_password) < 6:
                    st.error("Use a password with at least 6 characters.")
                elif user_exists(new_username.strip()):
                    st.error("That username is already taken.")
                elif register_user(new_username.strip(), new_password, email.strip()):
                    st.success("Account created. Switch to Sign in to continue.")
                else:
                    st.error("Could not create the account. Please try again.")
        st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------------
# Main chat interface
# ---------------------------------------------------------------------
def render_sidebar(models: List[str]) -> None:
    with st.sidebar:
        st.markdown(
            """
            <div class="brand">
              <div class="brand-mark">⌘</div>
              <div><div class="brand-title">CodeMate</div>
              <div class="brand-sub">AI CODING WORKSPACE</div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        user = get_user_data(st.session_state.username)
        st.markdown(
            f"""
            <div class="user-card">
              <div class="user-name">👋 {st.session_state.username}</div>
              <div class="user-meta">Member since {user.get('created_at', '—')}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button("＋  New conversation", type="primary", use_container_width=True):
            start_new_chat()
            st.rerun()

        st.markdown('<div class="section-label">MODEL</div>', unsafe_allow_html=True)
        if models:
            current = st.session_state.selected_model
            if current not in models:
                current = models[0]
                st.session_state.selected_model = current
            st.session_state.selected_model = st.selectbox(
                "Choose an installed model",
                models,
                index=models.index(current),
                label_visibility="collapsed",
            )
            st.markdown(
                f'<div class="status-pill"><span class="status-dot"></span> {st.session_state.selected_model} ready</div>',
                unsafe_allow_html=True,
            )
        else:
            st.error("Ollama is unavailable or no models are installed.")
            st.caption("Open Ollama, then run `ollama pull qwen3` in a terminal.")

        st.markdown('<div class="section-label">PREFERENCES</div>', unsafe_allow_html=True)
        st.session_state.auto_save_enabled = st.toggle(
            "Automatically save chats",
            value=st.session_state.auto_save_enabled,
        )

        st.markdown('<div class="section-label">RECENT CONVERSATIONS</div>', unsafe_allow_html=True)
        if st.session_state.chat_history:
            for chat in reversed(st.session_state.chat_history[-20:]):
                chat_id = chat.get("id", "")
                title = chat.get("title", "Conversation")
                col_chat, col_delete = st.columns([5, 1], vertical_alignment="center")
                with col_chat:
                    if st.button(
                        ("● " if chat_id == st.session_state.current_chat_id else "  ") + title[:27],
                        key=f"load_{chat_id}",
                        use_container_width=True,
                        type="secondary",
                        help=chat.get("timestamp", ""),
                    ):
                        load_chat(chat_id)
                        st.rerun()
                with col_delete:
                    if st.button("×", key=f"remove_{chat_id}", help="Delete conversation"):
                        st.session_state.show_delete_confirm = chat_id
                        st.rerun()
                if st.session_state.show_delete_confirm == chat_id:
                    st.warning(f"Delete “{title}”?")
                    yes, no = st.columns(2)
                    with yes:
                        if st.button("Delete", key=f"yes_{chat_id}", type="primary"):
                            delete_chat(chat_id)
                            st.rerun()
                    with no:
                        if st.button("Cancel", key=f"no_{chat_id}"):
                            st.session_state.show_delete_confirm = None
                            st.rerun()
        else:
            st.caption("Your saved conversations will appear here.")

        if st.session_state.chat_history:
            if st.button("Clear all conversations", use_container_width=True):
                st.session_state.show_clear_confirm = True
            if st.session_state.show_clear_confirm:
                st.warning("This permanently removes your saved chat history.")
                yes, no = st.columns(2)
                with yes:
                    if st.button("Confirm", key="clear_yes", type="primary"):
                        clear_all_chats()
                        st.rerun()
                with no:
                    if st.button("Cancel", key="clear_no"):
                        st.session_state.show_clear_confirm = False
                        st.rerun()

        st.divider()
        if st.button("Sign out", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.username = None
            st.session_state.messages = []
            st.session_state.chat_history = []
            st.session_state.current_chat_id = None
            st.rerun()


def render_welcome(models: List[str]) -> None:
    st.markdown(
        """
        <div class="hero-glow">
          <div class="eyebrow">YOUR PERSONAL CODING ASSISTANT</div>
          <div class="hero-title">What are we building today?</div>
          <div class="hero-copy">Ask a question, paste an error, or explore a new concept.
          CodeMate is ready to work through it with you.</div>
          <br>
          <span class="status-pill"><span class="status-dot"></span> Local AI workspace</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns(3)
    cards = [
        ("⌘", "Debug an error", "Understand a traceback and find the fix."),
        ("{ }", "Explain a concept", "Learn Python, Java, APIs, DSA and more."),
        ("⚡", "Build something", "Plan a feature and write it step by step."),
    ]
    for col, (icon, title, desc) in zip((c1, c2, c3), cards):
        with col:
            st.markdown(
                f'<div class="feature-card"><div class="feature-icon">{icon}</div>'
                f'<div class="feature-title">{title}</div><div class="feature-copy">{desc}</div></div>',
                unsafe_allow_html=True,
            )
    st.write("")
    st.markdown('<div class="section-label">TRY ASKING</div>', unsafe_allow_html=True)
    prompts = [
        "Explain Python decorators with a simple example",
        "Help me debug a TypeError in Python",
        "Teach me the difference between a list and a tuple",
    ]
    cols = st.columns(3)
    for col, prompt in zip(cols, prompts):
        with col:
            if st.button(prompt, key=f"suggest_{prompts.index(prompt)}", use_container_width=True):
                st.session_state.pending_prompt = prompt
                st.rerun()


def main_app() -> None:
    models = get_installed_models()
    render_sidebar(models)

    top_left, top_right = st.columns([5, 1])
    with top_left:
        st.markdown('<div class="chat-heading">CodeMate <span style="color:#818cf8;">/</span> Chat</div>', unsafe_allow_html=True)
        st.markdown('<div class="chat-caption">A thoughtful coding partner, powered by Ollama.</div>', unsafe_allow_html=True)
    with top_right:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(
            f'<div style="text-align:right;"><span class="status-pill"><span class="status-dot"></span> {len(st.session_state.messages)} messages</span></div>',
            unsafe_allow_html=True,
        )

    if not st.session_state.messages:
        render_welcome(models)
    else:
        for message in st.session_state.messages:
            avatar = "🧑‍💻" if message["role"] == "user" else "✨"
            with st.chat_message(message["role"], avatar=avatar):
                st.markdown(message["content"])

    pending = st.session_state.pop("pending_prompt", None)
    user_input = st.chat_input("Message CodeMate…  (Enter to send)")
    if pending:
        user_input = pending

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        if st.session_state.current_chat_id is None:
            st.session_state.current_chat_id = f"chat_{int(time.time())}"

        with st.chat_message("user", avatar="🧑‍💻"):
            st.markdown(user_input)

        with st.chat_message("assistant", avatar="✨"):
            response_area = st.empty()
            full_response = ""
            try:
                if not models:
                    raise RuntimeError("Ollama is not connected or no local model is installed.")
                stream = stream_answer(st.session_state.messages, st.session_state.selected_model)
                for chunk in stream:
                    if isinstance(chunk, dict):
                        piece = chunk.get("message", {}).get("content", "")
                    else:
                        msg = getattr(chunk, "message", None)
                        piece = getattr(msg, "content", "") if msg else ""
                    if piece:
                        full_response += piece
                        response_area.markdown(full_response + "▌")
                response_area.markdown(full_response or "I couldn't generate a response. Please try again.")
                st.session_state.messages.append(
                    {"role": "assistant", "content": full_response or "I couldn't generate a response. Please try again."}
                )
                save_current_chat()
            except Exception as exc:
                error_text = f"**I couldn't reach the model.** {exc}\n\nCheck that Ollama is running and the selected model is installed."
                response_area.markdown(error_text)
                st.session_state.messages.append({"role": "assistant", "content": error_text})
                save_current_chat()


def main() -> None:
    init_session_state()
    read_users()
    if st.session_state.logged_in:
        main_app()
    else:
        login_page()


if __name__ == "__main__":
    main()
