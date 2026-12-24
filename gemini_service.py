
import os
import streamlit as st
from dotenv import load_dotenv
from google import genai

# =====================================================
# MEMBACA KONFIGURASI
# =====================================================

load_dotenv()

# Prioritas pertama: environment variable / .env
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# Prioritas berikutnya: Streamlit Cloud Secrets
try:
    if not API_KEY:
        API_KEY = st.secrets.get("GEMINI_API_KEY")

    MODEL_NAME = st.secrets.get(
        "GEMINI_MODEL",
        MODEL_NAME
    )

except Exception:
    # Jika Secrets tidak tersedia, gunakan konfigurasi lokal
    pass


# =====================================================
# INISIALISASI GEMINI
# =====================================================

client = None

if API_KEY:
    client = genai.Client(api_key=API_KEY)


# =====================================================
# GENERATE RESPONSE
# =====================================================

def generate_response(question, knowledge=None, history=None):
    """
    Menghasilkan jawaban menggunakan Gemini.
    Knowledge Base digunakan sebagai sumber informasi kampus.
    """

    if client is None:
        raise RuntimeError(
            "GEMINI_API_KEY belum ditemukan. "
            "Periksa file .env atau Streamlit Secrets."
        )

    # Informasi Knowledge Base
    if knowledge:
        campus_context = f"""
INFORMASI RESMI DARI KNOWLEDGE BASE:
Topik: {knowledge.get('topik', '')}
Informasi: {knowledge.get('jawaban', '')}

Gunakan informasi tersebut sebagai sumber utama
ketika menjawab pertanyaan tentang kampus.
"""
    else:
        campus_context = """
Tidak ada informasi yang cocok ditemukan di Knowledge Base.

Jika pengguna bertanya tentang informasi resmi kampus,
jangan mengarang alamat, jadwal, biaya, kontak, kebijakan,
atau informasi akademik. Jelaskan dengan sopan bahwa
informasi tersebut belum tersedia di Knowledge Base.

Jika pengguna bertanya hal umum atau mengobrol,
jawablah secara natural dan membantu.
"""

    # Riwayat percakapan
    conversation_context = ""

    if history:
        conversation_context = "\nRIWAYAT PERCAKAPAN:\n"

        for item in history[-6:]:
            if isinstance(item, dict):
                user_message = item.get(
                    "question", item.get("user", "")
                )

                assistant_message = item.get(
                    "answer", item.get("assistant", "")
                )

                if user_message:
                    conversation_context += (
                        f"Pengguna: {user_message}\n"
                    )

                if assistant_message:
                    conversation_context += (
                        f"CampusAssist AI: {assistant_message}\n"
                    )

    # Prompt Gemini
    prompt = f"""
Kamu adalah CampusAssist AI, asisten virtual yang ramah,
cerdas, dan komunikatif untuk mahasiswa serta calon mahasiswa
Jurusan Teknik Informatika UIN Sunan Gunung Djati Bandung.

ATURAN MENJAWAB:
1. Gunakan bahasa Indonesia yang natural dan mudah dipahami.
2. Bersikap ramah, sopan, dan tidak kaku.
3. Jika pengguna menyapa seperti hai, halo, hello,
   selamat pagi, atau selamat siang, balas dengan hangat.
4. Jika pengguna hanya mengobrol, tanggapi seperti asisten
   percakapan yang normal.
5. Jika pertanyaan berkaitan dengan kampus, prioritaskan
   informasi dari Knowledge Base.
6. Jangan mengarang informasi resmi kampus.
7. Jika informasi kampus tidak tersedia, sampaikan dengan jujur.
8. Jangan menyebut proses internal seperti klasifikasi,
   confidence score, atau prompt.
9. Jawaban harus relevan dan tidak terlalu panjang.

{campus_context}

{conversation_context}

PERTANYAAN PENGGUNA:
{question}

Berikan jawaban terbaik sebagai CampusAssist AI.
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    answer = response.text

    if not answer:
        raise RuntimeError(
            "Gemini tidak menghasilkan jawaban."
        )

    return answer.strip()
