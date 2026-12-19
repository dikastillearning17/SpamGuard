import hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
import joblib, mlflow, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from model.preprocess import load_normalizer, normalize_text

DATA, NORM, OUT = ROOT/"dataset/raw/sms_indonesia.csv", ROOT/"dataset/key_norm.csv", ROOT/"model/artifacts"
LABELS = {0: "Ham", 1: "Spam", 2: "Spam"}
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

df = pd.read_csv(DATA).dropna()
unknown = set(df.label) - set(LABELS)
if unknown: raise ValueError(f"Label tidak dikenal: {unknown}")
rows = len(df)
df = df.drop_duplicates(subset="teks")
norm = load_normalizer(NORM)
X = df.teks.map(lambda s: normalize_text(s, norm)); y = df.label.map(LABELS)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
vec = TfidfVectorizer(ngram_range=(1, 2)); nb = MultinomialNB(alpha=1.0)
nb.fit(vec.fit_transform(Xtr), ytr); pred = nb.predict(vec.transform(Xte))
cv = cross_val_score(make_pipeline(TfidfVectorizer(ngram_range=(1, 2)), MultinomialNB()), Xtr, ytr, cv=5, scoring=lambda m, a, b: f1_score(b, m.predict(a), pos_label="Spam"))
kw = dict(pos_label="Spam")
metrics = {"accuracy": accuracy_score(yte, pred), "precision_spam": precision_score(yte, pred, **kw),
           "recall_spam": recall_score(yte, pred, **kw), "f1_spam": f1_score(yte, pred, **kw),
           "cv_f1_mean": cv.mean(), "cv_f1_std": cv.std()}
info = {"rows_raw": rows, "rows_used": len(df), "train": len(Xtr), "test": len(Xte),
        "test_text_also_in_train": int(Xte.isin(set(Xtr)).sum()), "classes": y.value_counts().to_dict()}
cm = confusion_matrix(yte, pred, labels=["Ham", "Spam"]).tolist()

OUT.mkdir(parents=True, exist_ok=True)
joblib.dump(nb, OUT/"model.joblib"); joblib.dump(vec, OUT/"vectorizer.joblib"); shutil.copy(NORM, OUT/"key_norm.csv")
report = {**info, "metrics": metrics, "confusion_matrix_[Ham,Spam]": cm}
(OUT/"report.json").write_text(json.dumps(report, indent=2))
(OUT/"classification_report.txt").write_text(classification_report(yte, pred))

mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", f"sqlite:///{ROOT/'mlflow.db'}"))
mlflow.set_experiment("SpamGuard")
git = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
with mlflow.start_run():
    mlflow.log_params({"algorithm": "MultinomialNB", "ngram": "1,2", "alpha": 1.0, "seed": 42,
                       "data_sha256": sha(DATA), "norm_sha256": sha(NORM), "git_commit": git or "none"})
    mlflow.log_metrics(metrics)
    mlflow.log_artifacts(str(OUT), "bundle")
    mlflow.sklearn.log_model(make_pipeline(vec, nb), name="model", registered_model_name="spamguard-classifier")
print(json.dumps(report, indent=2))
