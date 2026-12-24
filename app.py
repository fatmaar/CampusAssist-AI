
import streamlit as st
import json
import html
import uuid
from pathlib import Path
from datetime import datetime
from chatbot import get_response

# =====================================================
# CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="CampusAssist AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
HISTORY_FILE = BASE_DIR / "conversation_history.json"


# =====================================================
# CONVERSATION STORAGE
# =====================================================

def load_conversations():
    if not HISTORY_FILE.exists():
        return []

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data if isinstance(data, list) else []

    except (json.JSONDecodeError, OSError):
        return []


def save_conversations():
    temp_file = HISTORY_FILE.with_suffix(".tmp")

    try:
        with open(temp_file, "w", encoding="utf-8") as file:
            json.dump(
                st.session_state.conversations,
                file,
                ensure_ascii=False,
                indent=4
            )

        temp_file.replace(HISTORY_FILE)

    except OSError as error:
        st.error(f"Gagal menyimpan riwayat: {error}")


def create_conversation():
    conversation = {
        "id": str(uuid.uuid4()),
        "title": "Percakapan Baru",
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "messages": []
    }

    st.session_state.conversations.insert(0, conversation)
    save_conversations()

    return conversation["id"]


def get_active_conversation():
    active_id = st.session_state.active_conversation_id

    for conversation in st.session_state.conversations:
        if conversation["id"] == active_id:
            return conversation

    return None


def delete_conversation(conversation_id):
    st.session_state.conversations = [
        c for c in st.session_state.conversations
        if c["id"] != conversation_id
    ]

    if st.session_state.active_conversation_id == conversation_id:
        st.session_state.active_conversation_id = None

    save_conversations()


def format_date(value):
    try:
        return datetime.fromisoformat(value).strftime("%d %b %Y")
    except (ValueError, TypeError):
        return ""


# =====================================================
# SESSION STATE
# =====================================================

if "conversations" not in st.session_state:
    st.session_state.conversations = load_conversations()

if "active_conversation_id" not in st.session_state:
    st.session_state.active_conversation_id = None

if "queued_prompt" not in st.session_state:
    st.session_state.queued_prompt = None

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None

if "total_questions" not in st.session_state:
    st.session_state.total_questions = sum(
        1
        for c in st.session_state.conversations
        for m in c.get("messages", [])
        if m.get("role") == "user"
    )


# =====================================================
# PREMIUM DESIGN SYSTEM
# =====================================================

st.html("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=DM+Mono:wght@400;500&display=swap');

:root {
    --bg: #090D19;
    --panel: #11182B;
    --panel2: #171F38;
    --purple: #9675FF;
    --purple-light: #BBA6FF;
    --text: #F5F3FF;
    --muted: #929DBA;
    --border: rgba(165, 145, 255, .16);
}

.stApp {
    background:
        radial-gradient(ellipse at 75% 0%, rgba(108, 76, 220, .14), transparent 38%),
        radial-gradient(ellipse at 5% 60%, rgba(51, 72, 160, .10), transparent 35%),
        var(--bg);
    color: var(--text);
    font-family: 'Plus Jakarta Sans', sans-serif;
}

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

header[data-testid="stHeader"] {
    background: transparent;
}

#MainMenu, footer {
    visibility: hidden;
}

.block-container {
    max-width: 1180px;
    padding-top: 1.6rem;
    padding-bottom: 7rem;
}

/* =====================================================
   SIDEBAR
===================================================== */

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #12192D, #0C1221);
    border-right: 1px solid var(--border);
}

section[data-testid="stSidebar"] > div {
    padding: 1.4rem 1rem;
}

section[data-testid="stSidebar"] * {
    color: var(--text);
}

.brand {
    display: flex;
    align-items: center;
    gap: 13px;
    padding: 12px 5px 25px;
}

