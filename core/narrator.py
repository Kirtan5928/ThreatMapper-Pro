# core/narrator.py
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen3:1.7b"


def _call_ollama(prompt: str, max_tokens: int = 400) -> str:
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "num_predict": max_tokens,
            "temperature": 0.3,
            "top_p": 0.9
        }
    }
    try:
        resp = requests.post(OLLAMA_URL, json=payload, timeout=120)
        resp.raise_for_status()
        data = resp.json()
        return data.get("response", "").strip()
    except requests.exceptions.ConnectionError:
        return "[Narrator offline — start Ollama: `ollama serve`]"
    except Exception as e:
        return f"[Narrator error: {str(e)}]"


def generate_narrative(detections: list[dict]) -> str:
    if not detections:
        return "No detections to narrate."

    malicious = [d for d in detections if d["is_malicious"]]
    if not malicious:
        return "All log entries appear benign. No attack narrative generated."

    detection_lines = []
    for i, d in enumerate(malicious, 1):
        se_info = ""
        if d.get("se_analysis") and d["se_analysis"]["se_label"] != "benign":
            se_info = f" [SE: {d['se_analysis']['se_label']}]"
        detection_lines.append(
            f"{i}. {d['technique_id']} ({d['tactic']}) — {d['technique_name']}{se_info} [conf={d['confidence']}]"
        )

    detections_text = "\n".join(detection_lines)

    prompt = f"""You are a SOC analyst. Analyze these MITRE ATT&CK detections and write a concise attack narrative.

Detections:
{detections_text}

Write a 3-5 sentence attack narrative explaining:
1. How the attack likely started
2. What the attacker did step by step
3. The likely goal or impact

Be specific, technical, and concise. No bullet points. Plain paragraphs only.
Do not repeat the technique IDs. Write as if briefing a security team."""

    return _call_ollama(prompt, max_tokens=800)


def generate_remediation_summary(detections: list[dict]) -> list[str]:
    """
    Pull remediations directly from detection results.
    Returns deduplicated list of remediation strings.
    """
    seen = set()
    remediations = []

    for d in detections:
        if d["is_malicious"] and d.get("remediation"):
            r = d["remediation"].strip()
            if r and r not in seen:
                seen.add(r)
                remediations.append(r)

    return remediations