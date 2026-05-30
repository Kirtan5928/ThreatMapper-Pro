import pickle
import numpy as np
import os

_MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', 'models', 'xgb_scorer.pkl')

# Load bundle once at import
with open(_MODEL_PATH, 'rb') as f:
    _BUNDLE = pickle.load(f)

_MODEL = _BUNDLE["model"]
_VECTORIZER = _BUNDLE["vectorizer"]
_LE = _BUNDLE["label_encoder"]
_CLASSES = _BUNDLE["classes"]


def score(log_line: str) -> dict:
    """
    Run ML scoring on a single log line.
    Returns:
        {
            technique_id: str,
            confidence: float,       # probability of top class
            is_malicious: bool,
            all_probs: dict          # {technique_id: probability}
        }
    """
    X = _VECTORIZER.transform([log_line])
    probs = _MODEL.predict_proba(X)[0]
    top_idx = int(np.argmax(probs))
    top_class = _CLASSES[top_idx]
    top_prob = float(probs[top_idx])

    all_probs = {cls: float(p) for cls, p in zip(_CLASSES, probs)}

    return {
        "technique_id": top_class,
        "confidence": round(top_prob, 4),
        "is_malicious": top_class != "BENIGN",
        "all_probs": all_probs
    }


def score_batch(log_lines: list[str]) -> list[dict]:
    """Score multiple log lines efficiently."""
    X = _VECTORIZER.transform(log_lines)
    probs_matrix = _MODEL.predict_proba(X)
    results = []

    for probs in probs_matrix:
        top_idx = int(np.argmax(probs))
        top_class = _CLASSES[top_idx]
        top_prob = float(probs[top_idx])
        results.append({
            "technique_id": top_class,
            "confidence": round(top_prob, 4),
            "is_malicious": top_class != "BENIGN",
            "all_probs": {cls: float(p) for cls, p in zip(_CLASSES, probs)}
        })

    return results