.brand-icon {
    width: 49px;
    height: 49px;
    border-radius: 16px;
    background: linear-gradient(135deg, #AD94FF, #6544DB);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 24px;
    box-shadow: 0 7px 25px rgba(125, 86, 255, .3);
}

.brand-name {
    font-size: 17px;
    font-weight: 800;
}

.brand-caption {
    font-size: 9px;
    color: #929DBA;
    letter-spacing: 1.7px;
    margin-top: 4px;
}

.sidebar-label {
    color: #8490B1;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 2px;
    margin: 20px 0 12px 4px;
}

.sidebar-card {
    background: rgba(117, 93, 220, .10);
    border: 1px solid var(--border);
    border-radius: 15px;
    padding: 15px;
    margin: 10px 0;
}

.sidebar-card-title {
    color: #C5B5FF;
    font-size: 12px;
    font-weight: 800;
    margin-bottom: 8px;
}

.sidebar-card-text {
    color: #A5AEC9;
    font-size: 11px;
    line-height: 1.9;
}

.sidebar-tech {
    color: #AEB8D4;
    font-size: 11px;
    line-height: 2.1;
}

.history-date {
    color: #7E89A7;
    font-size: 10px;
    margin: -5px 0 8px 5px;
}

/* =====================================================
   BUTTONS
===================================================== */

.stButton > button {
    background: rgba(130, 102, 235, .13);
    color: #E8E1FF !important;
    border: 1px solid rgba(157, 132, 255, .22);
    border-radius: 11px;
    font-weight: 600;
    transition: all .2s ease;
}

.stButton > button:hover {
    background: rgba(144, 112, 255, .28);
    border-color: #9B7AFF;
    color: white !important;
    transform: translateY(-1px);
}

/* =====================================================
   TOP BAR
===================================================== */

.topbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 4px 0 22px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 30px;
    gap: 15px;
}

.top-eyebrow {
    color: #B59BFF;
    font-family: 'DM Mono', monospace;
    font-size: 11px;
    letter-spacing: 2px;
}

.top-subtitle {
    color: #8792B3;
    font-size: 11px;
    margin-top: 7px;
}

.online-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    border: 1px solid rgba(67, 210, 155, .2);
    background: rgba(42, 190, 132, .08);
    color: #72E4B4;
    padding: 9px 14px;
    border-radius: 30px;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    white-space: nowrap;
}

.online-dot {
    height: 7px;
    width: 7px;
    border-radius: 50%;
    background: #54E6A7;
    box-shadow: 0 0 10px #54E6A7;
}

/* =====================================================
   HERO
===================================================== */

.hero {
    text-align: center;
    padding: 35px 15px 25px;
}

