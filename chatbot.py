
import re

from classifier import predict_intent
from knowledge import search_knowledge
from gemini_service import generate_response


CONFIDENCE_THRESHOLD = 75.0


def normalize_text(text):
    text = str(text).lower().strip()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


# =====================================================
# DETEKSI SAPAAN
# =====================================================

def is_greeting(question):
    text = normalize_text(question)

    greetings = [
        "hai", "halo", "hello", "hi", "hey",
        "assalamualaikum", "assalamu alaikum",
        "selamat pagi", "selamat siang",
        "selamat sore", "selamat malam",
        "pagi", "siang", "sore", "malam"
    ]

    return any(
        text == greeting or text.startswith(greeting + " ")
        for greeting in greetings
    )


# =====================================================
# DETEKSI PERCAKAPAN UMUM
# =====================================================

def get_smalltalk_fallback(question):
    text = normalize_text(question)

    if any(phrase in text for phrase in [
        "apa kabar",
        "bagaimana kabar",
        "gimana kabar"
    ]):
        return (
            "Aku baik, terima kasih sudah bertanya! 😊 "
            "Senang bisa menemani kamu. Bagaimana kabarmu?"
        )

    if any(phrase in text for phrase in [
        "kamu siapa",
        "siapa kamu",
        "ini siapa",
        "apa itu campusassist"
    ]):
        return (
            "Aku CampusAssist AI! 👋 "
            "Asisten virtual untuk mahasiswa dan calon mahasiswa "
            "Jurusan Teknik Informatika UIN Sunan Gunung Djati Bandung. "
            "Aku bisa membantu memberikan informasi akademik, "
            "administrasi, fasilitas, kegiatan, dan informasi jurusan."
        )

    if any(phrase in text for phrase in [
        "kamu bisa apa",
        "apa yang bisa kamu lakukan",
        "bisa bantu apa",
        "fitur kamu apa"
    ]):
        return (
            "Aku bisa membantu kamu mencari informasi seputar "
            "Jurusan Teknik Informatika UIN Sunan Gunung Djati Bandung. "
            "Kamu bisa bertanya tentang akademik, administrasi, "
            "fasilitas, kegiatan mahasiswa, dan informasi jurusan lainnya."
        )

    if is_greeting(question):
        return (
            "Halo! 👋 Selamat datang di CampusAssist AI. "
            "Ada yang bisa aku bantu hari ini?"
        )

    return None


# =====================================================
# MEMBACA RIWAYAT PERCAKAPAN
# =====================================================

def get_message_content(message):
    if not isinstance(message, dict):
        return ""

    return (
        message.get("content")
        or message.get("answer")
        or message.get("message")
        or ""
    )


def get_message_role(message):
    if not isinstance(message, dict):
        return ""

    role = message.get("role", "")

    if role:
        return role.lower()

    if message.get("answer") or message.get("assistant"):
        return "assistant"

    if message.get("question") or message.get("user"):
        return "user"

    return ""


def get_last_assistant_message(history):
    if not history:
        return ""

    for message in reversed(history):
        role = get_message_role(message)

        if role in ["assistant", "ai", "bot"]:
            return get_message_content(message)

    return ""


# =====================================================
# DETEKSI JAWABAN LANJUTAN
# =====================================================

def get_followup_response(question, history):
    text = normalize_text(question)

    affirmations = [
        "ada",
        "iya",
        "ya",
        "tentu",
        "boleh",
        "mau",
        "masih ada",
        "ada dong"
    ]

    if text not in affirmations:
        return None

    previous_answer = get_last_assistant_message(history).lower()

    invitation_phrases = [
        "ada hal lain",
        "ada yang bisa saya bantu",
        "ada yang bisa aku bantu",
        "ingin kamu ketahui",
        "ingin kamu tanyakan",
        "ada informasi",
        "ada pertanyaan"
    ]

    if any(
        phrase in previous_answer
        for phrase in invitation_phrases
    ):
        return (
            "Tentu! 😊 Apa yang ingin kamu ketahui? "
            "Aku siap membantu menjawab pertanyaanmu seputar "
            "Jurusan Teknik Informatika UIN Sunan Gunung Djati Bandung."
        )

    return None


