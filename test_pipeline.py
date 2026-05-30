# test_pipeline.py
from core.pipeline import analyze

tests = [
    "powershell -enc ABC123==",
    "mimikatz sekurlsa::logonpasswords",
    "User logged in successfully from 192.168.1.1",
    "vssadmin delete shadows /all /quiet",
    "schtasks /create /tn updater /tr C:\\temp\\mal.exe /sc onlogon",
]

for t in tests:
    r = analyze(t)
    flag = "🔴" if r["is_malicious"] else "🟢"
    print(f"{flag} [{r['source'].upper()}] {r['technique_id']} | {r['tactic']} | conf={r['confidence']} | {t[:50]}")