.hero-icon {
    width: 82px;
    height: 82px;
    border-radius: 26px;
    background: linear-gradient(140deg, #B195FF, #7552E8);
    box-shadow: 0 12px 45px rgba(125, 88, 245, .3);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 37px;
    margin: 0 auto 25px;
}

.hero-eyebrow {
    color: #AE96FF;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 3px;
    margin-bottom: 14px;
}

.hero-title {
    color: #F8F6FF;
    font-size: clamp(29px, 4vw, 43px);
    line-height: 1.25;
    font-weight: 800;
    letter-spacing: -1.7px;
    margin: 0;
}

.hero-gradient {
    background: linear-gradient(90deg, #BBA8FF, #8B70F4, #D1B8FF);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-description {
    max-width: 570px;
    color: #9BA5C1;
    font-size: 13px;
    line-height: 1.9;
    margin: 18px auto 0;
}

/* =====================================================
   PROMPT CARDS
===================================================== */

.prompt-heading {
    color: #9DA8C7;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 2px;
    margin: 18px 0 12px;
}

.prompt-card {
    background: linear-gradient(145deg, #1C2341, #11162B);
    border: 1px solid rgba(155, 133, 255, .16);
    border-radius: 15px;
    padding: 17px;
    min-height: 90px;
    margin-bottom: 8px;
}

.prompt-card-title {
    font-size: 12px;
    color: #E5DDFF;
    font-weight: 700;
    margin-bottom: 8px;
}

.prompt-card-desc {
    font-size: 10px;
    line-height: 1.7;
    color: #929DBA;
}

/* =====================================================
   CHAT - WHATSAPP STYLE
===================================================== */

.section-title {
    font-size: 13px;
    font-weight: 800;
    color: #E8E3FF;
    margin: 8px 0 22px;
}

.chat-row {
    display: flex;
    width: 100%;
    margin: 22px 0;
}

.chat-row.ai {
    justify-content: flex-start;
}

.chat-row.user {
    justify-content: flex-end;
}

.chat-inner {
    display: flex;
    align-items: flex-start;
    gap: 11px;
    max-width: 85%;
}

.chat-row.user .chat-inner {
    flex-direction: row-reverse;
}

.chat-avatar {
    min-width: 37px;
    height: 37px;
    border-radius: 13px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 17px;
}

.avatar-ai {
    background: linear-gradient(135deg, #9676FF, #6243D2);
    box-shadow: 0 4px 16px rgba(125, 88, 245, .2);
}

.avatar-user {
    background: #202945;
    border: 1px solid rgba(165, 177, 220, .2);
}

.chat-content {
    display: flex;
    flex-direction: column;
    min-width: 0;
}

.chat-row.user .chat-content {
    align-items: flex-end;
}

.chat-name {
    font-size: 10px;
    font-weight: 800;
    color: #C5B5FF;
    margin: 2px 3px 7px;
}

.chat-row.user .chat-name {
    color: #B8C6F0;
    text-align: right;
}

.chat-bubble {
    display: inline-block;
    padding: 13px 17px;
    border-radius: 4px 17px 17px 17px;
    background: #171E34;
    border: 1px solid rgba(157, 137, 255, .13);
    color: #E7E9F5;
    font-size: 13px;
    line-height: 1.9;
    overflow-wrap: anywhere;
}

.user-bubble {
    background: linear-gradient(135deg, #5540A0, #392A72);
    border-color: rgba(184, 159, 255, .25);
    border-radius: 17px 4px 17px 17px;
    color: white;
}

.chat-meta {
    color: #75809F;
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    margin: 8px 3px 0;
}

/* =====================================================
   CHAT INPUT - WHITE BACKGROUND, BLACK TEXT
===================================================== */

[data-testid="stBottom"] {
    background: linear-gradient(
        180deg,
        rgba(9, 13, 25, 0),
        #090D19 30%
    ) !important;
}

[data-testid="stBottom"] > div {
    background: transparent !important;
}

[data-testid="stChatInput"] {
    background: #FFFFFF !important;
    border: 1px solid #D6D1E8 !important;
    border-radius: 17px !important;
    box-shadow: 0 8px 35px rgba(0, 0, 0, .25) !important;
}

[data-testid="stChatInput"] textarea,
[data-testid="stChatInput"] textarea:focus,
[data-testid="stChatInput"] textarea:hover {
    background: #FFFFFF !important;
    color: #111827 !important;
    -webkit-text-fill-color: #111827 !important;
    caret-color: #6D4AE8 !important;
    font-size: 14px !important;
    opacity: 1 !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #8991A3 !important;
    -webkit-text-fill-color: #8991A3 !important;
    opacity: 1 !important;
}

[data-testid="stChatInput"] button {
    background: #7959E8 !important;
    color: #FFFFFF !important;
    border-radius: 11px !important;
}

/* =====================================================
   FOOTER
===================================================== */

.info-strip {
    display: flex;
    justify-content: center;
    flex-wrap: wrap;
    gap: 20px;
    padding: 23px 0;
    color: #7783A2;
    font-family: 'DM Mono', monospace;
    font-size: 9px;
}

@media (max-width: 700px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .hero {
        padding-top: 20px;
    }

    .chat-inner {
        max-width: 95%;
    }

    .top-subtitle {
        max-width: 210px;
    }
}

</style>
""")


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.html("""
    <div class="brand">
        <div class="brand-icon">🎓</div>
        <div>
            <div class="brand-name">CampusAssist AI</div>
            <div class="brand-caption">INTELLIGENT CAMPUS SYSTEM</div>
        </div>
    </div>
    """)

    st.html('<div class="sidebar-label">WORKSPACE</div>')

    if st.button("＋  New Conversation", use_container_width=True):
        st.session_state.active_conversation_id = None
        st.session_state.queued_prompt = None
        st.rerun()

    st.html('<div class="sidebar-label">CONVERSATION HISTORY</div>')

    conversations = sorted(
        st.session_state.conversations,
        key=lambda c: c.get("updated_at", ""),
        reverse=True
    )

    if conversations:

        for conversation in conversations:

            cid = conversation["id"]
            title = conversation.get("title", "Percakapan Baru")
            date = format_date(conversation.get("updated_at"))

            col1, col2 = st.columns([5, 1])

            with col1:

                active = cid == st.session_state.active_conversation_id
                label = ("▸ " if active else "◦ ") + title[:27]

                if st.button(
                    label,
                    key=f"open_{cid}",
                    use_container_width=True
                ):
                    st.session_state.active_conversation_id = cid
                    st.session_state.queued_prompt = None
                    st.rerun()

                st.html(
                    f'<div class="history-date">{html.escape(date)}</div>'
                )

            with col2:

                if st.button(
                    "🗑️",
                    key=f"delete_{cid}",
                    help="Hapus percakapan"
                ):
                    delete_conversation(cid)
                    st.rerun()

    else:
        st.caption("Belum ada riwayat percakapan.")

    st.markdown("---")

    st.html("""
    <div class="sidebar-label">ABOUT CAMPUSASSIST</div>

    <div class="sidebar-card">
        <div class="sidebar-card-title">✦ Your Campus Companion</div>
        <div class="sidebar-card-text">
            Asisten virtual untuk membantu mahasiswa mendapatkan
            informasi seputar Jurusan Teknik Informatika dengan
            lebih praktis.
        </div>
    </div>

    <div class="sidebar-card">
        <div class="sidebar-card-title">TECHNOLOGY STACK</div>
        <div class="sidebar-tech">
            ◈ IndoBERT<br>
            ◈ Natural Language Processing<br>
            ◈ Intent Classification<br>
            ◈ Knowledge Base<br>
            ◈ Python & Streamlit
        </div>
    </div>
    """)

    st.markdown("---")

    st.html(f"""
    <div style="font-size:10px;color:#7783A2;line-height:2;">
        <b style="color:#B49AFF;">CAMPUSASSIST AI</b><br>
        Intelligent Campus Information System<br>
        UIN Sunan Gunung Djati Bandung<br><br>
        Total pertanyaan: {st.session_state.total_questions}
    </div>
    """)


# =====================================================
# MAIN HEADER
# =====================================================

st.html("""
<div class="topbar">
    <div>
        <div class="top-eyebrow">CAMPUSASSIST / AI WORKSPACE</div>
        <div class="top-subtitle">
            Intelligent Campus Information & Student Service Agent
        </div>
    </div>

    <div class="online-pill">
        <span class="online-dot"></span>
        SYSTEM ONLINE
    </div>
</div>
""")


# =====================================================
# ACTIVE CONVERSATION
# =====================================================

conversation = get_active_conversation()

messages = (
    conversation.get("messages", [])
    if conversation else []
)


# =====================================================
# WELCOME SCREEN
# =====================================================

if not messages:

    st.html("""
    <div class="hero">
        <div class="hero-icon">✦</div>

        <div class="hero-eyebrow">
            YOUR INTELLIGENT CAMPUS COMPANION
        </div>

        <h1 class="hero-title">
            Explore Your Campus,<br>
            <span class="hero-gradient">One Question Away.</span>
        </h1>

        <div class="hero-description">
            Halo, Mahasiswa! Selamat datang di CampusAssist AI.
            Temukan informasi akademik, fasilitas, administrasi,
            dan kegiatan Jurusan Teknik Informatika melalui
            satu asisten virtual yang cerdas.
        </div>
    </div>

    <div class="prompt-heading">
        ✦ MULAI DENGAN PERTANYAAN
    </div>
    """)

    prompts = [
        (
            "📚 Informasi Akademik",
            "Informasi seputar akademik dan perkuliahan.",
            "Bagaimana cara melihat jadwal kuliah?"
        ),
        (
            "🏢 Fasilitas Kampus",
            "Ketahui fasilitas yang tersedia di jurusan.",
            "Apa saja fasilitas yang tersedia di jurusan?"
        ),
        (
            "📄 Administrasi",
            "Temukan informasi layanan administrasi.",
            "Bagaimana cara mengurus surat keterangan mahasiswa?"
        ),
        (
            "🎯 Kegiatan Mahasiswa",
            "Cari informasi kegiatan dan aktivitas jurusan.",
            "Apakah ada kegiatan seminar di jurusan?"
        )
    ]

    columns = st.columns(2)

    for index, (title, description, prompt) in enumerate(prompts):

        with columns[index % 2]:

            st.html(f"""
            <div class="prompt-card">
                <div class="prompt-card-title">
                    {html.escape(title)}
                </div>
                <div class="prompt-card-desc">
                    {html.escape(description)}
                </div>
            </div>
            """)

            if st.button(
                "Coba pertanyaan ini  →",
                key=f"prompt_{index}",
                use_container_width=True
            ):
                st.session_state.queued_prompt = prompt
                st.rerun()

    st.html("""
    <div class="info-strip">
        <span>✦ POWERED BY INDOBERT</span>
        <span>✦ NLP TECHNOLOGY</span>
        <span>✦ CAMPUS KNOWLEDGE BASE</span>
    </div>
    """)


# =====================================================
# CHAT DISPLAY
# =====================================================

else:

    st.html(
        '<div class="section-title">💬 Conversation</div>'
    )

    for message in messages:

        role = message.get("role", "")
        content = html.escape(str(message.get("content", "")))
        content = content.replace("\n", "<br>")

        if role == "user":

            st.html(f"""
            <div class="chat-row user">
                <div class="chat-inner">
                    <div class="chat-avatar avatar-user">👤</div>

                    <div class="chat-content">
                        <div class="chat-name">YOU</div>
                        <div class="chat-bubble user-bubble">
                            {content}
                        </div>
                    </div>
                </div>
            </div>
            """)

        elif role == "assistant":

            intent = html.escape(str(message.get("intent", "")))
            confidence = message.get("confidence")

            metadata = ""

            if intent:
                metadata += f"INTENT: {intent.upper()}"

            if confidence is not None:
                metadata += f"  •  CONFIDENCE: {confidence}%"

            st.html(f"""
            <div class="chat-row ai">
                <div class="chat-inner">
                    <div class="chat-avatar avatar-ai">✦</div>

                    <div class="chat-content">
                        <div class="chat-name">CAMPUSASSIST AI</div>
                        <div class="chat-bubble">
                            {content}
                        </div>
                        <div class="chat-meta">{metadata}</div>
                    </div>
                </div>
            </div>
            """)


# =====================================================
# PROCESS QUESTION
# =====================================================

def process_question(question):

    question = question.strip()

    if not question:
        return

    # Cegah pertanyaan baru ketika masih ada proses sebelumnya
    if st.session_state.pending_question is not None:
        return

    conversation = get_active_conversation()

    # Buat percakapan baru jika belum tersedia
    if conversation is None:
        new_id = create_conversation()
        st.session_state.active_conversation_id = new_id
        conversation = get_active_conversation()

    # Simpan riwayat sebelum pertanyaan terbaru
    conversation_history = conversation["messages"].copy()

    # Tampilkan pesan pengguna terlebih dahulu
    conversation["messages"].append({
        "role": "user",
        "content": question,
        "timestamp": datetime.now().isoformat()
    })

    # Simpan pertanyaan untuk diproses setelah tampilan diperbarui
    st.session_state.pending_question = {
        "question": question,
        "history": conversation_history,
        "conversation_id": conversation["id"]
    }

    # Buat judul percakapan berdasarkan pertanyaan pertama
    first_question = next(
        (
            message["content"]
            for message in conversation["messages"]
            if message.get("role") == "user"
        ),
        "Percakapan Baru"
    )

    conversation["title"] = (
        first_question[:35] + "..."
        if len(first_question) > 35
        else first_question
    )

    conversation["updated_at"] = datetime.now().isoformat()

    st.session_state.total_questions += 1

    # Simpan riwayat
    save_conversations()


# =====================================================
# PROCESS PENDING QUESTION
# =====================================================

pending = st.session_state.pending_question

if pending is not None:

    with st.spinner("✦ CampusAssist AI sedang berpikir..."):

        try:

            # Kirim pertanyaan ke chatbot
            result = get_response(
                pending["question"],
                history=pending["history"]
            )

            answer = result.get(
                "answer",
                "Maaf, saya belum dapat memberikan jawaban."
            )

            intent = result.get("intent", "")
            confidence = result.get("confidence")

        except Exception as error:

            answer = (
                "Maaf, terjadi kesalahan saat memproses pertanyaan. "
                f"Detail: {error}"
            )

            intent = ""
            confidence = None

    # Cari percakapan yang sesuai
    target_conversation = next(
        (
            conversation
            for conversation in st.session_state.conversations
            if conversation["id"] == pending["conversation_id"]
        ),
        None
    )

    # Simpan jawaban AI
    if target_conversation is not None:

        target_conversation["messages"].append({
            "role": "assistant",
            "content": answer,
            "intent": intent,
            "confidence": confidence,
            "timestamp": datetime.now().isoformat()
        })

        target_conversation["updated_at"] = datetime.now().isoformat()

        save_conversations()

    # Bersihkan pertanyaan yang sudah diproses
    st.session_state.pending_question = None

    # Perbarui tampilan chat
    st.rerun()


# =====================================================
# CHAT INPUT
# =====================================================

user_prompt = st.chat_input(
    "Ketik pesan Anda di sini...",
    disabled=st.session_state.pending_question is not None
)

queued_prompt = st.session_state.queued_prompt


# =====================================================
# HANDLE USER INPUT
# =====================================================

if queued_prompt:

    st.session_state.queued_prompt = None

    process_question(queued_prompt)

    st.rerun()


elif user_prompt:

    process_question(user_prompt)

    st.rerun()