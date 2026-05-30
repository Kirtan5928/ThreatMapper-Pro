# core/se_hook.py

SE_RELEVANT_TECHNIQUES = {
    "T1566.001", "T1566.002", "T1566.003",
    "T1598", "T1598.001", "T1598.002",
}

SE_KEYWORDS = [
    "phish", "spearphish", "macro", "attachment",
    "invoice", "docm", "xlsm", "lnk",
    "email", "outlook", "mailto", "subject:",
    "wire transfer", "urgent", "click here",
    "verify your account", "password reset",
]

def should_run_se(detection: dict) -> bool:
    if detection["technique_id"] in SE_RELEVANT_TECHNIQUES:
        return True
    log_lower = detection["log_line"].lower()
    return any(kw in log_lower for kw in SE_KEYWORDS)


def _heuristic_se(log_line: str) -> dict:
    log_lower = log_line.lower()

    spear_keywords = ["invoice", "wire transfer", "ceo", "urgent payment", "docm", "xlsm"]
    generic_keywords = ["click here", "verify", "password reset", "account suspended"]
    bec_keywords = ["wire transfer", "change bank", "payment details", "finance team"]

    spear_score = sum(1 for k in spear_keywords if k in log_lower)
    bec_score = sum(1 for k in bec_keywords if k in log_lower)
    generic_score = sum(1 for k in generic_keywords if k in log_lower)

    if bec_score >= 1:
        label, risk = "BEC", min(0.5 + bec_score * 0.15, 0.95)
    elif spear_score >= 2:
        label, risk = "spear_phishing", min(0.5 + spear_score * 0.12, 0.90)
    elif spear_score == 1 or generic_score >= 1:
        label, risk = "generic_phishing", min(0.4 + generic_score * 0.1, 0.75)
    else:
        label, risk = "benign", 0.1

    return {
        "se_label": label,
        "se_risk_score": round(risk, 4),
        "se_confidence": round(risk * 0.9, 4),
        "se_source": "heuristic"
    }


def run_se_analysis(log_line: str) -> dict:
    return _heuristic_se(log_line)


def enrich_with_se(detection: dict) -> dict:
    if not should_run_se(detection):
        detection["se_analysis"] = None
        return detection

    se_result = run_se_analysis(detection["log_line"])
    detection["se_analysis"] = se_result
    return detection