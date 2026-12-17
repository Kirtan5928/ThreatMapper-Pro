# ThreatMapper Pro

**Automated MITRE ATT&CK Detection | ML + Regex + LLM | v2.0**

A 3-stage security log analysis pipeline that classifies log lines to MITRE ATT&CK technique IDs, enriches detections with MITRE ATT&CK STIX data, and generates SOC-readable narrative summaries via a local LLM.

---

## Architecture

```
Log Input (.log / .txt / paste)
        │
        ▼
┌───────────────────┐
│   01  REGEX GATE  │  50 hand-crafted rules across 20+ ATT&CK techniques
│  High precision   │  A rule match is reported directly
└────────┬──────────┘
         │ unmatched lines
         ▼
┌───────────────────┐
│  02  ML SCORER    │  XGBoost classifier (catches patterns no rule covers)
│  XGBoost + TF-IDF │  TF-IDF (ngram 1–3), balanced class weights
└────────┬──────────┘  16-class output (15 techniques + BENIGN)
         │
         ▼
┌───────────────────┐
│ 03  MITRE + SE    │  MITRE STIX enterprise-attack.json (~47MB, downloaded)
│  ATT&CK Enricher  │  Technique metadata, tactic, remediation guidance
└────────┬──────────┘  SE Shield hook for social engineering detection
         │
         ▼
┌───────────────────┐
│  04  LLM NARRATOR │  Qwen3:1.7b via Ollama (fully local, no API key)
│  SOC Narratives   │  Generates human-readable attack chain summaries
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│   05  DASHBOARD   │  Streamlit UI
│   Streamlit UI    │  JSON/CSV export, confidence scoring, pipeline view
└───────────────────┘
```

---

## Evaluation Results

### Synthetic ATT&CK Corpus (Primary Evaluation)

| Metric | Value |
|--------|-------|
| Accuracy | 99.44% |
| Macro Precision | 0.99 |
| Macro Recall | 0.99 |
| Macro F1 | 0.99 |
| Classes | 16 (15 ATT&CK techniques + BENIGN) |
| Test samples | 2,402 (stratified 80/20 split) |
| Training corpus | 12,006 samples |

**Per-class breakdown (selected):**

| Technique | Precision | Recall | F1 |
|-----------|-----------|--------|----|
| T1059.001 PowerShell | 1.00 | 1.00 | 1.00 |
| T1003.001 LSASS Dump | 1.00 | 1.00 | 1.00 |
| T1486 Ransomware | 1.00 | 1.00 | 1.00 |
| T1566.001 Spearphishing | 1.00 | 1.00 | 1.00 |
| T1110.001 Password Spray | 1.00 | 1.00 | 1.00 |
| BENIGN | 1.00 | 1.00 | 1.00 |

> **Note:** Dataset is synthetically generated from ATT&CK technique templates with randomized entity substitution (IPs, users, hashes, paths). High accuracy reflects strong intra-class template consistency. See OOD validation below for real-world specificity.

---

### Out-of-Distribution Validation — Real HDFS Logs

