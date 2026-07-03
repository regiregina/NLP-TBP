import streamlit as st
import os
from RAG import PKKMB_QA

# KONFIGURASI HALAMAN

st.set_page_config(page_title="PKKMB FATISDA AI", layout="wide")

# PALET WARNA BARU: retro hand-drawn craft (cream/olive/biru muda/merah)

COLOR_CREAM = "#F6EFDC"
COLOR_STRIPE_OLIVE = "#ABA36B"
COLOR_STRIPE_BLUE = "#CBE1E3"
COLOR_ACCENT_RED = "#C1392B"
COLOR_TEXT_DARK = "#3A2A18"
COLOR_BORDER_DARK = "#3A2A18"
COLOR_USER_BUBBLE = "#FFFFFF"
COLOR_BOT_BUBBLE = "#CBE1E3"

# CSS

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Mountains+of+Christmas:wght@400;700&family=Patrick+Hand&family=Poppins:wght@400;500;600&display=swap');

#MainMenu {{ visibility: hidden !important; }}
footer {{ display: none !important; }}
header[data-testid="stHeader"] {{ display: none !important; }}
[data-testid="stToolbar"] {{ display: none !important; visibility: hidden !important; }}
[data-testid="stDecoration"] {{ display: none !important; }}

.stApp{{
    background:
        repeating-linear-gradient(
            90deg,
            {COLOR_STRIPE_BLUE} 0px, {COLOR_STRIPE_BLUE} 70px,
            {COLOR_STRIPE_OLIVE} 70px, {COLOR_STRIPE_OLIVE} 140px
        ) !important;
}}

/* Cegah browser "scroll anchoring" bikin halaman auto-lompat
   pas tinggi konten berubah (misal waktu panel Tips dibuka/tutup) */
html, body, .stApp, [data-testid="stAppViewContainer"]{{
    overflow-anchor:none;
}}

* {{
    font-family:'Poppins', sans-serif;
}}

.block-container{{
    padding-top:90px;
    padding-bottom:9rem;
    max-width:820px;
}}

/* ---------- Nav bar full-bleed (logo) ---------- */

.nav-bar{{
    position:fixed;
    top:0;
    left:0;
    width:100%;
    z-index:998;
    background:{COLOR_CREAM};
    padding:18px 40px;
    display:flex;
    align-items:center;
    border-bottom:3px solid {COLOR_BORDER_DARK};
}}

.nav-logo{{
    font-family:'Mountains of Christmas', cursive;
    font-weight:700;
    font-size:26px;
    color:{COLOR_ACCENT_RED};
}}

/* ---------- Kartu kertas (hero, saat belum ada chat) ---------- */

.hero-wrap{{
    display:flex;
    align-items:center;
    justify-content:center;
}}

/* min-height cuma dipaksa di sini, saat class .hero-empty ikut
   dipasang (state: belum ada chat DAN panel Tips lagi ketutup) */
.hero-wrap.hero-empty{{
    min-height:45vh;
}}

.paper-card{{
    background:{COLOR_CREAM};
    border:2.5px solid {COLOR_BORDER_DARK};
    border-radius:18px;
    box-shadow:8px 8px 0px rgba(58,42,24,0.25);
    padding:44px 52px;
    text-align:center;
    max-width:480px;
}}

.app-title{{
    font-family:'Mountains of Christmas', cursive;
    font-weight:700;
    color:{COLOR_TEXT_DARK};
    font-size:46px;
    letter-spacing:0px;
    margin-bottom:10px;
    line-height:1.1;
}}

.app-subtitle{{
    font-family:'Mountains of Christmas', cursive;
    font-weight:700;
    color:{COLOR_TEXT_DARK};
    opacity:0.85;
    font-size:20px;
    margin-bottom:18px;
}}

.empty-hint{{
    font-family:'Mountains of Christmas', cursive;
    font-weight:700;
    color:{COLOR_ACCENT_RED};
    font-size:19px;
}}

/* ---------- Judul compact saat chat sudah berjalan ----------
    Sebelumnya teks ini langsung nempel di atas background garis-garis
    tanpa alas, jadi "nyaru"/susah kebaca. Sekarang dikasih pita
   cream solid di belakangnya. */

