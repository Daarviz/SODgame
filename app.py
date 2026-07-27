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


def raw_html(s: str) -> str:
    """Strip leading/trailing whitespace from every line.

    Streamlit's markdown renderer follows CommonMark: a line indented by
    4+ spaces is treated as a code block, so pretty-printed, indented
    f-strings of HTML get shown as literal text instead of being
    rendered. Stripping each line avoids that without giving up
    readable, indented source code.
    """
    return "\n".join(line.strip() for line in s.strip("\n").splitlines())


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
    raw_html(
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
            padding: 6px 16px;
            font-family: monospace;
            font-weight: 700;
            font-size: 1.3rem;
            letter-spacing: 3px;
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
        """
    ),
    unsafe_allow_html=True,
)


def render_card(role, description, order=None, code=None, name=None):
    """Build the character-card HTML as a single line (no newlines at
    all), which sidesteps the Markdown indented-code-block rule entirely."""
    bits = ['<div class="draw-card">']
    if order is not None:
        bits.append(f'<div class="desc">Draw #{order}</div>')
    bits.append(f'<div class="role">{role}</div>')
    if name:
        bits.append(f'<div class="name">{name}</div>')
    bits.append(f'<div class="desc">{description}</div>')
    if code:
        bits.append(f'<div class="code-pill">{code}</div>')
    bits.append("</div>")
    return "".join(bits)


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
    if r.status_code != 200:
        return None
    return r.json()


def localized(char, lang):
    """Return (role, description, name) for a character in the given
    language, falling back to English if a Thai translation is missing."""
    if lang == "th":
        role = char.get("role_th") or char["role"]
        desc = char.get("description_th") or char["description"]
        name = char.get("name_th") or char.get("name") or ""
    else:
        role = char["role"]
        desc = char["description"]
        name = char.get("name") or ""
    return role, desc, name


# ----------------------------------------------------------------- i18n --
STRINGS = {
    "en": {
        "app_title": "🎭 Character Draw",
        "nav_draw": "🎲 Draw",
        "nav_history": "📜 History",
        "nav_admin": "⚙️ Admin",
        "sidebar_chars": "Characters in pool",
        "sidebar_drawn": "Drawn so far",
        "sidebar_left": "Left this round",
        "backend_warning": "Backend not reachable yet — refresh in a moment.",
        "draw_title": "Draw Your Character",
        "draw_caption": "One draw per person. Note your draw number and code — you'll need them to recover your role later.",
        "draw_button": "🎲 Draw My Character",
        "draw_error": "Couldn't reach the backend. Try again in a moment.",
        "save_code_caption": "Save the code above — it's the only way to look up this role again in History.",
        "next_person_button": "✅ Done — clear screen for the next person",
        "history_title": "History",
        "history_caption": "Roles are hidden here so people sharing a device can't see each other's role. Enter your draw number and code to recover yours.",
        "no_draws": "No draws yet.",
        "recover_subheader": "Recover my role",
        "draw_number_label": "Draw #",
        "code_label": "Code",
        "reveal_button": "🔍 Reveal",
        "reveal_error": "No match. Check your draw number and code.",
        "error_backend": "Couldn't reach the backend.",
        "admin_title": "Admin",
        "admin_caption": "Reset starts a brand new game and permanently clears history.",
        "admin_key_label": "Admin key",
        "reset_button": "🔁 Reset Game",
        "reset_success": "Game reset. A fresh shuffled round has started.",
        "reset_error": "Wrong admin key.",
        "lang_toggle": "🇹🇭 ภาษาไทย",
    },
    "th": {
        "app_title": "🎭 สุ่มตัวละคร",
        "nav_draw": "🎲 สุ่ม",
        "nav_history": "📜 ประวัติ",
        "nav_admin": "⚙️ ผู้ดูแล",
        "sidebar_chars": "จำนวนตัวละครทั้งหมด",
        "sidebar_drawn": "สุ่มไปแล้ว",
        "sidebar_left": "เหลือในรอบนี้",
        "backend_warning": "ยังเชื่อมต่อระบบหลังบ้านไม่ได้ — รอสักครู่แล้วรีเฟรช",
        "draw_title": "สุ่มตัวละครของคุณ",
        "draw_caption": "สุ่มได้คนละ 1 ครั้ง จำเลขที่และรหัสไว้ — ใช้ดูตัวละครย้อนหลังได้ในหน้าประวัติ",
        "draw_button": "🎲 สุ่มตัวละครของฉัน",
        "draw_error": "เชื่อมต่อระบบหลังบ้านไม่ได้ ลองใหม่อีกครั้ง",
        "save_code_caption": "จำรหัสด้านบนไว้ — ใช้เป็นวิธีเดียวในการดูตัวละครนี้อีกครั้งในหน้าประวัติ",
        "next_person_button": "✅ เสร็จแล้ว — ล้างหน้าจอให้คนต่อไป",
        "history_title": "ประวัติ",
        "history_caption": "ซ่อนบทบาทไว้เพื่อไม่ให้คนที่ใช้เครื่องเดียวกันเห็นของกันและกัน กรอกเลขที่และรหัสของคุณเพื่อดูอีกครั้ง",
        "no_draws": "ยังไม่มีการสุ่ม",
        "recover_subheader": "ดูตัวละครของฉัน",
        "draw_number_label": "เลขที่",
        "code_label": "รหัส",
        "reveal_button": "🔍 แสดงผล",
        "reveal_error": "ไม่พบข้อมูล ตรวจสอบเลขที่และรหัสอีกครั้ง",
        "error_backend": "เชื่อมต่อระบบหลังบ้านไม่ได้",
        "admin_title": "ผู้ดูแลระบบ",
        "admin_caption": "การรีเซ็ตจะเริ่มเกมใหม่และล้างประวัติทั้งหมดอย่างถาวร",
        "admin_key_label": "รหัสผู้ดูแล",
        "reset_button": "🔁 รีเซ็ตเกม",
        "reset_success": "รีเซ็ตเกมแล้ว เริ่มรอบใหม่ที่สุ่มใหม่เรียบร้อย",
        "reset_error": "รหัสผู้ดูแลไม่ถูกต้อง",
        "lang_toggle": "🇬🇧 English",
    },
}

if "lang" not in st.session_state:
    st.session_state.lang = "en"

lang = st.session_state.lang
t = STRINGS[lang]

# -------------------------------------------------------------------- nav --
st.sidebar.title(t["app_title"])

if st.sidebar.button(t["lang_toggle"], use_container_width=True):
    st.session_state.lang = "th" if lang == "en" else "en"
    st.rerun()

page = st.sidebar.radio(
    "Navigate",
    [t["nav_draw"], t["nav_history"], t["nav_admin"]],
    label_visibility="collapsed",
)

try:
    stats = api_stats()
    st.sidebar.markdown("---")
    st.sidebar.caption(f"{t['sidebar_chars']}: {stats['total_characters']}")
    st.sidebar.caption(f"{t['sidebar_drawn']}: {stats['total_drawn']}")
    st.sidebar.caption(f"{t['sidebar_left']}: {stats['remaining_in_round']}")
except requests.exceptions.RequestException:
    st.sidebar.warning(t["backend_warning"])

# ------------------------------------------------------------- draw page --
if page == t["nav_draw"]:
    st.title(t["draw_title"])
    st.caption(t["draw_caption"])

    if "last_draw" not in st.session_state:
        st.session_state.last_draw = None

    if st.session_state.last_draw is None:
        if st.button(t["draw_button"], use_container_width=True):
            try:
                result = api_draw()
                st.session_state.last_draw = result
                st.rerun()
            except requests.exceptions.RequestException:
                st.error(t["draw_error"])
    else:
        d = st.session_state.last_draw
        role, desc, name = localized(d["character"], lang)
        st.markdown(
            render_card(role, desc, order=d["order"], code=d["code"], name=name),
            unsafe_allow_html=True,
        )
        st.caption(t["save_code_caption"])
        st.write("")
        if st.button(t["next_person_button"], use_container_width=True):
            st.session_state.last_draw = None
            st.rerun()

# ---------------------------------------------------------- history page --
elif page == t["nav_history"]:
    st.title(t["history_title"])
    st.caption(t["history_caption"])

    try:
        history = api_history()
    except requests.exceptions.RequestException:
        history = []
        st.error(t["error_backend"])

    if history:
        chips = "".join(f"<span class='order-chip'>#{h['order']}</span>" for h in history)
        st.markdown(chips, unsafe_allow_html=True)
    else:
        st.info(t["no_draws"])

    st.write("")
    st.subheader(t["recover_subheader"])
    col1, col2 = st.columns([1, 2])
    with col1:
        order_input = st.number_input(t["draw_number_label"], min_value=1, step=1)
    with col2:
        code_input = st.text_input(t["code_label"], max_chars=12, placeholder="e.g. TIGER").upper()

    if st.button(t["reveal_button"]):
        try:
            char = api_reveal(int(order_input), code_input)
        except requests.exceptions.RequestException:
            char = None
            st.error(t["error_backend"])
        else:
            if char:
                role, desc, name = localized(char, lang)
                st.markdown(render_card(role, desc, name=name), unsafe_allow_html=True)
            else:
                st.error(t["reveal_error"])

# ------------------------------------------------------------ admin page --
else:
    st.title(t["admin_title"])
    st.caption(t["admin_caption"])

    admin_key = st.text_input(t["admin_key_label"], type="password")
    if st.button(t["reset_button"], type="primary"):
        result = api_reset(admin_key)
        if result:
            st.success(f"{t['reset_success']} ({result['total_characters']} characters loaded)")
            st.session_state.last_draw = None
        else:
            st.error(t["reset_error"])