Validated regex gate on [HDFS public log dataset](https://github.com/logpai/loghub) (2,000 real Hadoop infrastructure log lines — zero overlap with training domain).

| Run | False Positives | Specificity |
|-----|----------------|-------------|
| Before regex fix | 608 / 2000 | 69.6% |
| After fix (R039 + R007) | 0 / 2000 | **100%** |

**Root causes found and fixed:**
- R039: `responder` pattern matching `PacketResponder` in Hadoop logs → tightened to `responder\.py` and `impacket.*responder`
- R007: bare `4625` matching numeric block IDs → tightened to `eventid.*4625`

This confirms the regex gate passes non-Windows-security logs without false alarms.

> **Scope of this test:** the HDFS logs contain no attacks, so it measures false alarms only, not detection. The two rules were also tightened using these same 2,000 lines. A detection test on real, labelled attack logs (for example the public Security Datasets / Mordor recordings) is the planned next step.

---

## Detected ATT&CK Techniques

| ID | Name | Tactic |
|----|------|--------|
| T1059.001 | PowerShell | Execution |
| T1003.001 | LSASS Memory Dump | Credential Access |
| T1110.001 | Password Spraying | Credential Access |
| T1547.001 | Registry Run Keys | Persistence |
| T1053.005 | Scheduled Task | Persistence |
| T1136.001 | Local Account Creation | Persistence |
| T1105 | Ingress Tool Transfer | C2 |
| T1071.001 | Web Protocols C2 | C2 |
| T1486 | Data Encrypted for Impact | Impact |
| T1082 | System Information Discovery | Discovery |
| T1021.001 | Remote Desktop Protocol | Lateral Movement |
| T1055 | Process Injection | Privilege Escalation |
| T1041 | Exfiltration Over C2 | Exfiltration |
| T1566.001 | Spearphishing Attachment | Initial Access |
| T1070.001 | Clear Windows Event Logs | Defense Evasion |

---

## Setup

### Prerequisites

- Python 3.12+
- [Ollama](https://ollama.ai) installed and running locally
- Qwen3:1.7b model pulled

```bash
ollama pull qwen3:1.7b
```

### Install dependencies

```bash
git clone https://github.com/Kirtan5928/ThreatMapper-Pro
cd ThreatMapper-Pro
pip install -r requirements.txt
```

### Download STIX data

```bash
python download_stix.py
```

This downloads `enterprise-attack.json` (~47MB) from MITRE's official CTI repository (github.com/mitre/cti). The file is not stored in this repository.

MITRE occasionally revokes technique IDs when it merges techniques (for example T1070.001 and T1562.001 in recent releases). The mapper follows MITRE's `revoked-by` links, so older IDs used by the rules and training labels still resolve to the current technique's name, tactic and page.

### Run the dashboard

```bash
streamlit run app.py
```

Navigate to `http://localhost:8501`

---

## Regenerate Training Data

```bash
python generate_logs.py        # generates 12,006 samples → data/synthetic_logs/logs.csv
python train_scorer.py         # trains XGBoost → models/xgb_scorer.pkl
```

## Run OOD Validation

```bash
# Download HDFS public log dataset
# Place at data/hdfs_2k.log
python evaluate_hdfs.py
```

---

## Project Structure

```
threatmapper-pro/
├── app.py                      # Streamlit dashboard
├── download_stix.py            # Fetches MITRE ATT&CK STIX data
├── train_scorer.py             # XGBoost training + evaluation
├── generate_logs.py            # Synthetic corpus generator
├── evaluate_hdfs.py            # OOD validation on real logs
├── reporter.py                 # JSON / CSV / ATT&CK Navigator exports
├── test_*.py                   # Quick manual checks for each stage
├── core/
│   ├── pipeline.py             # Runs the stages for one log line
│   ├── regex_gate.py           # Stage 1: regex rules
│   ├── ml_scorer.py            # Stage 2: XGBoost inference
│   ├── mitre_mapper.py         # Stage 3: STIX enrichment
│   ├── se_hook.py              # SE Shield integration
│   ├── narrator.py             # Stage 4: local LLM summaries
│   └── preprocessor.py         # Log normalization
├── rules/
│   └── patterns.json           # 50 regex rules across 20+ techniques
├── models/
│   └── xgb_scorer.pkl          # Trained XGBoost model
├── data/
│   ├── hdfs_2k.log             # Real Hadoop logs for OOD validation
│   └── synthetic_logs/
│       └── logs.csv            # Generated training corpus
└── reports/                    # Dashboard exports (created on first export, not committed)
```

---

## Known Limitations

- **Synthetic training data:** XGBoost trained entirely on template-generated logs. Real SIEM logs (Splunk, ELK, QRadar) may have different token distributions. Next step: fine-tune on public datasets (HDFS, BGL, Windows event logs).
- **LLM narratives are local only:** Qwen3:1.7b requires Ollama running locally. No cloud API dependency by design.
- **Regex gate is Windows-centric:** Rules written for Windows event log patterns. Linux/cloud log formats require additional rule sets.

---

## Tech Stack

- **ML:** XGBoost, Scikit-learn, TF-IDF (ngram 1–3)
- **Threat Intel:** MITRE ATT&CK Enterprise (STIX 2.0 bundle from github.com/mitre/cti)
- **LLM:** Qwen3:1.7b via Ollama (fully local)
- **Dashboard:** Streamlit
- **Language:** Python 3.12+

---

## Author

**Kirtan J Gowda** — B.E. CSE (Cybersecurity), MSRIT Bengaluru  
[GitHub](https://github.com/Kirtan5928) · [LinkedIn](https://linkedin.com/in/kirtan-j-gowda-b0aa83360)
