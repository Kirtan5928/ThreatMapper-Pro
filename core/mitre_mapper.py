import json
import os

_ATTACK_PATH = os.path.join(os.path.dirname(__file__), '..', 'enterprise-attack.json')

# Build lookup table once at import
_TECHNIQUE_MAP = {}

def _load():
    if not os.path.exists(_ATTACK_PATH):
        print(f"[WARN] enterprise-attack.json not found at {_ATTACK_PATH}")
        print("[WARN] Run: python download_stix.py to download it")
        return

    with open(_ATTACK_PATH, 'r', encoding='utf-8') as f:
        stix = json.load(f)

    stix_to_tech = {}      # STIX object id -> ATT&CK technique ID
    revoked = {}           # revoked technique ID -> its STIX object id
    revoked_by = {}        # STIX id of revoked object -> STIX id of replacement

    for obj in stix.get("objects", []):
        if obj.get("type") == "relationship" and obj.get("relationship_type") == "revoked-by":
            revoked_by[obj.get("source_ref")] = obj.get("target_ref")
            continue
        if obj.get("type") != "attack-pattern":
            continue
        if obj.get("x_mitre_deprecated"):
            continue
        if obj.get("revoked"):
            rid = next((r.get("external_id") for r in obj.get("external_references", [])
                        if r.get("source_name") == "mitre-attack"), None)
            if rid:
                revoked[rid] = obj.get("id")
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

        stix_to_tech[obj.get("id")] = tech_id
        _TECHNIQUE_MAP[tech_id] = {
            "technique_id": tech_id,
            "name": obj.get("name", "Unknown"),
            "description": obj.get("description", "")[:300],
            "tactics": tactics,
            "tactic": tactics[0] if tactics else "Unknown",
            "url": f"https://attack.mitre.org/techniques/{tech_id.replace('.', '/')}/"
        }

    # MITRE revokes techniques when it merges or renames them. Older IDs
    # (still used by rules and training labels) resolve to the replacement,
    # with "revoked_by" recording the current ID.
    for old_id, stix_id in revoked.items():
        new_id = stix_to_tech.get(revoked_by.get(stix_id))
        if new_id and new_id in _TECHNIQUE_MAP and old_id not in _TECHNIQUE_MAP:
            _TECHNIQUE_MAP[old_id] = {**_TECHNIQUE_MAP[new_id], "technique_id": old_id, "revoked_by": new_id}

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