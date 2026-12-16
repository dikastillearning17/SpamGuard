
"""
SpamGuard - Model Training

Algoritma:
- TF-IDF
- Multinomial Naive Bayes

Kelas:
- non_spam
- spam

Pembagian data:
- 80% training
- 20% testing
"""

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score,
)

from model.training.preprocessing import (
    load_normalization_dictionary,
    build_normalization_pattern,
    normalize_text,
    map_label,
)


# ============================================================
# PATH
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATASET_PATH = (
    PROJECT_ROOT / "dataset" / "raw" / "dataset_sms_spam_v1.csv"
)

DICTIONARY_PATH = (
    PROJECT_ROOT / "dataset" / "dictionaries" / "key_norm.csv"
)

ARTIFACT_DIR = PROJECT_ROOT / "model" / "artifacts"
EVALUATION_DIR = PROJECT_ROOT / "model" / "evaluation"

MODEL_PATH = ARTIFACT_DIR / "spamguard_model.joblib"
VECTORIZER_PATH = ARTIFACT_DIR / "tfidf_vectorizer.joblib"
DICTIONARY_COPY_PATH = ARTIFACT_DIR / "key_norm.csv"
METADATA_PATH = ARTIFACT_DIR / "metadata.json"
METRICS_PATH = EVALUATION_DIR / "metrics.json"


# ============================================================
# KONFIGURASI TRAINING
# ============================================================

RANDOM_STATE = 42
TEST_SIZE = 0.20

TFIDF_CONFIG = {
    "ngram_range": (1, 2),
    "min_df": 1,
    "max_df": 1.0,
    "sublinear_tf": True,
    "strip_accents": None,
}

NAIVE_BAYES_CONFIG = {
    "alpha": 1.0,
}


# ============================================================
# PERSIAPAN DATASET
# ============================================================

def load_dataset():

    if not DATASET_PATH.is_file():
        raise FileNotFoundError(
            f"Dataset tidak ditemukan: {DATASET_PATH}"
        )

    data = pd.read_csv(DATASET_PATH)

    required_columns = {"teks", "label"}

    if not required_columns.issubset(data.columns):
        raise ValueError(
            "Dataset harus memiliki kolom 'teks' dan 'label'."
        )

    if data["teks"].isna().any():
        raise ValueError("Dataset memiliki teks kosong.")

    if data["label"].isna().any():
        raise ValueError("Dataset memiliki label kosong.")

    data["teks"] = data["teks"].astype(str)

    if (data["teks"].str.strip() == "").any():
        raise ValueError("Dataset memiliki teks kosong.")

    # Pastikan label valid sebelum pemetaan.
    data["target"] = data["label"].apply(map_label)

    # Hapus duplikat teks, pertahankan kemunculan pertama.
    original_count = len(data)

    data = data.drop_duplicates(
        subset=["teks"],
        keep="first"
    ).reset_index(drop=True)

    duplicate_count = original_count - len(data)

    print(f"Data awal       : {original_count}")
    print(f"Duplikat dibuang: {duplicate_count}")
    print(f"Data digunakan  : {len(data)}")

    return data


# ============================================================
# PREPROCESSING
# ============================================================

def preprocess_dataset(data):

    dictionary = load_normalization_dictionary(
        DICTIONARY_PATH
    )

    pattern = build_normalization_pattern(dictionary)

    processed_texts = [
        normalize_text(text, dictionary, pattern)
        for text in data["teks"]
    ]

    if any(not text.strip() for text in processed_texts):
        raise ValueError(
            "Terdapat teks kosong setelah preprocessing."
        )

    return processed_texts, dictionary


# ============================================================
# TRAINING DAN EVALUASI
# ============================================================

