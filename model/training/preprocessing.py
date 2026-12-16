
"""
Preprocessing untuk SpamGuard.

Tanggung jawab:
1. Membaca kamus normalisasi key_norm.csv.
2. Menormalisasi teks SMS.
3. Mengubah label dataset menjadi kelas biner:
   0 -> non_spam
   1 -> spam
   2 -> spam

Dataset mentah tidak dimodifikasi.
"""

import csv
import re
from pathlib import Path


# ============================================================
# KONFIGURASI PATH
# ============================================================

# Lokasi root proyek SpamGuard
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_DICTIONARY_PATH = (
    PROJECT_ROOT / "dataset" / "dictionaries" / "key_norm.csv"
)


# ============================================================
# PEMETAAN LABEL
# ============================================================

LABEL_MAPPING = {
    0: "non_spam",
    1: "spam",
    2: "spam",
}


def map_label(label):
    """
    Mengubah label numerik dataset menjadi kelas biner.
    """

    try:
        numeric_label = int(label)
    except (ValueError, TypeError):
        raise ValueError(f"Label tidak valid: {label!r}")

    if numeric_label not in LABEL_MAPPING:
        raise ValueError(f"Label tidak dikenal: {numeric_label}")

    return LABEL_MAPPING[numeric_label]


# ============================================================
# MEMBACA KAMUS NORMALISASI
# ============================================================

def load_normalization_dictionary(
    dictionary_path=DEFAULT_DICTIONARY_PATH
):
    """
    Membaca key_norm.csv dan menghasilkan dictionary:
    kata singkat -> kata normal.

    Spasi berlebih dan karakter baris baru dirapikan.
    """

    dictionary_path = Path(dictionary_path)

    if not dictionary_path.is_file():
        raise FileNotFoundError(
            f"File kamus tidak ditemukan: {dictionary_path}"
        )

    normalization_map = {}

    with dictionary_path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        required_columns = {"singkat", "hasil"}

        if not required_columns.issubset(reader.fieldnames or []):
            raise ValueError(
                "Kolom 'singkat' dan 'hasil' wajib tersedia "
                "di key_norm.csv."
            )

        for row_number, row in enumerate(reader, start=2):

            short_word = row["singkat"]
            normal_word = row["hasil"]

            if short_word is None or normal_word is None:
                raise ValueError(
                    f"Data kosong pada baris {row_number}."
                )

            short_word = re.sub(
                r"\s+",
                " ",
                short_word.lower()
            ).strip()

            normal_word = re.sub(
                r"\s+",
                " ",
                normal_word.lower()
            ).strip()

            if not short_word or not normal_word:
                raise ValueError(
                    f"Entri kosong pada baris {row_number}."
                )

            if short_word in normalization_map:
                raise ValueError(
                    f"Kunci duplikat ditemukan: {short_word!r}"
                )

            normalization_map[short_word] = normal_word

    if not normalization_map:
        raise ValueError("Kamus normalisasi kosong.")

    return normalization_map


# ============================================================
# MEMBUAT POLA NORMALISASI
# ============================================================

def build_normalization_pattern(normalization_map):
    """
    Membuat pola regex dengan prioritas frasa terpanjang.

    Contoh:
    'good luck' diperiksa sebelum 'good'.
    """

    if not normalization_map:
        raise ValueError("Kamus normalisasi tidak boleh kosong.")

    keys = sorted(
        normalization_map.keys(),
        key=len,
        reverse=True
    )

    patterns = []

    for key in keys:

        # Frasa dengan spasi dicocokkan menggunakan whitespace.
        escaped_key = r"\s+".join(
            re.escape(part)
            for part in key.split()
        )

        patterns.append(escaped_key)

    combined_pattern = (
        r"(?<!\w)(?:"
        + "|".join(patterns)
        + r")(?!\w)"
    )

    return re.compile(combined_pattern)


# ============================================================
# NORMALISASI TEKS SMS
# ============================================================

def normalize_text(
    text,
    normalization_map=None,
    normalization_pattern=None
):
    """
    Normalisasi teks SMS.

    - Mengubah teks menjadi lowercase.
    - Merapikan whitespace.
    - Mengganti kata berdasarkan key_norm.csv.
    - Mempertahankan angka, URL, dan tanda baca.
    """

    if not isinstance(text, str):
        raise TypeError("Teks SMS harus berupa string.")

    if normalization_map is None:
        normalization_map = load_normalization_dictionary()

    if normalization_pattern is None:
        normalization_pattern = build_normalization_pattern(
            normalization_map
        )

    text = text.lower()

    # Rapikan spasi dan karakter baris baru.
    text = re.sub(r"\s+", " ", text).strip()

    # Satu kali penggantian agar hasil normalisasi
    # tidak diproses ulang secara berantai.
    text = normalization_pattern.sub(
        lambda match: normalization_map[
            re.sub(r"\s+", " ", match.group(0)).strip()
        ],
        text
    )

    return text
