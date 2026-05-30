from core.preprocessor import preprocess
from core.regex_gate import run_gate
from core.ml_scorer import score
from core.mitre_mapper import enrich

CONFIDENCE_THRESHOLD = 0.45

def analyze(log_line: str) -> dict:
    """
    Full analysis pipeline for a single log line.
    Returns enriched detection result.
    """
    # Stage 1 — regex gate (fast, high precision)
    regex_hits = run_gate(log_line)

    if regex_hits:
        # Use highest confidence regex hit
        best = max(regex_hits, key=lambda x: x["confidence"])
        meta = enrich(best["technique"])
        return {
            "log_line": log_line,
            "technique_id": best["technique"],
            "technique_name": best["technique_name"],
            "tactic": best["tactic"],
            "confidence": best["confidence"],
            "source": "regex",
            "description": best["description"],
            "remediation": best["remediation"],
            "is_malicious": True,
            "mitre_url": meta.get("url", ""),
            "all_regex_hits": regex_hits
        }

    # Stage 2 — ML scorer (novel patterns)
    ml_result = score(log_line)

    if ml_result["is_malicious"] and ml_result["confidence"] >= CONFIDENCE_THRESHOLD:
        meta = enrich(ml_result["technique_id"])
        return {
            "log_line": log_line,
            "technique_id": ml_result["technique_id"],
            "technique_name": meta.get("name", "Unknown"),
            "tactic": meta.get("tactic", "Unknown"),
            "confidence": ml_result["confidence"],
            "source": "ml",
            "description": meta.get("description", ""),
            "remediation": "Review detection and apply MITRE ATT&CK mitigations.",
            "is_malicious": True,
            "mitre_url": meta.get("url", ""),
            "all_regex_hits": []
        }

    # Clean
    return {
        "log_line": log_line,
        "technique_id": "BENIGN",
        "technique_name": "Benign Activity",
        "tactic": "None",
        "confidence": ml_result["confidence"],
        "source": "ml",
        "description": "No malicious technique detected.",
        "remediation": "",
        "is_malicious": False,
        "mitre_url": "",
        "all_regex_hits": []
    }


def analyze_batch(log_lines: list[str]) -> list[dict]:
    return [analyze(line) for line in log_lines if line.strip()]