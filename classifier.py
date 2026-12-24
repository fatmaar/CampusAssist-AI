
import torch
import torch.nn.functional as F
from transformers import AutoTokenizer, AutoModelForSequenceClassification

# =====================================================
# KONFIGURASI MODEL
# =====================================================

MODEL_ID = "fatmar1/campusassist-indobert"

# Deteksi perangkat secara otomatis
DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

print(f"Perangkat yang digunakan: {DEVICE}")
print(f"Memuat model dari Hugging Face: {MODEL_ID}")

# =====================================================
# MEMUAT TOKENIZER
# =====================================================

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_ID
)

# =====================================================
# MEMUAT MODEL INDOBERT
# =====================================================

model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_ID
)

model.to(DEVICE)
model.eval()

print("Model IndoBERT berhasil dimuat!")


# =====================================================
# PREDIKSI INTENT
# =====================================================

def predict_intent(text):

    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=64
    )

    inputs = {
        key: value.to(DEVICE)
        for key, value in inputs.items()
    }

    with torch.no_grad():
        outputs = model(**inputs)
        probabilities = F.softmax(
            outputs.logits,
            dim=1
        )

    confidence, predicted_class = torch.max(
        probabilities,
        dim=1
    )

    label = model.config.id2label[
        predicted_class.item()
    ]

    return {
        "text": text,
        "intent": label,
        "confidence": round(
            confidence.item() * 100, 2
        )
    }


# =====================================================
# PENGUJIAN SEDERHANA
# =====================================================

if __name__ == "__main__":

    pertanyaan = [
        "Bagaimana cara melihat jadwal kuliah?",
        "Apakah tersedia laboratorium komputer?",
        "Bagaimana cara mengurus surat keterangan mahasiswa?",
        "Apakah ada kegiatan seminar di jurusan?"
    ]

    print("\n===== HASIL PREDIKSI =====")

    for pertanyaan_user in pertanyaan:

        hasil = predict_intent(pertanyaan_user)

        print("\nPertanyaan:", hasil["text"])
        print("Kategori:", hasil["intent"])
        print(
            "Confidence:",
            str(hasil["confidence"]) + "%"
        )
