import pandas as pd
import numpy as np
import os
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from sklearn.utils.class_weight import compute_sample_weight
import xgboost as xgb

# ── Load data ──────────────────────────────────────────────────────────────────
df = pd.read_csv("data/synthetic_logs/logs.csv")
print(f"Loaded {len(df)} rows")
print(f"Class distribution:\n{df['technique_id'].value_counts()}\n")

# ── Features + Labels ──────────────────────────────────────────────────────────
X_raw = df["log_line"].astype(str)
y_raw = df["technique_id"].astype(str)

vectorizer = TfidfVectorizer(
    analyzer="word",
    ngram_range=(1, 3),
    max_features=5000,
    sublinear_tf=True,
    strip_accents="unicode",
    lowercase=True
)

X = vectorizer.fit_transform(X_raw)

le = LabelEncoder()
y = le.fit_transform(y_raw)

print(f"Classes: {list(le.classes_)}\n")

# ── Train/test split ───────────────────────────────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ── Sample weights — fix class imbalance ──────────────────────────────────────
sample_weights = compute_sample_weight(class_weight='balanced', y=y_train)

# ── Train XGBoost ──────────────────────────────────────────────────────────────
model = xgb.XGBClassifier(
    n_estimators=200,
    max_depth=6,
    learning_rate=0.1,
    subsample=0.8,
    colsample_bytree=0.8,
    eval_metric="mlogloss",
    random_state=42,
    n_jobs=-1
)

print("Training XGBoost...")
model.fit(
    X_train, y_train,
    sample_weight=sample_weights,
    eval_set=[(X_test, y_test)],
    verbose=50
)

# ── Evaluate ───────────────────────────────────────────────────────────────────
y_pred = model.predict(X_test)
acc = accuracy_score(y_test, y_pred)

print(f"\nAccuracy: {acc:.4f}")
print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=le.classes_))

# ── Save model bundle ──────────────────────────────────────────────────────────
os.makedirs("models", exist_ok=True)

bundle = {
    "model": model,
    "vectorizer": vectorizer,
    "label_encoder": le,
    "classes": list(le.classes_)
}

with open("models/xgb_scorer.pkl", "wb") as f:
    pickle.dump(bundle, f)

print("\nModel saved → models/xgb_scorer.pkl")
print(f"Classes saved: {list(le.classes_)}")