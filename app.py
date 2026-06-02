import os
import streamlit as st
from RAG import PKKMB_QA

# ==================================
# PAGE CONFIG
# ==================================

st.set_page_config(
    page_title="PKKMB FATISDA AI",
    layout="wide"
)

# ==================================
# CSS
# ==================================

st.markdown("""
<style>

.stApp{
    background: linear-gradient(
        135deg,
        #27153D 0%,
        #3E828E 100%
    );
}

#MainMenu {visibility:hidden;}
footer {visibility:hidden;}
header {visibility:hidden;}

/* Header */

.title{
    text-align:center;
    color:#FFEBED;
    font-size:50px;
    font-weight:700;
    margin-top:20px;
}

.subtitle{
    text-align:center;
    color:#FFEBED;
    font-size:18px;
    margin-bottom:30px;
}

/* FAQ Button */

.stButton > button{
    width:100%;
    border:none;
    border-radius:15px;
    background:#F6B6B7;
    color:#27153D;
    font-weight:600;
    padding:10px;
}

/* User Chat */

.user-box{
    background:#FFEBED;
    color:#27153D;
    padding:15px;
    border-radius:16px;
    margin-bottom:10px;
}

/* Bot Chat */

.bot-box{
    background:#A6C9B6;
    color:#27153D;
    padding:15px;
    border-radius:16px;
    margin-bottom:15px;
}

</style>
""", unsafe_allow_html=True)

# ==================================
# LOAD BOT
# ==================================

@st.cache_resource
def load_bot():

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        st.error(
            "GROQ_API_KEY belum ditemukan."
        )
        st.stop()

    bot = PKKMB_QA(
        api_key=api_key
    )

    bot.load_documents(".")

    return bot


bot = load_bot()

# ==================================
# SESSION STATE
# ==================================

if "messages" not in st.session_state:
    st.session_state.messages = []

# ==================================
# HEADER
# ==================================

st.markdown(
"""
<div class='title'>
PKKMB FATISDA AI
</div>

<div class='subtitle'>
Tanyakan apa saja tentang PKKMB FATISDA
</div>
""",
unsafe_allow_html=True
)

# ==================================
# QUICK QUESTION
# ==================================

col1, col2 = st.columns(2)

with col1:
    if st.button("Dresscode"):
        st.session_state.quick_question = (
            "Apa dresscode hari pertama?"
        )

with col2:
    if st.button("Jadwal"):
        st.session_state.quick_question = (
            "Kapan PKKMB FATISDA dilaksanakan?"
        )

col3, col4 = st.columns(2)

with col3:
    if st.button("Tugas"):
        st.session_state.quick_question = (
            "Apa saja tugas PKKMB?"
        )

with col4:
    if st.button("Kelompok"):
        st.session_state.quick_question = (
            "Bagaimana pembagian kelompok?"
        )

st.markdown("<br>", unsafe_allow_html=True)

# ==================================
# CHAT HISTORY
# ==================================

for msg in st.session_state.messages:

    if msg["role"] == "user":

        st.markdown(
            f"""
            <div class='user-box'>
            {msg['content']}
            </div>
            """,
            unsafe_allow_html=True
        )

    else:

        st.markdown(
            f"""
            <div class='bot-box'>
            {msg['content']}
            </div>
            """,
            unsafe_allow_html=True
        )

# ==================================
# CHAT INPUT
# ==================================

prompt = st.chat_input(
    "Ketik pertanyaan..."
)

# ==================================
# FAQ CLICK
# ==================================

if "quick_question" in st.session_state:

    prompt = st.session_state.quick_question

    del st.session_state.quick_question

# ==================================
# PROCESS QUESTION
# ==================================

if prompt:

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.spinner("Mencari jawaban..."):

        answer = bot.ask(prompt)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    st.rerun()

# ==================================
# RESET BUTTON
# ==================================

st.markdown("<br>", unsafe_allow_html=True)

if st.button("Reset Chat"):

    st.session_state.messages = []

    bot.reset_history()

    st.rerun()