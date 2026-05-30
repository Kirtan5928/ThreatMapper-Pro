# app.py — ThreatMapper Pro v2.0 — Professional dark theme
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import json
import os
from core.pipeline import analyze, analyze_batch
from core.se_hook import enrich_with_se
from core.narrator import generate_narrative, generate_remediation_summary
from reporter import export_json, export_csv, export_navigator

st.set_page_config(
    page_title="ThreatMapper Pro",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

/* ── Base ── */
.stApp { background: #0F1117; font-family: 'Inter', sans-serif; }

section[data-testid="stSidebar"] {
    background: #161B27;
    border-right: 1px solid #252D3D;
    min-width: 260px !important;
}

/* ── Typography reset ── */
body, p, div, span { color: #C9D4E0; }
h1, h2, h3 { color: #F0F4F8 !important; font-family: 'Inter', sans-serif !important; font-weight: 700 !important; }

/* ── Metrics ── */
div[data-testid="metric-container"] {
    background: #161B27 !important;
    border: 1px solid #252D3D !important;
    border-radius: 8px !important;
    padding: 16px 20px !important;
}
div[data-testid="metric-container"] label {
    color: #5A6A82 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.68rem !important;
    letter-spacing: 0.8px !important;
    text-transform: uppercase !important;
}
div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
    color: #F0F4F8 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 1.8rem !important;
    font-weight: 700 !important;
}

/* ── Cards ── */
.detect-card {
    background: #161B27;
    border: 1px solid #252D3D;
    border-radius: 8px;
    padding: 14px 18px 12px 22px;
    margin: 7px 0;
    position: relative;
    overflow: hidden;
}
.detect-card::before {
    content: '';
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 3px;
    border-radius: 8px 0 0 8px;
}
.sev-critical::before { background: #EF4444; }
.sev-high::before     { background: #F97316; }
.sev-medium::before   { background: #EAB308; }
.sev-low::before      { background: #22C55E; }

.tech-id   { color: #60A5FA; font-size: 0.8rem; font-family: 'JetBrains Mono', monospace; font-weight: 600; }
.tech-name { color: #F0F4F8; font-size: 0.92rem; font-weight: 600; }
.log-pill  {
    background: #0F1117;
    border: 1px solid #252D3D;
    border-radius: 4px;
    padding: 6px 10px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    color: #7A9AB8;
    margin-top: 8px;
    word-break: break-all;
    display: block;
}
.badge {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.64rem;
    padding: 2px 8px;
    border-radius: 4px;
    margin-right: 4px;
    font-weight: 600;
}
.badge-tactic { background: #1E3A5F; color: #60A5FA; }
.badge-regex  { background: #14352A; color: #34D399; }
.badge-ml     { background: #2D1F50; color: #A78BFA; }
.badge-se     { background: #3D1528; color: #F472B6; }
.badge-crit   { background: #3D1515; color: #EF4444; }
.badge-high   { background: #3D2215; color: #F97316; }
.badge-med    { background: #3D3115; color: #EAB308; }
.badge-low    { background: #15352A; color: #22C55E; }

/* ── Top banner ── */
.top-banner {
    background: #1A1520;
    border: 1px solid #3D1515;
    border-left: 4px solid #EF4444;
    border-radius: 8px;
    padding: 18px 22px;
    margin-bottom: 20px;
}
.top-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    color: #EF4444;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    font-weight: 600;
    margin-bottom: 6px;
}
.top-title {
    font-family: 'Inter', sans-serif;
    font-size: 1.2rem;
    font-weight: 700;
    color: #F0F4F8;
    margin: 4px 0 8px;
}

/* ── Narrative ── */
.narrative-box {
    background: #161B27;
    border: 1px solid #252D3D;
    border-left: 3px solid #60A5FA;
    border-radius: 8px;
    padding: 18px 22px;
    font-size: 0.88rem;
    color: #A8B8CC;
    line-height: 1.8;
}

/* ── Arch diagram ── */
.arch-wrap {
    background: #161B27;
    border: 1px solid #252D3D;
    border-radius: 10px;
    padding: 22px 24px 18px;
}
.arch-row { display: flex; align-items: center; gap: 0; overflow-x: auto; }
.arch-node {
    display: flex; flex-direction: column; align-items: center;
    min-width: 130px; padding: 14px 10px;
    background: #0F1117;
    border: 1px solid #252D3D;
    border-radius: 8px; text-align: center;
}
.arch-num  { font-family: 'JetBrains Mono', monospace; font-size: 0.62rem; color: #3D5068; margin-bottom: 4px; }
.arch-name { font-family: 'Inter', sans-serif; font-size: 0.82rem; font-weight: 700; color: #F0F4F8; }
.arch-desc { font-family: 'JetBrains Mono', monospace; font-size: 0.62rem; color: #3D5068; margin-top: 4px; line-height: 1.5; }
.arch-arrow { font-size: 1rem; color: #2D3A52; padding: 0 8px; flex-shrink: 0; }

/* ── Stat pills ── */
.stat-bar { display: flex; gap: 8px; flex-wrap: wrap; margin: 12px 0 4px; }
.stat-pill {
    background: #161B27;
    border: 1px solid #252D3D;
    border-radius: 20px;
    padding: 4px 12px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    color: #5A6A82;
}
.stat-pill b { color: #60A5FA; font-weight: 600; }

/* ── Divider ── */
.tm-divider { border: none; border-top: 1px solid #1E2535; margin: 20px 0; }

/* ── Remediation ── */
.remed-item {
    background: #161B27;
    border: 1px solid #252D3D;
    border-left: 3px solid #F97316;
    border-radius: 6px;
    padding: 10px 14px;
    margin: 6px 0;
    font-size: 0.84rem;
    color: #A8B8CC;
    line-height: 1.6;
}
.remed-num { color: #F97316; font-family: 'JetBrains Mono', monospace; font-weight: 600; margin-right: 6px; }

/* ── Sidebar elements ── */
.sb-header {
    font-family: 'Inter', sans-serif;
    font-size: 0.95rem;
    font-weight: 700;
    color: #F0F4F8;
    letter-spacing: -0.3px;
    margin-bottom: 2px;
}
.sb-sub {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    color: #3D5068;
    letter-spacing: 0.5px;
}
.sb-section {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    color: #3D5068;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin: 16px 0 8px;
}
.sb-stage {
    display: flex;
    align-items: flex-start;
    gap: 10px;
    padding: 9px 0;
    border-bottom: 1px solid #1E2535;
}
.sb-num  { font-family: 'JetBrains Mono', monospace; font-size: 0.65rem; color: #60A5FA; font-weight: 600; padding-top: 1px; flex-shrink: 0; }
.sb-info {}
.sb-name { font-family: 'Inter', sans-serif; font-size: 0.8rem; font-weight: 600; color: #C9D4E0; }
.sb-desc { font-family: 'JetBrains Mono', monospace; font-size: 0.62rem; color: #3D5068; margin-top: 2px; }

/* ── Buttons ── */
.stButton > button {
    background: #1E3A5F !important;
    border: 1px solid #2A5280 !important;
    color: #93C5FD !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    border-radius: 6px !important;
    letter-spacing: 0.2px !important;
}
.stButton > button:hover {
    background: #1E4A7A !important;
    border-color: #3A72B0 !important;
}
.stDownloadButton > button {
    background: #161B27 !important;
    border: 1px solid #252D3D !important;
    color: #7A9AB8 !important;
    font-family: 'Inter', sans-serif !important;
    border-radius: 6px !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab"] {
    font-family: 'Inter', sans-serif !important;
    color: #3D5068 !important;
    font-weight: 500 !important;
    font-size: 0.85rem !important;
}
.stTabs [aria-selected="true"] {
    color: #F0F4F8 !important;
    font-weight: 700 !important;
}
.stTabs [data-baseweb="tab-border"] { background: #252D3D !important; }
.stTabs [data-baseweb="tab-highlight"] { background: #60A5FA !important; }

/* ── Inputs ── */
.stTextArea textarea {
    background: #161B27 !important;
    border: 1px solid #252D3D !important;
    color: #C9D4E0 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.8rem !important;
    border-radius: 6px !important;
}
.stTextArea textarea::placeholder { color: #3D5068 !important; }

/* ── Expanders ── */
.streamlit-expanderHeader {
    background: #161B27 !important;
    border: 1px solid #252D3D !important;
    border-radius: 6px !important;
    color: #C9D4E0 !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 500 !important;
}
.streamlit-expanderContent {
    background: #0F1117 !important;
    border: 1px solid #252D3D !important;
    border-top: none !important;
}

/* ── Slider ── */
.stSlider [data-baseweb="slider"] { color: #60A5FA !important; }
div[data-baseweb="slider"] div { background: #252D3D !important; }

/* ── Select / multiselect ── */
div[data-baseweb="select"] { background: #161B27 !important; border-color: #252D3D !important; }
div[data-baseweb="select"] * { color: #C9D4E0 !important; background: #161B27 !important; }

/* ── Checkboxes ── */
label[data-baseweb="checkbox"] span { color: #A8B8CC !important; font-family: 'Inter', sans-serif !important; font-size: 0.84rem !important; }

/* ── Success / info ── */
div[data-testid="stAlert"] { background: #14352A !important; border-color: #1A5038 !important; color: #34D399 !important; border-radius: 6px !important; }

/* ── Code blocks ── */
code { background: #0F1117 !important; color: #7A9AB8 !important; }
pre  { background: #0F1117 !important; border: 1px solid #252D3D !important; border-radius: 6px !important; }
</style>
""", unsafe_allow_html=True)

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sb-header">ThreatMapper Pro</div>
    <div class="sb-sub">MITRE ATT&CK v14 · ML + Regex + LLM</div>
    <hr style="border:none;border-top:1px solid #1E2535;margin:14px 0 4px;">
    """, unsafe_allow_html=True)

    st.markdown('<div class="sb-section">Pipeline</div>', unsafe_allow_html=True)

    stages = [
        ("01", "Regex Gate",   "50 rules · fast filter"),
        ("02", "ML Scorer",    "XGBoost · 99.4% accuracy"),
        ("03", "MITRE Mapper", "enterprise-attack.json"),
        ("04", "SE Hook",      "Social engineering detection"),
        ("05", "LLM Narrator", "Qwen3-1.7B via Ollama"),
    ]
    for num, name, desc in stages:
        st.markdown(f"""
        <div class="sb-stage">
            <span class="sb-num">{num}</span>
            <div class="sb-info">
                <div class="sb-name">{name}</div>
                <div class="sb-desc">{desc}</div>
            </div>
        </div>""", unsafe_allow_html=True)

    st.markdown('<div class="sb-section" style="margin-top:20px;">Settings</div>', unsafe_allow_html=True)
    confidence_threshold = st.slider("ML Confidence Threshold", 0.1, 0.9, 0.45, 0.05)
    show_benign  = st.checkbox("Show Benign Entries", value=False)
    run_narrator = st.checkbox("AI Narrative (Qwen3)", value=True)

    st.markdown('<div class="sb-section" style="margin-top:20px;">Export Formats</div>', unsafe_allow_html=True)
    export_formats = st.multiselect(
        "Formats", ["JSON", "CSV", "ATT&CK Navigator"],
        default=["JSON", "CSV"],
        label_visibility="collapsed"
    )

    st.markdown("""
    <hr style="border:none;border-top:1px solid #1E2535;margin:20px 0 10px;">
    <div style="font-family:'JetBrains Mono',monospace;font-size:0.6rem;color:#2D3A52;line-height:1.8;">
        REGEX · 50 RULES<br>
        XGBOOST · 99.4% ACC<br>
        MITRE ATT&CK ENTERPRISE v14<br>
        QWEN3-1.7B · LOCAL INFERENCE
    </div>
    """, unsafe_allow_html=True)

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="padding: 8px 0 4px;">
    <div style="font-family:'Inter',sans-serif;font-size:1.5rem;font-weight:700;color:#F0F4F8;letter-spacing:-0.5px;">
        ThreatMapper Pro
    </div>
    <div style="font-family:'JetBrains Mono',monospace;font-size:0.72rem;color:#3D5068;margin-top:4px;">
        Automated MITRE ATT&CK Detection · ML + Regex + LLM Narration · v2.0
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown('<hr class="tm-divider">', unsafe_allow_html=True)

# ── Architecture diagram ────────────────────────────────────────────────────────
with st.expander("Pipeline Architecture", expanded=False):
    st.markdown("""
    <div class="arch-wrap">
        <div style="font-family:'JetBrains Mono',monospace;font-size:0.65rem;color:#3D5068;
                    letter-spacing:1.5px;text-transform:uppercase;margin-bottom:18px;">
            Detection Pipeline · 5 Stages
        </div>
        <div class="arch-row">
            <div class="arch-node">
                <div class="arch-num">01</div>
                <div class="arch-name">Log Input</div>
                <div class="arch-desc">.log / .txt<br>paste / upload</div>
            </div>
            <div class="arch-arrow">→</div>
            <div class="arch-node" style="border-color:#1E3A5F;">
                <div class="arch-num">02</div>
                <div class="arch-name" style="color:#60A5FA;">Regex Gate</div>
                <div class="arch-desc">50 rules<br>fast filter</div>
            </div>
            <div class="arch-arrow">→</div>
            <div class="arch-node" style="border-color:#2D1F50;">
                <div class="arch-num">03</div>
                <div class="arch-name" style="color:#A78BFA;">ML Scorer</div>
                <div class="arch-desc">XGBoost<br>99.4% accuracy</div>
            </div>
            <div class="arch-arrow">→</div>
            <div class="arch-node" style="border-color:#3D2215;">
                <div class="arch-num">04</div>
                <div class="arch-name" style="color:#F97316;">MITRE + SE</div>
                <div class="arch-desc">ATT&CK mapping<br>SE detection</div>
            </div>
            <div class="arch-arrow">→</div>
            <div class="arch-node" style="border-color:#14352A;">
                <div class="arch-num">05</div>
                <div class="arch-name" style="color:#34D399;">LLM Narrator</div>
                <div class="arch-desc">Qwen3-1.7B<br>Ollama local</div>
            </div>
        </div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:0.65rem;color:#2D3A52;margin-top:16px;">
            Regex Gate → ML Scorer → MITRE Mapper → SE Hook → LLM Narrator → Dashboard
        </div>
    </div>
    """, unsafe_allow_html=True)

# ── Stat bar ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="stat-bar">
    <div class="stat-pill">Regex · <b>50 Rules</b></div>
    <div class="stat-pill">XGBoost · <b>99.4%</b></div>
    <div class="stat-pill">MITRE ATT&CK <b>v14</b></div>
    <div class="stat-pill">SE Detection</div>
    <div class="stat-pill">Qwen3-<b>1.7B</b></div>
</div>
""", unsafe_allow_html=True)
st.markdown('<hr class="tm-divider">', unsafe_allow_html=True)

# ── Input ──────────────────────────────────────────────────────────────────────
tab1, tab2 = st.tabs(["Upload Log File", "Paste Log Lines"])
log_lines = []

with tab1:
    uploaded = st.file_uploader("Upload .log or .txt", type=["log", "txt"], label_visibility="collapsed")
    if uploaded:
        content = uploaded.read().decode("utf-8", errors="ignore")
        log_lines = [l.strip() for l in content.splitlines() if l.strip()]
        st.success(f"Loaded {len(log_lines)} log lines from {uploaded.name}")

with tab2:
    raw = st.text_area(
        "Log lines", height=160,
        placeholder="powershell -enc ABC123==\nmimikatz sekurlsa::logonpasswords\nvssadmin delete shadows /all /quiet",
        label_visibility="collapsed"
    )
    if raw:
        log_lines = [l.strip() for l in raw.splitlines() if l.strip()]

analyze_clicked = st.button("⚡  Analyze Logs", disabled=len(log_lines) == 0)

if analyze_clicked and log_lines:
    with st.spinner("Running detection pipeline..."):
        detections = analyze_batch(log_lines)
        detections = [enrich_with_se(d) for d in detections]
        for d in detections:
            if d["source"] == "ml" and d["confidence"] < confidence_threshold:
                d["is_malicious"] = False
                d["technique_id"] = "BENIGN"
        st.session_state["detections"] = detections

# ── Results ────────────────────────────────────────────────────────────────────
if "detections" in st.session_state:
    detections = st.session_state["detections"]
    malicious  = [d for d in detections if d["is_malicious"]]
    benign     = [d for d in detections if not d["is_malicious"]]
    display    = detections if show_benign else malicious

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Logs",  len(detections))
    c2.metric("Malicious",   len(malicious))
    c3.metric("Benign",      len(benign))
    c4.metric("Tactics Hit", len({d["tactic"] for d in malicious}))
    c5.metric("Techniques",  len({d["technique_id"] for d in malicious}))

    st.markdown('<hr class="tm-divider">', unsafe_allow_html=True)

    if not malicious:
        st.success("No malicious activity detected.")
    else:
        top = max(malicious, key=lambda x: x["confidence"])
        conf_pct = int(top["confidence"] * 100)
        sev = "CRITICAL" if conf_pct >= 90 else "HIGH" if conf_pct >= 75 else "MEDIUM"

        st.markdown(f"""
        <div class="top-banner">
            <div class="top-label">Highest Confidence Detection · {sev}</div>
            <div class="top-title">{top['technique_id']} · {top.get('technique_name','')}</div>
            <span class="badge badge-tactic">{top['tactic']}</span>
            <span class="badge badge-{'regex' if top['source']=='regex' else 'ml'}">{top['source'].upper()}</span>
            <span style="color:#EF4444;font-family:'JetBrains Mono',monospace;font-size:0.8rem;font-weight:700;">
                {conf_pct}% confidence
            </span>
            <code class="log-pill">{top['log_line'][:120]}</code>
        </div>
        """, unsafe_allow_html=True)

        if run_narrator:
            st.markdown("### AI Attack Narrative")
            with st.spinner("Qwen3-1.7B generating narrative..."):
                narrative = generate_narrative(detections)
            st.markdown(f'<div class="narrative-box">{narrative}</div>', unsafe_allow_html=True)
            st.markdown('<hr class="tm-divider">', unsafe_allow_html=True)

        st.markdown("### Visual Analysis")
        ch1, ch2 = st.columns(2)

        with ch1:
            tactic_counts = {}
            for d in malicious:
                tactic_counts[d["tactic"]] = tactic_counts.get(d["tactic"], 0) + 1
            fig, ax = plt.subplots(figsize=(6, 3.5))
            fig.patch.set_facecolor('#161B27')
            ax.set_facecolor('#161B27')
            tactics = list(tactic_counts.keys())
            counts  = list(tactic_counts.values())
            colors  = ["#EF4444" if c == max(counts) else "#3B82F6" for c in counts]
            bars = ax.bar(tactics, counts, color=colors, width=0.5, edgecolor='#252D3D', linewidth=0.8)
            for bar in bars:
                h = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2, h + 0.05, str(int(h)),
                        ha='center', va='bottom', color='#A8B8CC', fontsize=9)
            ax.set_title("Detections by Tactic", color='#7A9AB8', fontsize=10, pad=10, fontweight='bold')
            ax.tick_params(colors='#3D5068', labelsize=8)
            for spine in ax.spines.values(): spine.set_color('#252D3D')
            ax.yaxis.grid(True, color='#1E2535', linewidth=0.8)
            ax.set_axisbelow(True)
            plt.xticks(rotation=30, ha='right')
            plt.tight_layout()
            st.pyplot(fig); plt.close(fig)

        with ch2:
            technique_counts = {}
            for d in malicious:
                technique_counts[d['technique_id']] = technique_counts.get(d['technique_id'], 0) + 1
            fig2, ax2 = plt.subplots(figsize=(6, 3.5))
            fig2.patch.set_facecolor('#161B27')
            ax2.set_facecolor('#161B27')
            techs   = list(technique_counts.keys())
            tcounts = list(technique_counts.values())
            tcolors = ["#F97316" if c >= 2 else "#3B82F6" for c in tcounts]
            ax2.barh(techs, tcounts, color=tcolors, height=0.5, edgecolor='#252D3D', linewidth=0.8)
            ax2.set_title("Technique Hit Frequency", color='#7A9AB8', fontsize=10, pad=10, fontweight='bold')
            ax2.tick_params(colors='#3D5068', labelsize=8)
            for spine in ax2.spines.values(): spine.set_color('#252D3D')
            ax2.xaxis.grid(True, color='#1E2535', linewidth=0.8)
            ax2.set_axisbelow(True)
            plt.tight_layout()
            st.pyplot(fig2); plt.close(fig2)

        st.markdown('<hr class="tm-divider">', unsafe_allow_html=True)

        st.markdown("### Severity Breakdown")
        critical = [d for d in malicious if d["confidence"] >= 0.90]
        high     = [d for d in malicious if 0.75 <= d["confidence"] < 0.90]
        medium   = [d for d in malicious if 0.60 <= d["confidence"] < 0.75]
        low      = [d for d in malicious if d["confidence"] < 0.60]
        s1, s2, s3, s4 = st.columns(4)
        s1.metric("Critical ≥90%", len(critical))
        s2.metric("High ≥75%",     len(high))
        s3.metric("Medium ≥60%",   len(medium))
        s4.metric("Low <60%",      len(low))

        st.markdown('<hr class="tm-divider">', unsafe_allow_html=True)
        st.markdown("### Detection Results")

        fcol1, fcol2 = st.columns([3, 1])
        with fcol1:
            all_tactics   = ["All"] + sorted({d["tactic"] for d in malicious})
            tactic_filter = st.selectbox("Filter", all_tactics, label_visibility="collapsed")
        with fcol2:
            sort_opt = st.selectbox("Sort", ["Confidence ↓", "Tactic A-Z"], label_visibility="collapsed")

        filtered = display if tactic_filter == "All" else [d for d in display if d["tactic"] == tactic_filter]
        filtered = sorted(filtered,
                          key=lambda x: x["confidence"] if sort_opt == "Confidence ↓" else x["tactic"],
                          reverse=(sort_opt == "Confidence ↓"))

        for d in filtered:
            conf = d["confidence"]
            cpct = int(conf * 100)
            if cpct >= 90:   sev_cls, sev_lbl, sev_badge = "sev-critical", "Critical", "badge-crit"
            elif cpct >= 75: sev_cls, sev_lbl, sev_badge = "sev-high",     "High",     "badge-high"
            elif cpct >= 60: sev_cls, sev_lbl, sev_badge = "sev-medium",   "Medium",   "badge-med"
            else:            sev_cls, sev_lbl, sev_badge = "sev-low",      "Low",      "badge-low"

            src_badge = "badge-regex" if d["source"] == "regex" else "badge-ml"
            se = d.get("se_analysis")
            se_html = f'<span class="badge badge-se">SE: {se["se_label"]}</span>' if se and se["se_label"] != "benign" else ""

            st.markdown(f"""
            <div class="detect-card {sev_cls}">
                <span class="tech-id">{d['technique_id']}</span>&nbsp;·&nbsp;
                <span class="tech-name">{d.get('technique_name','')}</span><br>
                <span class="badge badge-tactic">{d['tactic']}</span>
                <span class="badge {src_badge}">{d['source'].upper()}</span>
                <span class="badge {sev_badge}">{sev_lbl} · {cpct}%</span>
                {se_html}
                <code class="log-pill">{d['log_line'][:110]}</code>
            </div>
            """, unsafe_allow_html=True)

            with st.expander("Details & Remediation"):
                col_a, col_b = st.columns([1, 2])
                with col_a:
                    st.metric("Confidence", f"{cpct}%")
                    st.metric("Source", d["source"].upper())
                with col_b:
                    st.markdown(f"**Technique:** `{d['technique_id']}` — {d.get('technique_name','')}")
                    st.markdown(f"**Tactic:** {d['tactic']}")
                    if d.get("mitre_url"):    st.markdown(f"**MITRE:** [{d['technique_id']}]({d['mitre_url']})")
                    if d.get("description"):  st.markdown(f"**Description:** {d['description']}")
                    if d.get("remediation"):  st.markdown(f"**Remediation:** {d['remediation']}")
                    if se and se["se_label"] != "benign":
                        st.markdown(f"**SE Analysis:** {se['se_label']} (risk={se['se_risk_score']})")
                st.code(d["log_line"], language="bash")

        st.markdown('<hr class="tm-divider">', unsafe_allow_html=True)
        st.markdown("### Attack Chain Timeline")
        st.caption("Detections in log order — reconstruct attacker kill chain")

        for i, d in enumerate(malicious, 1):
            cpct  = int(d["confidence"] * 100)
            color = "#EF4444" if cpct >= 90 else "#F97316" if cpct >= 75 else "#EAB308" if cpct >= 60 else "#22C55E"
            with st.expander(f"Step {i:02d}  ·  {d['technique_id']}  —  {d.get('technique_name','')}  ·  {d['tactic']}"):
                t1, t2 = st.columns([1, 3])
                with t1:
                    st.markdown(f"**Source:** `{d['source'].upper()}`")
                    st.markdown(f"<span style='color:{color};font-size:1.3rem;font-weight:700;font-family:monospace'>{cpct}%</span>", unsafe_allow_html=True)
                with t2:
                    if d.get("description"):  st.markdown(f"**Description:** {d['description']}")
                    if d.get("remediation"):  st.markdown(f"**Remediation:** {d['remediation']}")
                    se2 = d.get("se_analysis")
                    if se2 and se2["se_label"] != "benign":
                        st.markdown(f"**SE:** {se2['se_label']} · risk={se2['se_risk_score']}")
                st.code(d["log_line"], language="bash")

        st.markdown('<hr class="tm-divider">', unsafe_allow_html=True)

        remediations = generate_remediation_summary(detections)
        if remediations:
            st.markdown("### Remediation Checklist")
            for i, r in enumerate(remediations, 1):
                st.markdown(f'<div class="remed-item"><span class="remed-num">{i:02d}.</span> {r}</div>', unsafe_allow_html=True)
            st.markdown('<hr class="tm-divider">', unsafe_allow_html=True)

        if export_formats:
            st.markdown("### Export Reports")
            os.makedirs("reports", exist_ok=True)
            e1, e2, e3 = st.columns(3)
            if "JSON" in export_formats:
                with e1:
                    path = export_json(detections)
                    with open(path, "rb") as f:
                        st.download_button("Download JSON", data=f, file_name="threatmapper_report.json", mime="application/json", use_container_width=True)
            if "CSV" in export_formats:
                with e2:
                    path = export_csv(detections)
                    with open(path, "rb") as f:
                        st.download_button("Download CSV", data=f, file_name="threatmapper_report.csv", mime="text/csv", use_container_width=True)
            if "ATT&CK Navigator" in export_formats:
                with e3:
                    path = export_navigator(detections)
                    with open(path, "rb") as f:
                        st.download_button("Download Navigator Layer", data=f, file_name="navigator_layer.json", mime="application/json", use_container_width=True)
            st.caption("Upload navigator_layer.json to https://mitre-attack.github.io/attack-navigator")

st.markdown('<hr class="tm-divider">', unsafe_allow_html=True)
st.markdown("""
<p style="text-align:center;font-family:'JetBrains Mono',monospace;font-size:0.62rem;color:#2D3A52;letter-spacing:0.5px;">
ThreatMapper Pro · MITRE ATT&CK Enterprise v14 · ML + Regex + LLM · Python & Streamlit
</p>
""", unsafe_allow_html=True)