.title-compact{{
    text-align:center;
    padding:14px 20px;
    margin-bottom:20px;
    background:{COLOR_CREAM};
    border:2px solid {COLOR_BORDER_DARK};
    border-radius:14px;
    box-shadow:5px 5px 0px rgba(58,42,24,0.2);
}}

.title-compact .app-title{{
    font-size:26px;
    margin-bottom:4px;
}}

.title-compact .app-subtitle{{
    font-size:14px;
    margin-bottom:0;
}}

/* ---------- Baris Tombol Tips & Reset: fixed, berdampingan ----------
    Perbaikan dari versi sebelumnya: nth-of-type di div.stButton gak
    reliable karena tiap st.button() dibungkus container-nya sendiri
    (jadi masing-masing selalu "urutan ke-1" relatif ke parent-nya
    sendiri -> keduanya numpuk di titik yang sama).
    Sekarang yang di-fixed itu BARISNYA (stHorizontalBlock, dari
    st.columns), bukan tombolnya satu-satu -- di dalam baris itu
    flexbox otomatis nyusun tombolnya berdampingan. */

div[data-testid="stHorizontalBlock"]{{
    position:fixed;
    top:14px;
    right:28px;
    z-index:999;
    width:auto !important;
    gap:10px;
}}

div[data-testid="stHorizontalBlock"] div[data-testid="column"]{{
    width:auto !important;
    flex:0 0 auto !important;
    min-width:0 !important;
}}

div.stButton > button{{
    border-radius:10px;
    border:2px solid {COLOR_BORDER_DARK};
    background:{COLOR_CREAM};
    color:{COLOR_TEXT_DARK};
    font-family:'Patrick Hand', cursive;
    font-weight:400;
    font-size:15px;
    padding:6px 16px;
    white-space:nowrap;
    transition:transform 0.15s ease;
}}

div.stButton > button:hover{{
    transform:translateY(-1px);
    color:{COLOR_ACCENT_RED};
    border-color:{COLOR_ACCENT_RED};
}}

/* ---------- Panel "Tips Bertanya" ---------- */

.tips-card{{
    background:{COLOR_CREAM};
    border:2.5px solid {COLOR_BORDER_DARK};
    border-radius:16px;
    box-shadow:6px 6px 0px rgba(58,42,24,0.2);
    padding:24px 28px;
    margin-bottom:22px;
}}

.tips-card h4{{
    font-family:'Mountains of Christmas', cursive;
    font-weight:700;
    font-size:24px;
    color:{COLOR_TEXT_DARK};
    margin:0 0 10px 0;
}}

.tips-card p{{
    font-size:14px;
    color:{COLOR_TEXT_DARK};
    margin:0 0 6px 0;
    font-weight:600;
}}

.tips-card ul{{
    margin:0 0 14px 0;
    padding-left:22px;
}}

.tips-card ul:last-child{{
    margin-bottom:0;
}}

.tips-card li{{
    font-size:14px;
    color:{COLOR_TEXT_DARK};
    margin-bottom:4px;
    line-height:1.4;
}}

/* ---------- Bubble chat ---------- */

.user-box{{
    background:{COLOR_USER_BUBBLE};
    color:{COLOR_TEXT_DARK};
    padding:14px 16px;
    border-radius:16px 16px 4px 16px;
    font-size:15px;
    line-height:1.5;
    border:2px solid {COLOR_BORDER_DARK};
}}

.bot-box{{
    background:{COLOR_BOT_BUBBLE};
    color:{COLOR_TEXT_DARK};
    padding:14px 16px;
    border-radius:16px 16px 16px 4px;
    font-size:15px;
    line-height:1.5;
    border:2px solid {COLOR_BORDER_DARK};
}}

.ref{{
    font-family:'Patrick Hand', cursive;
    font-size:0.95em;
    color:{COLOR_TEXT_DARK};
    opacity:0.7;
    margin-top:10px;
}}

div[data-testid="stChatMessage"]{{
    background:transparent !important;
    padding:6px 0 !important;
}}

