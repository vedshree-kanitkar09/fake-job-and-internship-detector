import os, joblib, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from config import MODEL_PATH

BASE = os.path.dirname(__file__)
KAGGLE = os.path.join(BASE, "dataset", "fake_job_postings.csv")
TEXT_COLS = ["title", "company_profile", "description", "requirements", "benefits"]

def load():
    path = KAGGLE if os.path.exists(KAGGLE) else SAMPLE
    print("Using dataset:", path)
    df = pd.read_csv(path)
    for c in TEXT_COLS:
        if c not in df: df[c] = ""
    df[TEXT_COLS] = df[TEXT_COLS].fillna("")
    df["text"] = df[TEXT_COLS].agg(" ".join, axis=1).str.lower().str.replace(r"<[^>]+>|[^a-z0-9@$ ]", " ", regex=True)
    df = df.dropna(subset=["fraudulent"])
    return df["text"], df["fraudulent"].astype(int)

def main():
    X, y = load()
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    model = Pipeline([
        ("tfidf", TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=50000, sublinear_tf=True)),
        ("clf", LogisticRegression(max_iter=1000, class_weight="balanced")),
    ])
    model.fit(Xtr, ytr)
    p = model.predict(Xte)
    print(f"Accuracy : {accuracy_score(yte,p):.3f}")
    print(f"Precision: {precision_score(yte,p,zero_division=0):.3f}")
    print(f"Recall   : {recall_score(yte,p,zero_division=0):.3f}")
    print(f"F1-score : {f1_score(yte,p,zero_division=0):.3f}")
    print(classification_report(yte, p, zero_division=0))
    model.fit(X, y)
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    print("Model saved to", MODEL_PATH)

if __name__ == "__main__":
    main()
