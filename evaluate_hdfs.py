import pandas as pd
from core.regex_gate import run_gate

# Load HDFS logs
with open("data/hdfs_2k.log", "r") as f:
    lines = [l.strip() for l in f.readlines() if l.strip()]

print(f"Total lines: {len(lines)}")

# Run regex gate on each line
flagged = []
for line in lines:
    matches = run_gate(line)
    if matches:
        flagged.append({
            "log_line": line,
            "matched_technique": matches[0]["technique"],
            "confidence": matches[0]["confidence"]
        })

print(f"Flagged by regex gate: {len(flagged)}")
print(f"Correctly passed (benign): {len(lines) - len(flagged)}")

if flagged:
    print(f"\nFalse positive samples:")
    for f in flagged[:5]:
        print(f"  [{f['matched_technique']}] {f['log_line'][:80]}")