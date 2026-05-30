# test_gate.py
from core.regex_gate import run_gate

tests = [
    "powershell -enc ABC123==",
    "mimikatz sekurlsa::logonpasswords",
    "User logged in successfully from 192.168.1.1",
    "vssadmin delete shadows /all /quiet",
]

for t in tests:
    hits = run_gate(t)
    print(f"\n[{'HIT' if hits else 'PASS'}] {t}")
    for h in hits:
        print(f"  → {h['technique']} ({h['tactic']}) conf={h['confidence']}")

# test_ml_mapper.py
from core.ml_scorer import score
from core.mitre_mapper import enrich

tests = [
    "powershell -enc ABC123==",
    "mimikatz sekurlsa::logonpasswords",
    "User logged in successfully",
    "vssadmin delete shadows /all /quiet",
    "schtasks /create /tn updater /tr C:\\temp\\mal.exe /sc onlogon",
]

for t in tests:
    result = score(t)
    meta = enrich(result["technique_id"])
    print(f"\nLog: {t[:60]}")
    print(f"  ML → {result['technique_id']} | conf={result['confidence']} | malicious={result['is_malicious']}")
    print(f"  MITRE → {meta['name']} | tactic={meta['tactic']}")