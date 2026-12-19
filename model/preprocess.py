import csv, re

def load_normalizer(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {r["singkat"].strip().lower(): r["hasil"].strip().lower() for r in csv.DictReader(f)}

def normalize_text(text, normalizer=None):
    t = str(text).lower()
    t = re.sub(r"https?://\S+|www\.\S+|\b[\w-]+\.(?:com|me|id|ly|co)(?:/\S*)?", " url ", t)
    t = re.sub(r"\d+", " angka ", t)
    words = re.sub(r"[^a-z\s]", " ", t).split()
    return " ".join((normalizer or {}).get(w, w) for w in words)
