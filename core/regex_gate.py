import json
import re
import os
from core.preprocessor import preprocess

# Load rules once at import
_RULES_PATH = os.path.join(os.path.dirname(__file__), '..', 'rules', 'patterns.json')

with open(_RULES_PATH, 'r') as f:
    RULES = json.load(f)

# Precompile all patterns
_COMPILED = [
    {
        **rule,
        "_compiled": re.compile(rule["pattern"], re.IGNORECASE)
    }
    for rule in RULES
]

def run_gate(log_line: str) -> list[dict]:
    """
    Run all regex rules against a log line.
    Returns list of matched rules (empty = benign pass-through).
    Each match: {id, technique, technique_name, tactic, confidence, description, remediation}
    """
    normalized = preprocess(log_line)
    matches = []

    for rule in _COMPILED:
        if rule["_compiled"].search(normalized):
            matches.append({
                "rule_id": rule["id"],
                "technique": rule["technique"],
                "technique_name": rule["technique_name"],
                "tactic": rule["tactic"],
                "confidence": rule["confidence"],
                "description": rule["description"],
                "remediation": rule["remediation"]
            })

    return matches