import streamlit as st
import os
from RAG import PKKMB_QA

# ======================================================
# KONFIGURASI HALAMAN
# ======================================================

st.set_page_config(page_title="PKKMB FATISDA AI", layout="wide")

# ======================================================
# PALET WARNA RESMI
# ======================================================
COLOR_BG_START = "#27153D"
COLOR_BG_END = "#3E828E"
COLOR_FAQ_BTN = "#F6B6B7"
COLOR_USER_BUBBLE = "#FFEBED"
COLOR_BOT_BUBBLE = "#A6C9B6"
COLOR_TEXT_DARK = "#27153D"

FAQ_QUESTIONS = [
    "Apa itu PKKMB FATISDA?",
    "Kapan jadwal pelaksanaan PKKMB?",
    "Apa saja perlengkapan yang wajib dibawa?",
    "Bagaimana ketentuan seragam PKKMB?",
]

# ======================================================
# CSS
#
# Catatan perbaikan:
# - Semua warna dibatasi HANYA pada palet resmi di atas.
# - div[data-testid="stBottom"] & turunannya dipaksa transparan
#   agar tidak ada strip hitam bawaan tema Streamlit yang muncul
#   di sekitar stChatInput / footer.
# - header/footer/menu bawaan Streamlit dihilangkan total
#   (display:none), bukan hanya disembunyikan, supaya tidak
#   menyisakan strip warna gelap kosong.
# - Bubble chat sekarang dirender DI DALAM st.chat_message,
#   sehingga tidak ada tag <div> yang bocor/terpotong antar
#   pemanggilan st.markdown (setiap pesan = satu blok HTML utuh).
# ======================================================

st.markdown(f"""
<style>

#MainMenu{{ display:none; }}
footer{{ display:none; }}
header{{ display:none; }}

.stApp{{
    background: linear-gradient(135deg, {COLOR_BG_START} 0%, {COLOR_BG_END} 100%) !important;
}}

.block-container{{
    padding-top:2rem;
    padding-bottom:7rem;
    max-width:900px;
}}

/* ---------- Judul ---------- */

.app-title{{
    text-align:center;
    color:{COLOR_USER_BUBBLE};
    font-size:32px;
    font-weight:700;
    margin-bottom:4px;
    letter-spacing:-0.3px;
}}

.app-subtitle{{
    text-align:center;
    color:{COLOR_USER_BUBBLE};
    opacity:0.75;
    font-size:14px;
    margin-bottom:20px;
}}

/* ---------- Bubble chat ---------- */

.user-box{{
    background:{COLOR_USER_BUBBLE};
    color:{COLOR_TEXT_DARK};
    padding:14px 16px;
    border-radius:16px 16px 4px 16px;
    font-size:15px;
    line-height:1.5;
}}

.bot-box{{
    background:{COLOR_BOT_BUBBLE};
    color:{COLOR_TEXT_DARK};
    padding:14px 16px;
    border-radius:16px 16px 16px 4px;
    font-size:15px;
    line-height:1.5;
}}

.ref{{
    font-size:0.8em;
    color:{COLOR_TEXT_DARK};
    opacity:0.7;
    font-style:italic;
    margin-top:10px;
    font-weight:600;
}}

/* Hilangkan background bawaan avatar/container st.chat_message
   supaya warna bubble kustom di atas yang terlihat */
div[data-testid="stChatMessage"]{{
    background:transparent !important;
    padding:4px 0 !important;
}}

/* ---------- Tombol FAQ & Reset ---------- */

div.stButton > button{{
    width:100%;
    border-radius:12px;
    border:none;
    background:{COLOR_FAQ_BTN};
    color:{COLOR_TEXT_DARK};
    font-weight:600;
    padding:10px 14px;
    transition:opacity 0.15s ease;
}}

div.stButton > button:hover{{
    opacity:0.85;
    color:{COLOR_TEXT_DARK};
}}

/* ---------- Chat input (bagian bawah layar) ---------- */

div[data-testid="stBottom"]{{
    background:transparent !important;
}}

div[data-testid="stBottom"] > div{{
    background:transparent !important;
}}

div[data-testid="stBottomBlockContainer"]{{
    background:transparent !important;
}}

div[data-testid="stChatInput"]{{
    background:#FFFFFF !important;
    border:1px solid {COLOR_USER_BUBBLE};
    border-radius:16px;
}}

div[data-testid="stChatInput"] textarea{{
    background:#FFFFFF !important;
    color:{COLOR_TEXT_DARK} !important;
}}

div[data-testid="stChatInput"] textarea::placeholder{{
    color:{COLOR_TEXT_DARK};
    opacity:0.5;
}}

div[data-testid="stChatInput"] button{{
    background:{COLOR_BG_END} !important;
}}

div[data-testid="stChatInput"] button svg{{
    fill:#FFFFFF !important;
}}

</style>
""", unsafe_allow_html=True)