# =====================================================
# FUNGSI UTAMA CHATBOT
# =====================================================

def get_response(question, history=None):

    question = question.strip()
    history = history or []

    if not question:
        return {
            "question": question,
            "intent": "lainnya",
            "confidence": 0.0,
            "answer": "Silakan tuliskan pertanyaan terlebih dahulu.",
            "status": "empty"
        }

    # 1. Periksa jawaban lanjutan
    followup_answer = get_followup_response(question, history)

    if followup_answer:
        return {
            "question": question,
            "intent": "percakapan",
            "confidence": 100.0,
            "answer": followup_answer,
            "status": "success"
        }

    # 2. Deteksi sapaan
    greeting = is_greeting(question)

    if greeting:
        intent = "sapaan"
        confidence = 100.0
        knowledge = None

    else:
        # 3. Klasifikasi menggunakan IndoBERT
        prediction = predict_intent(question)

        intent = prediction["intent"]
        confidence = prediction["confidence"]

        # 4. Cari informasi di Knowledge Base
        knowledge = search_knowledge(question, intent)

    # 5. Kirim pertanyaan ke Gemini
    try:
        answer = generate_response(
            question=question,
            knowledge=knowledge,
            history=history
        )

        return {
            "question": question,
            "intent": intent,
            "confidence": confidence,
            "answer": answer,
            "topic": knowledge["topik"] if knowledge else None,
            "status": "success"
        }

    except Exception as error:
        print("Gemini Error:", error)

    # 6. Jika Gemini gagal, prioritaskan jawaban Knowledge Base
    if knowledge and knowledge.get("jawaban"):
        return {
            "question": question,
            "intent": intent,
            "confidence": confidence,
            "answer": knowledge["jawaban"],
            "topic": knowledge["topik"],
            "status": "fallback"
        }

    # 7. Jika Gemini gagal, gunakan jawaban percakapan
    smalltalk_answer = get_smalltalk_fallback(question)

    if smalltalk_answer:
        return {
            "question": question,
            "intent": intent,
            "confidence": confidence,
            "answer": smalltalk_answer,
            "status": "fallback"
        }

    # 8. Fallback untuk pertanyaan lainnya
    if confidence < CONFIDENCE_THRESHOLD:
        fallback_answer = (
            "Maaf, aku belum memahami maksud pertanyaanmu. "
            "Boleh dijelaskan dengan kalimat yang lebih spesifik?"
        )
    else:
        fallback_answer = (
            "Maaf, informasi tersebut belum tersedia dalam "
            "Knowledge Base CampusAssist AI. "
            "Silakan periksa website resmi "
            "https://if.uinsgd.ac.id/."
        )

    return {
        "question": question,
        "intent": intent,
        "confidence": confidence,
        "answer": fallback_answer,
        "status": "fallback"
    }


# =====================================================
# TEST CHATBOT MELALUI TERMINAL
# =====================================================

if __name__ == "__main__":

    print("\n===== CAMPUSASSIST AI =====")
    print("Ketik 'keluar' untuk mengakhiri percakapan.\n")

    conversation_history = []

    while True:

        question = input("Anda: ")

        if question.lower().strip() == "keluar":
            print("CampusAssist AI: Terima kasih!")
            break

        result = get_response(
            question,
            history=conversation_history
        )

        print("\nCAMPUSASSIST AI:")
        print(result["answer"])

        print(
            f"\nIntent: {result['intent']} "
            f"| Confidence: {result['confidence']}%"
        )

        print(f"Status: {result['status']}")
        print("-" * 60)

        conversation_history.append({
            "role": "user",
            "content": question
        })

        conversation_history.append({
            "role": "assistant",
            "content": result["answer"]
        })