def train():

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    EVALUATION_DIR.mkdir(parents=True, exist_ok=True)

    print("\n========== LOAD DATASET ==========")

    data = load_dataset()

    print("\nDistribusi kelas:")
    print(data["target"].value_counts())

    print("\n========== PREPROCESSING ==========")

    X, dictionary = preprocess_dataset(data)
    y = data["target"]

    print(f"Jumlah kamus normalisasi: {len(dictionary)}")

    print("\n========== SPLIT DATA ==========")

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y,
    )

    print(f"Data training: {len(X_train)}")
    print(f"Data testing : {len(X_test)}")

    print("\nDistribusi training:")
    print(y_train.value_counts())

    print("\nDistribusi testing:")
    print(y_test.value_counts())

    print("\n========== TF-IDF ==========")

    vectorizer = TfidfVectorizer(
        **TFIDF_CONFIG
    )

    # Fit hanya pada data training.
    X_train_vectorized = vectorizer.fit_transform(X_train)

    # Testing hanya menggunakan transform.
    X_test_vectorized = vectorizer.transform(X_test)

    print(
        "Jumlah fitur TF-IDF:",
        len(vectorizer.get_feature_names_out())
    )

    print("\n========== MULTINOMIAL NAIVE BAYES ==========")

    model = MultinomialNB(
        **NAIVE_BAYES_CONFIG
    )

    model.fit(X_train_vectorized, y_train)

    predictions = model.predict(X_test_vectorized)

    print("Training selesai.")

    # ========================================================
    # EVALUASI
    # ========================================================

    print("\n========== EVALUASI MODEL ==========")

    accuracy = accuracy_score(y_test, predictions)

    precision = precision_score(
        y_test,
        predictions,
        pos_label="spam",
        zero_division=0,
    )

    recall = recall_score(
        y_test,
        predictions,
        pos_label="spam",
        zero_division=0,
    )

    f1 = f1_score(
        y_test,
        predictions,
        pos_label="spam",
        zero_division=0,
    )

    report = classification_report(
        y_test,
        predictions,
        labels=["non_spam", "spam"],
        output_dict=True,
        zero_division=0,
    )

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=["non_spam", "spam"],
    )

    print(f"Accuracy : {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall   : {recall:.4f}")
    print(f"F1-score : {f1:.4f}")

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            predictions,
            labels=["non_spam", "spam"],
            zero_division=0,
        )
    )

    print("Confusion Matrix:")
    print(matrix)

    # ========================================================
    # SIMPAN ARTEFAK
    # ========================================================

    print("\n========== SIMPAN ARTEFAK ==========")

    joblib.dump(model, MODEL_PATH)
    joblib.dump(vectorizer, VECTORIZER_PATH)

    # Salin kamus agar nantinya dapat digunakan AI Service.
    shutil.copy2(
        DICTIONARY_PATH,
        DICTIONARY_COPY_PATH
    )

    metadata = {
        "model_name": "SpamGuard",
        "algorithm": "Multinomial Naive Bayes",
        "vectorizer": "TF-IDF",
        "classes": ["non_spam", "spam"],
        "original_label_mapping": {
            "0": "non_spam",
            "1": "spam",
            "2": "spam",
        },
        "dataset_rows_original": 1143,
        "dataset_rows_used": len(data),
        "train_rows": len(X_train),
        "test_rows": len(X_test),
        "random_state": RANDOM_STATE,
        "test_size": TEST_SIZE,
        "tfidf_config": {
            **TFIDF_CONFIG,
            "ngram_range": list(TFIDF_CONFIG["ngram_range"]),
        },
        "naive_bayes_config": NAIVE_BAYES_CONFIG,
        "normalization_dictionary_entries": len(dictionary),
        "created_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
    }

    with METADATA_PATH.open(
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            metadata,
            file,
            indent=4,
            ensure_ascii=False,
        )

    metrics = {
        "accuracy": float(accuracy),
        "precision_spam": float(precision),
        "recall_spam": float(recall),
        "f1_spam": float(f1),
        "classification_report": report,
        "confusion_matrix": matrix.tolist(),
        "confusion_matrix_labels": [
            "non_spam",
            "spam",
        ],
    }

    with METRICS_PATH.open(
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            metrics,
            file,
            indent=4,
            ensure_ascii=False,
        )

    print("\nArtefak berhasil disimpan:")
    print(MODEL_PATH)
    print(VECTORIZER_PATH)
    print(DICTIONARY_COPY_PATH)
    print(METADATA_PATH)
    print(METRICS_PATH)


if __name__ == "__main__":
    train()