# ======================================================
# INISIALISASI BOT & STATE
# ======================================================

if "bot" not in st.session_state:
    st.session_state.bot = PKKMB_QA(api_key=os.getenv("GROQ_API_KEY"))
    st.session_state.bot.load_documents(".")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

# ======================================================
# JUDUL
# ======================================================

st.markdown("<div class='app-title'>PKKMB FATISDA AI</div>", unsafe_allow_html=True)
st.markdown(
    "<div class='app-subtitle'>Tanya jawab seputar PKKMB FATISDA berbasis dokumen resmi</div>",
    unsafe_allow_html=True,
)

# ======================================================
# FUNGSI BANTU: PENANGKAPAN RESPONS BACKEND SECARA AMAN
#
# Fungsi ini TIDAK PERNAH melakukan unpacking langsung
# seperti "ans, src = bot.ask(...)". Semua kemungkinan
# bentuk hasil (tuple 2 elemen, tuple/list dengan jumlah
# lain, dict, atau string polos) ditangani secara eksplisit
# lewat isinstance/len, sehingga error
# "too many/few values to unpack" tidak akan pernah membuat
# aplikasi crash lagi, apa pun yang dikembalikan oleh backend.
# ======================================================

def safe_ask(bot, question):
    try:
        result = bot.ask(question)
    except Exception as e:
        return f"Terjadi kesalahan saat memproses pertanyaan: {e}", []

    answer = "Maaf, format respons dari sistem tidak dikenali."
    sources = []

    if isinstance(result, (tuple, list)):
        if len(result) >= 2:
            answer, sources = result[0], result[1]
        elif len(result) == 1:
            answer, sources = result[0], []
        # len(result) == 0 -> pakai default di atas
    elif isinstance(result, dict):
        answer = result.get("answer", answer)
        sources = result.get("sources", [])
    elif isinstance(result, str):
        answer, sources = result, []

    if not isinstance(answer, str):
        answer = str(answer)

    if not isinstance(sources, (list, tuple, set)):
        sources = [str(sources)] if sources else []

    sources = [str(s) for s in sources]

    return answer, sources


def render_message(role, content, sources=None):
    """Render satu pesan sebagai satu blok HTML utuh di dalam
    st.chat_message, supaya tidak ada tag <div> yang bocor."""
    avatar = "🧑" if role == "user" else "🤖"
    with st.chat_message(role, avatar=avatar):
        if role == "user":
            st.markdown(f"<div class='user-box'>{content}</div>", unsafe_allow_html=True)
        else:
            ref_html = ""
            if sources:
                refs = ", ".join(sources)
                ref_html = f"<div class='ref'>📄 Referensi: {refs}</div>"
            st.markdown(f"<div class='bot-box'>{content}{ref_html}</div>", unsafe_allow_html=True)


def process_question(question):
    with st.spinner("Mencari jawaban..."):
        answer, sources = safe_ask(st.session_state.bot, question)

    st.session_state.messages.append({"role": "user", "content": question})
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "sources": sources,
    })

# ======================================================
# TOMBOL FAQ
# ======================================================

st.markdown("<div style='margin-bottom:8px;'></div>", unsafe_allow_html=True)
faq_cols = st.columns(len(FAQ_QUESTIONS))
for col, question in zip(faq_cols, FAQ_QUESTIONS):
    with col:
        if st.button(question, key=f"faq_{question}"):
            st.session_state.pending_prompt = question

# ======================================================
# RENDER RIWAYAT CHAT
# ======================================================

for msg in st.session_state.messages:
    render_message(msg["role"], msg["content"], msg.get("sources"))

# ======================================================
# PROSES PERTANYAAN DARI TOMBOL FAQ (jika ada)
# ======================================================

if st.session_state.pending_prompt:
    question = st.session_state.pending_prompt
    st.session_state.pending_prompt = None
    process_question(question)
    st.rerun()

# ======================================================
# INPUT CHAT
# ======================================================

if prompt := st.chat_input("Ketik pertanyaan..."):
    process_question(prompt)
    st.rerun()

# ======================================================
# RESET CHAT
# ======================================================

with st.container():
    reset_col = st.columns([3, 1, 3])[1]
    with reset_col:
        if st.button("🔄 Reset Chat"):
            st.session_state.messages = []
            st.session_state.bot.reset_history()
            st.rerun()