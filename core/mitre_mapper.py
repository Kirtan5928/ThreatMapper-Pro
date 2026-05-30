import json
import os

_ATTACK_PATH = os.path.join(os.path.dirname(__file__), '..', 'enterprise-attack.json')

# Build lookup table once at import
_TECHNIQUE_MAP = {}

def _load():
    if not os.path.exists(_ATTACK_PATH):
        print(f"[WARN] enterprise-attack.json not found at {_ATTACK_PATH}")
        print("[WARN] Run: python explore_attack.py to download it")
        return

    with open(_ATTACK_PATH, 'r', encoding='utf-8') as f:
        stix = json.load(f)

    for obj in stix.get("objects", []):
        if obj.get("type") != "attack-pattern":
            continue
        if obj.get("revoked") or obj.get("x_mitre_deprecated"):
            continue

        # Extract technique ID
        ext_refs = obj.get("external_references", [])
        tech_id = None
        for ref in ext_refs:
            if ref.get("source_name") == "mitre-attack":
                tech_id = ref.get("external_id")
                break

        if not tech_id:
            continue

        # Extract tactic(s)
        tactics = [
            phase["phase_name"].replace("-", " ").title()
            for phase in obj.get("kill_chain_phases", [])
            if phase.get("kill_chain_name") == "mitre-attack"
        ]

        _TECHNIQUE_MAP[tech_id] = {
            "technique_id": tech_id,
            "name": obj.get("name", "Unknown"),
            "description": obj.get("description", "")[:300],
            "tactics": tactics,
            "tactic": tactics[0] if tactics else "Unknown",
            "url": f"https://attack.mitre.org/techniques/{tech_id.replace('.', '/')}/"
        }

_load()


def enrich(technique_id: str) -> dict:
    """
    Enrich a technique ID with MITRE metadata.
    Falls back to minimal dict if not found.
    """
    if technique_id == "BENIGN":
        return {
            "technique_id": "BENIGN",
            "name": "Benign Activity",
            "description": "No malicious technique detected.",
            "tactics": [],
            "tactic": "None",
            "url": ""
        }

    return _TECHNIQUE_MAP.get(technique_id, {
        "technique_id": technique_id,
        "name": "Unknown Technique",
        "description": "Not found in MITRE dataset.",
        "tactics": [],
        "tactic": "Unknown",
        "url": f"https://attack.mitre.org/techniques/{technique_id.replace('.', '/')}/"
    })


def get_all_techniques() -> dict:
    return _TECHNIQUE_MAP