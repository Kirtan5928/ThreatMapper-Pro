# test_se_hook.py
from core.se_hook import enrich_with_se

tests = [
    {
        "log_line": "WINWORD.EXE spawned cmd.exe invoice_4521.docm macro execution",
        "technique_id": "T1566.001",
        "tactic": "Initial Access",
        "is_malicious": True
    },
    {
        "log_line": "mimikatz sekurlsa::logonpasswords",
        "technique_id": "T1003.001",
        "tactic": "Credential Access",
        "is_malicious": True
    },
    {
        "log_line": "urgent wire transfer request from ceo click here to verify",
        "technique_id": "T1566.001",
        "tactic": "Initial Access",
        "is_malicious": True
    },
]

for t in tests:
    result = enrich_with_se(t)
    se = result["se_analysis"]
    if se:
        print(f"✅ SE triggered | {result['log_line'][:55]}")
        print(f"   label={se['se_label']} | risk={se['se_risk_score']} | source={se['se_source']}")
    else:
        print(f"⏭️  SE skipped  | {result['log_line'][:55]}")