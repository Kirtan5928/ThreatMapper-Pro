# test_narrator.py
from core.narrator import generate_narrative, generate_remediation_summary

detections = [
    {
        "log_line": "WINWORD.EXE spawned cmd.exe invoice_4521.docm",
        "technique_id": "T1566.001",
        "technique_name": "Spearphishing Attachment",
        "tactic": "Initial Access",
        "confidence": 0.88,
        "remediation": "Disable macros via Group Policy. Enable Attack Surface Reduction rules.",
        "is_malicious": True,
        "se_analysis": {"se_label": "spear_phishing", "se_risk_score": 0.74}
    },
    {
        "log_line": "powershell -enc ABC123==",
        "technique_id": "T1059.001",
        "technique_name": "PowerShell",
        "tactic": "Execution",
        "confidence": 0.85,
        "remediation": "Enable AMSI. Restrict execution policy. Enable script block logging.",
        "is_malicious": True,
        "se_analysis": None
    },
    {
        "log_line": "mimikatz sekurlsa::logonpasswords",
        "technique_id": "T1003.001",
        "technique_name": "LSASS Memory Dump",
        "tactic": "Credential Access",
        "confidence": 0.95,
        "remediation": "Enable Credential Guard. Block debug privilege for non-admins.",
        "is_malicious": True,
        "se_analysis": None
    },
    {
        "log_line": "vssadmin delete shadows /all /quiet",
        "technique_id": "T1490",
        "technique_name": "Inhibit System Recovery",
        "tactic": "Impact",
        "confidence": 0.95,
        "remediation": "Alert immediately on vssadmin delete shadows. Isolate host.",
        "is_malicious": True,
        "se_analysis": None
    },
    {
        "log_line": "User logged in successfully from 192.168.1.1",
        "technique_id": "BENIGN",
        "technique_name": "Benign Activity",
        "tactic": "None",
        "confidence": 0.95,
        "remediation": "",
        "is_malicious": False,
        "se_analysis": None
    },
]

print("=== ATTACK NARRATIVE ===")
print(generate_narrative(detections))

print("\n=== REMEDIATION SUMMARY ===")
remediations = generate_remediation_summary(detections)
for i, r in enumerate(remediations, 1):
    print(f"{i}. {r}")