/* ---------- Chat input (bagian bawah layar) ---------- */

div[data-testid="stBottom"]{{
    background:{COLOR_STRIPE_OLIVE} !important;
    box-shadow:0 -6px 0px rgba(58,42,24,0.15);
}}

div[data-testid="stBottom"] > div{{
    background:transparent !important;
}}

div[data-testid="stBottomBlockContainer"]{{
    background:transparent !important;
    max-width:820px;
    padding-top:12px;
    padding-bottom:16px;
}}

div[data-testid="stChatInput"]{{
    background:{COLOR_CREAM} !important;
    border:2.5px solid {COLOR_BORDER_DARK} !important;
    border-radius:14px;
}}

div[data-testid="stChatInput"] textarea{{
    background:{COLOR_CREAM} !important;
    color:{COLOR_TEXT_DARK} !important;
}}

div[data-testid="stChatInput"] textarea::placeholder{{
    color:{COLOR_TEXT_DARK};
    opacity:0.5;
}}

div[data-testid="stChatInput"] button{{
    background:{COLOR_ACCENT_RED} !important;
    border-radius:8px !important;
}}

div[data-testid="stChatInput"] button svg{{
    fill:#FFFFFF !important;
}}

</style>

<div class='nav-bar'><span class='nav-logo'>pkkmb fatisda ai</span></div>
""", unsafe_allow_html=True)

# INISIALISASI BOT & STATE

if "bot" not in st.session_state:
    st.session_state.bot = PKKMB_QA(api_key=os.getenv("GROQ_API_KEY"))
    st.session_state.bot.load_documents(".")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "show_tips" not in st.session_state:
    st.session_state.show_tips = False

# TOMBOL TIPS & RESET 

tips_btn_col, reset_btn_col = st.columns(2)
with tips_btn_col:
    if st.button("💡 tips"):
        st.session_state.show_tips = not st.session_state.show_tips
with reset_btn_col:
    if st.button("🔄 reset"):
        st.session_state.messages = []
        st.session_state.bot.reset_history()
        st.rerun()

# PANEL TIPS BERTANYA

if st.session_state.show_tips:
    st.markdown(
        """
        <div class='tips-card'>
            <h4>💡 Tips Bertanya</h4>
            <p>Agar chatbot memberikan jawaban yang lebih akurat:</p>
            <ul>
                <li>Gunakan pertanyaan yang spesifik.</li>
                <li>Sebutkan topik yang ingin dicari.</li>
                <li>Hindari pertanyaan yang terlalu umum.</li>
            </ul>
            <p>Contoh pertanyaan:</p>
            <ul>
                <li>Bagaimana ketentuan seragam PKKMB?</li>
                <li>Apa saja perlengkapan yang wajib dibawa?</li>
                <li>Bagaimana cara pembayaran UKT melalui BNI?</li>
                <li>Berapa total SKS yang harus diselesaikan?</li>
                <li>Apa syarat mengajukan cuti kuliah?</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

# HERO: kartu kertas (kosong) ATAU judul compact (sudah chat)

if not st.session_state.messages:
    hero_class = "hero-wrap" if st.session_state.show_tips else "hero-wrap hero-empty"
    st.markdown(
        f"""
        <div class='{hero_class}'>
            <div class='paper-card'>
                <div class='app-title'>tanya di sini!</div>
                <div class='app-subtitle'>Asisten AI buat jawab pertanyaan seputar PKKMB FATISDA</div>
                <div class='empty-hint'>Ketik pertanyaan kamu di bawah ini ya</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        """
        <div class='title-compact'>
            <div class='app-title'>tanya di sini!</div>
            <div class='app-subtitle'>Asisten AI buat jawab pertanyaan seputar PKKMB FATISDA</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# FUNGSI BANTU: PENANGKAPAN RESPONS BACKEND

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

# RENDER RIWAYAT CHAT

for msg in st.session_state.messages:
    render_message(msg["role"], msg["content"], msg.get("sources"))

# INPUT CHAT

if prompt := st.chat_input("Ketik pertanyaan..."):
    process_question(prompt)
    st.rerun()