
import json
import re
from pathlib import Path

KNOWLEDGE_PATH = Path(__file__).parent / "knowledge_base" / "knowledge.json"


def normalize_text(text):
    text = str(text).lower().strip()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def is_address_question(question):
    text = normalize_text(question)

    location_words = [
        "alamat",
        "lokasi",
        "letak",
        "gedung",
        "tempat",
        "dimana",
        "di mana"
    ]

    informatics_words = [
        "jurusan teknik informatika",
        "teknik informatika",
        "jurusan informatika",
        "prodi informatika",
        "program studi informatika"
    ]

    has_location = any(word in text for word in location_words)
    has_informatics = any(word in text for word in informatics_words)

    return has_location and has_informatics


def load_knowledge():
    with open(KNOWLEDGE_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def search_knowledge(question, intent=None):
    data = load_knowledge()

    question_normalized = normalize_text(question)

    best_result = None
    highest_score = 0

    address_question = is_address_question(question)

    for item in data.get("informasi", []):

        keywords = item.get("keywords", [])
        topic = normalize_text(item.get("topik", ""))

        score = 0

        # Pencocokan keyword biasa
        for keyword in keywords:

            keyword_normalized = normalize_text(keyword)

            if len(keyword_normalized) <= 2:
                continue

            pattern = r"\b" + re.escape(keyword_normalized) + r"\b"

            if re.search(pattern, question_normalized):
                word_count = len(keyword_normalized.split())
                score += (word_count * 10) + len(keyword_normalized)

        # Pencocokan khusus pertanyaan alamat
        # Diarahkan ke entri alamat, bukan profil jurusan.
        is_address_item = (
            "alamat" in topic
            or "lokasi" in topic
            or any(
                "alamat" in normalize_text(keyword)
                for keyword in keywords
            )
        )

        if address_question and is_address_item:
            score += 100

        # Bonus intent jika tersedia
        if intent and item.get("intent") == intent and score > 0:
            score += 2

        if score > highest_score:
            highest_score = score
            best_result = item

    if best_result is None or highest_score < 10:
        return None

    return {
        "topik": best_result.get("topik", "Informasi Jurusan"),
        "jawaban": best_result.get("jawaban", ""),
        "skor": highest_score
    }
