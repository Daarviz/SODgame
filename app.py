"""
app.py — Streamlit frontend for the character-draw game.

Starts the FastAPI backend (backend.py) in a background thread on
localhost the first time the app process boots, then talks to it over
HTTP. This lets a single Streamlit Community Cloud deployment run both
the Streamlit UI and the FastAPI/uvicorn backend together.
"""

import threading
import time

import requests
import streamlit as st
import uvicorn

import backend

PORT = 8765
BASE_URL = f"http://127.0.0.1:{PORT}"

st.set_page_config(page_title="Character Draw", page_icon="🎭", layout="centered")


@st.cache_resource
def start_backend():
    def run():
        uvicorn.run(backend.app, host="127.0.0.1", port=PORT, log_level="warning")

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    for _ in range(50):
        try:
            r = requests.get(f"{BASE_URL}/health", timeout=0.5)
            if r.status_code == 200:
                break
        except requests.exceptions.RequestException:
            pass
        time.sleep(0.1)
    return True


start_backend()

# ---------------------------------------------------------------- styling --
st.markdown(
    """
    <style>
    .stApp { background-color: #14161a; }
    section[data-testid="stSidebar"] { background-color: #1a1c22; }
    h1, h2, h3, h4, p, span, label, div { color: #e8e8ea; }
    .draw-card {
        background-color: #1f2229;
        border: 1px solid #2c2f37;
        border-radius: 12px;
        padding: 28px 24px;
        margin-top: 12px;
        text-align: center;
    }
    .draw-card .role { color: #d1a054; font-size: 1.6rem; font-weight: 700; margin: 4px 0; }
    .draw-card .name { color: #9aa0a8; font-size: 1rem; margin-bottom: 10px; }
    .draw-card .desc { color: #c7cad0; font-size: 0.95rem; line-height: 1.4; }
    .code-pill {
        display: inline-block;
        background-color: #2c2f37;
        color: #d1a054;
        border-radius: 6px;
        padding: 4px 12px;
        font-family: monospace;
        font-size: 1.1rem;
        letter-spacing: 2px;
        margin-top: 10px;
    }
    .order-chip {
        display: inline-block;
        background-color: #1f2229;
        border: 1px solid #2c2f37;
        border-radius: 8px;
        padding: 8px 14px;
        margin: 4px;
        color: #c7cad0;
        font-family: monospace;
    }
    .stButton>button {
        background-color: #2c2f37;
        color: #e8e8ea;
        border: 1px solid #3a3e47;
        border-radius: 8px;
    }
    .stButton>button:hover { border-color: #d1a054; color: #d1a054; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- backend --

def api_draw():
    r = requests.post(f"{BASE_URL}/draw", timeout=5)
    r.raise_for_status()
    return r.json()


def api_history():
    r = requests.get(f"{BASE_URL}/history", timeout=5)
    r.raise_for_status()
    return r.json()["history"]


def api_reveal(order, code):
    r = requests.post(f"{BASE_URL}/reveal", json={"order": order, "code": code}, timeout=5)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    return r.json()["character"]


def api_stats():
    r = requests.get(f"{BASE_URL}/stats", timeout=5)
    r.raise_for_status()
    return r.json()


def api_reset(admin_key):
    r = requests.post(f"{BASE_URL}/reset", headers={"X-Admin-Key": admin_key}, timeout=5)
    return r.status_code == 200


# -------------------------------------------------------------------- nav --
st.sidebar.title("🎭 Character Draw")
page = st.sidebar.radio("Navigate", ["🎲 Draw", "📜 History", "⚙️ Admin"], label_visibility="collapsed")

try:
    stats = api_stats()
    st.sidebar.markdown("---")
    st.sidebar.caption(f"Characters in pool: {stats['total_characters']}")
    st.sidebar.caption(f"Drawn so far: {stats['total_drawn']}")
    st.sidebar.caption(f"Left this round: {stats['remaining_in_round']}")
except requests.exceptions.RequestException:
    st.sidebar.warning("Backend not reachable yet — refresh in a moment.")

# ------------------------------------------------------------- draw page --
if page == "🎲 Draw":
    st.title("Draw Your Character")
    st.caption("One draw per person. Note your draw number and code — you'll need them to recover your role later.")

    if "last_draw" not in st.session_state:
        st.session_state.last_draw = None

    if st.session_state.last_draw is None:
        if st.button("🎲 Draw My Character", use_container_width=True):
            try:
                result = api_draw()
                st.session_state.last_draw = result
                st.rerun()
            except requests.exceptions.RequestException:
                st.error("Couldn't reach the backend. Try again in a moment.")
    else:
        d = st.session_state.last_draw
        char = d["character"]
        name_html = f"<div class='name'>{char['name']}</div>" if char.get("name") else ""
        st.markdown(
            f"""
            <div class="draw-card">
                <div class="desc">Draw #{d['order']}</div>
                <div class="role">{char['role']}</div>
                {name_html}
                <div class="desc">{char['description']}</div>
                <div class="code-pill">{d['code']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption("Save the code above — it's the only way to look up this role again in History.")
        st.write("")
        if st.button("✅ Done — clear screen for the next person", use_container_width=True):
            st.session_state.last_draw = None
            st.rerun()

# ---------------------------------------------------------- history page --
elif page == "📜 History":
    st.title("History")
    st.caption("Roles are hidden here so people sharing a device can't see each other's role. Enter your draw number and code to recover yours.")

    try:
        history = api_history()
    except requests.exceptions.RequestException:
        history = []
        st.error("Couldn't reach the backend.")

    if history:
        chips = "".join(f"<span class='order-chip'>#{h['order']}</span>" for h in history)
        st.markdown(chips, unsafe_allow_html=True)
    else:
        st.info("No draws yet.")

    st.write("")
    st.subheader("Recover my role")
    col1, col2 = st.columns([1, 2])
    with col1:
        order_input = st.number_input("Draw #", min_value=1, step=1)
    with col2:
        code_input = st.text_input("Code", max_chars=4).upper()

    if st.button("🔍 Reveal"):
        try:
            char = api_reveal(int(order_input), code_input)
        except requests.exceptions.RequestException:
            char = None
            st.error("Couldn't reach the backend.")
        else:
            if char:
                name_html = f"<div class='name'>{char['name']}</div>" if char.get("name") else ""
                st.markdown(
                    f"""
                    <div class="draw-card">
                        <div class="role">{char['role']}</div>
                        {name_html}
                        <div class="desc">{char['description']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                st.error("No match. Check your draw number and code.")

# ------------------------------------------------------------ admin page --
else:
    st.title("Admin")
    st.caption("Reset starts a brand new game and permanently clears history.")

    admin_key = st.text_input("Admin key", type="password")
    if st.button("🔁 Reset Game", type="primary"):
        if api_reset(admin_key):
            st.success("Game reset. A fresh shuffled round has started.")
            st.session_state.last_draw = None
        else:
            st.error("Wrong admin key.")
