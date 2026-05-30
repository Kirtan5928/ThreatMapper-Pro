import streamlit as st
import matplotlib.pyplot as plt
import os
import streamlit.components.v1 as components
from core.pipeline import analyze_batch
from core.se_hook import enrich_with_se
from core.narrator import generate_narrative, generate_remediation_summary
from reporter import export_json, export_csv, export_navigator

st.set_page_config(
    page_title="ThreatMapper Pro",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Syne:wght@400;600;700;800&display=swap');

*, *::before, *::after { box-sizing: border-box; }
.stApp { background: #0F1923; color: #C9D8E8; }
.block-container { padding: 1.5rem 2.5rem 2rem 2.5rem !important; max-width: 100% !important; }
[data-testid="stHeader"]     { display: none !important; }
[data-testid="stToolbar"]    { display: none !important; }
[data-testid="stDecoration"] { display: none !important; }
[data-testid="stSidebar"]    { display: none !important; }
.stDeployButton              { display: none !important; }
#MainMenu                    { display: none !important; }

/* ── Navbar ── */
.navbar {
    display: flex; align-items: center; justify-content: space-between;
    padding: 14px 0 16px 0;
    border-bottom: 1px solid #1A2A3A;
    margin-bottom: 20px;
}
.nav-logo {
    font-family: 'Share Tech Mono', monospace;
    font-size: 1.4rem; color: #00D49A;
    letter-spacing: 4px;
    text-shadow: 0 0 20px #00D49A18;
}
.nav-sub {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.6rem; color: #2A5A6A;
    letter-spacing: 3px; text-transform: uppercase;
    margin-top: 2px;
}
.nav-pills {
    display: flex; gap: 8px; align-items: center;
}
.nav-pill {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.62rem; color: #3A7A8A;
    background: #131E28; border: 1px solid #1A2A3A;
    border-radius: 3px; padding: 3px 10px;
    letter-spacing: 1px;
}
.nav-pill.green { color: #3AC870; border-color: #1A3820; background: #0D1E14; }
.nav-pill.purple{ color: #9A7AE8; border-color: #241848; background: #110D20; }
.nav-pill.teal  { color: #00D49A; border-color: #0A2820; background: #081A12; }

/* ── Settings panel ── */
.settings-panel {
    background: #0B1219;
    border: 1px solid #1A2A3A;
    border-radius: 8px;
    padding: 16px 20px;
    margin-bottom: 20px;
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    align-items: start;
}
.sp-label {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.6rem; color: #2A5A6A;
    letter-spacing: 2px; text-transform: uppercase;
    margin-bottom: 6px; display: block;
}
.pipeline-steps {
    display: flex; gap: 6px; flex-wrap: wrap;
    margin-bottom: 16px;
}
.ps {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.6rem; padding: 3px 8px;
    border-radius: 3px; border: 1px solid #1A2A3A;
    background: #131E28;
}

/* ── Divider ── */
.div-line { border: none; border-top: 1px solid #1A2A3A; margin: 20px 0; }

/* ── Section titles ── */
.sec-title {
    font-family: 'Syne', sans-serif;
    font-size: 1rem; font-weight: 700; color: #8AAFC2;
    letter-spacing: 1px; margin: 0 0 14px 0;
    padding-bottom: 8px; border-bottom: 1px solid #1A2A3A;
    display: block;
}

/* ── Metrics ── */
div[data-testid="metric-container"] {
    background: #131E28 !important;
    border: 1px solid #1A2A3A !important;
    border-radius: 8px !important;
    padding: 16px 12px !important;
    transition: border-color 0.2s;
}
div[data-testid="metric-container"]:hover { border-color: #00D49A40 !important; }
div[data-testid="metric-container"] label {
    color: #3A6A7A !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 0.62rem !important;
    letter-spacing: 2px !important;
    text-transform: uppercase !important;
}
div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
    color: #00D49A !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 1.9rem !important;
}

/* ── Badges ── */
.badge {
    display: inline-block;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.63rem; padding: 2px 8px;
    border-radius: 3px; margin-right: 4px;
}
.b-tactic { background:#132030; color:#6AAAC2; border:1px solid #1A3040; }
.b-regex  { background:#102518; color:#3AC870; border:1px solid #1A3820; }
.b-ml     { background:#181030; color:#9A7AE8; border:1px solid #241848; }
.b-se     { background:#2A1020; color:#E86090; border:1px solid #3A1830; }
.b-crit   { background:#2A0C0C; color:#FF4040; border:1px solid #3A1010; }
.b-high   { background:#2A1800; color:#FF8C2A; border:1px solid #3A2200; }
.b-med    { background:#282000; color:#FFD830; border:1px solid #383000; }
.b-low    { background:#08281A; color:#00D49A; border:1px solid #103820; }

/* ── Detection card ── */
.d-card {
    background: #131E28; border: 1px solid #1A2A3A;
    border-left: 3px solid #00D49A; border-radius: 7px;
    padding: 13px 16px; margin: 7px 0;
    transition: background 0.15s;
}
.d-card:hover { background: #162030; }
.c-crit { border-left-color: #FF4040; }
.c-high { border-left-color: #FF8C2A; }
.c-med  { border-left-color: #FFD830; }
.c-low  { border-left-color: #00D49A; }
.d-tid  { font-family:'Share Tech Mono',monospace; color:#00D49A; font-size:0.78rem; }
.d-tn   { font-family:'Syne',sans-serif; color:#B0C8D8; font-size:0.88rem; font-weight:600; }
.d-log  {
    display:block; margin-top:9px;
    background:#0B1219; border:1px solid #1A2A3A; border-radius:4px;
    padding:7px 11px;
    font-family:'Share Tech Mono',monospace; font-size:0.7rem; color:#3A9A7A;
    word-break:break-all; white-space:pre-wrap;
    max-height:75px; overflow-y:auto;
}

/* ── Top banner ── */
.top-banner {
    background: linear-gradient(135deg, #141C28 0%, #180E22 100%);
    border: 1px solid #FF404030; border-left: 4px solid #FF4040;
    border-radius: 8px; padding: 18px 22px; margin-bottom: 20px;
}
.top-sev   { font-family:'Share Tech Mono',monospace; font-size:0.6rem; color:#FF4040; letter-spacing:3px; margin-bottom:4px; }
.top-title { font-family:'Syne',sans-serif; font-size:1.25rem; font-weight:800; color:#E0EAF4; margin:0 0 8px 0; }

/* ── Narrative ── */
.narrative {
    background:#0D1820; border:1px solid #1A2A3A;
    border-left:3px solid #00D49A; border-radius:7px;
    padding:16px 20px;
    font-family:'Syne',sans-serif; font-size:0.87rem;
    color:#7A9AAA; line-height:1.85;
}

/* ── Kill chain ── */
.kc-wrap {
    display:flex; align-items:center; gap:0;
    overflow-x:auto; padding:4px 0 12px 0; margin:8px 0;
}
.kc-step {
    flex:0 0 auto; min-width:128px;
    background:#131E28; border:1px solid #1A2A3A;
    border-radius:7px; padding:10px 12px;
    font-family:'Share Tech Mono',monospace;
    transition:border-color 0.15s;
}
.kc-step:hover { border-color:#00D49A30; }
.kc-num  { font-size:0.58rem; color:#2A5A6A; letter-spacing:2px; margin-bottom:3px; }
.kc-tech { font-size:0.7rem;  color:#00D49A; margin:2px 0; }
.kc-tact { font-size:0.6rem;  color:#3A6A7A; margin-bottom:4px; }
.kc-conf { font-size:0.68rem; font-weight:700; }
.kc-arr  { color:#2A4A5A; font-size:1.1rem; padding:0 8px; flex-shrink:0; }

/* ── Remediation ── */
.rem-item {
    background:#131E28; border:1px solid #1A2A3A;
    border-left:3px solid #FF8C2A; border-radius:5px;
    padding:10px 14px; margin:5px 0;
    font-family:'Share Tech Mono',monospace; font-size:0.74rem; color:#8AAABB;
    display:flex; gap:10px; align-items:flex-start;
}
.rem-num { color:#FF8C2A; flex-shrink:0; }

/* ── Buttons ── */
.stButton > button {
    background:#131E28 !important; border:1px solid #00D49A !important;
    color:#00D49A !important; font-family:'Share Tech Mono',monospace !important;
    font-size:0.78rem !important; border-radius:5px !important;
    letter-spacing:2px !important; padding:10px 24px !important;
    transition:all 0.15s !important;
}
.stButton > button:hover { background:#00D49A12 !important; box-shadow:0 0 14px #00D49A18 !important; }
.stDownloadButton > button {
    background:#131E28 !important; border:1px solid #1A2A3A !important;
    color:#4A8A9A !important; font-family:'Share Tech Mono',monospace !important;
    font-size:0.7rem !important; border-radius:5px !important; transition:all 0.15s !important;
}
.stDownloadButton > button:hover { border-color:#00D49A30 !important; color:#00D49A !important; }

/* ── Tabs ── */
.stTabs [data-baseweb="tab"] {
    font-family:'Share Tech Mono',monospace !important;
    font-size:0.72rem !important; color:#3A6A7A !important; letter-spacing:1px !important;
}
.stTabs [aria-selected="true"] { color:#00D49A !important; }
.stTabs [data-baseweb="tab-border"] { background:#00D49A !important; }

/* ── Expanders ── */
div[data-testid="stExpander"] {
    border:1px solid #1A2A3A !important;
    border-radius:6px !important; background:#131E28 !important;
}
div[data-testid="stExpander"] summary {
    font-family:'Share Tech Mono',monospace !important;
    font-size:0.72rem !important; color:#4A8A9A !important;
}

/* ── Misc ── */
h2,h3 { color:#8AAFC2 !important; font-family:'Syne',sans-serif !important; }
p, li { color:#8AAABB; }
div[data-baseweb="select"] > div {
    background:#131E28 !important; border-color:#1A2A3A !important;
    color:#8AAABB !important; font-family:'Share Tech Mono',monospace !important;
    font-size:0.72rem !important;
}
label[data-baseweb="checkbox"] span {
    font-family:'Share Tech Mono',monospace !important;
    font-size:0.72rem !important; color:#4A8A9A !important;
}
div[data-testid="stSlider"] > div > div > div {
    background:#00D49A !important;
}
</style>
""", unsafe_allow_html=True)

ARCH_SVG = """
<svg width="100%" viewBox="0 0 900 160" xmlns="http://www.w3.org/2000/svg"
     style="font-family:'Share Tech Mono',monospace;display:block;background:#0B1219;border-radius:6px;">
  <defs><marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto">
    <path d="M2 2L8 5L2 8" fill="none" stroke="#2A4A5A" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
  </marker></defs>
  <rect x="10"  y="25" width="145" height="110" rx="6" fill="#131E28" stroke="#1A2A3A"/>
  <text x="83"  y="50"  text-anchor="middle" fill="#2A5A6A" font-size="9" letter-spacing="2">01</text>
  <text x="83"  y="70"  text-anchor="middle" fill="#00D49A" font-size="11">LOG INPUT</text>
  <text x="83"  y="87"  text-anchor="middle" fill="#2A5A6A" font-size="9">.log / .txt</text>
  <text x="83"  y="102" text-anchor="middle" fill="#2A5A6A" font-size="9">paste / upload</text>
  <text x="83"  y="117" text-anchor="middle" fill="#2A5A6A" font-size="9">Windows · Sysmon</text>
  <line x1="155" y1="80" x2="175" y2="80" stroke="#2A4A5A" marker-end="url(#arr)"/>
  <rect x="177" y="25" width="145" height="110" rx="6" fill="#131E28" stroke="#1A3820"/>
  <text x="250" y="50"  text-anchor="middle" fill="#2A5A6A" font-size="9" letter-spacing="2">02</text>
  <text x="250" y="70"  text-anchor="middle" fill="#3AC870" font-size="11">REGEX GATE</text>
  <text x="250" y="87"  text-anchor="middle" fill="#2A5A6A" font-size="9">50 rules</text>
  <text x="250" y="102" text-anchor="middle" fill="#2A5A6A" font-size="9">fast filter</text>
  <text x="250" y="117" text-anchor="middle" fill="#2A5A6A" font-size="9">patterns.json</text>
  <line x1="322" y1="80" x2="342" y2="80" stroke="#2A4A5A" marker-end="url(#arr)"/>
  <rect x="344" y="25" width="145" height="110" rx="6" fill="#131E28" stroke="#241848"/>
  <text x="417" y="50"  text-anchor="middle" fill="#2A5A6A" font-size="9" letter-spacing="2">03</text>
  <text x="417" y="70"  text-anchor="middle" fill="#9A7AE8" font-size="11">ML SCORER</text>
  <text x="417" y="87"  text-anchor="middle" fill="#2A5A6A" font-size="9">XGBoost</text>
  <text x="417" y="102" text-anchor="middle" fill="#2A5A6A" font-size="9">99.4% accuracy</text>
  <text x="417" y="117" text-anchor="middle" fill="#2A5A6A" font-size="9">16 techniques</text>
  <line x1="489" y1="80" x2="509" y2="80" stroke="#2A4A5A" marker-end="url(#arr)"/>
  <rect x="511" y="25" width="145" height="110" rx="6" fill="#131E28" stroke="#3A1830"/>
  <text x="584" y="50"  text-anchor="middle" fill="#2A5A6A" font-size="9" letter-spacing="2">04</text>
  <text x="584" y="70"  text-anchor="middle" fill="#E86090" font-size="11">MITRE + SE</text>
  <text x="584" y="87"  text-anchor="middle" fill="#2A5A6A" font-size="9">ATT&amp;CK mapping</text>
  <text x="584" y="102" text-anchor="middle" fill="#2A5A6A" font-size="9">SE detection</text>
  <text x="584" y="117" text-anchor="middle" fill="#2A5A6A" font-size="9">enrichment</text>
  <line x1="656" y1="80" x2="676" y2="80" stroke="#2A4A5A" marker-end="url(#arr)"/>
  <rect x="678" y="25" width="145" height="110" rx="6" fill="#131E28" stroke="#103820"/>
  <text x="751" y="50"  text-anchor="middle" fill="#2A5A6A" font-size="9" letter-spacing="2">05</text>
  <text x="751" y="70"  text-anchor="middle" fill="#00D49A" font-size="11">LLM NARRATOR</text>
  <text x="751" y="87"  text-anchor="middle" fill="#2A5A6A" font-size="9">Qwen3-1.7B</text>
  <text x="751" y="102" text-anchor="middle" fill="#2A5A6A" font-size="9">Ollama local</text>
  <text x="751" y="117" text-anchor="middle" fill="#2A5A6A" font-size="9">attack narrative</text>
</svg>"""

# ── Navbar ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="navbar">
    <div>
        <div class="nav-logo">🛡 THREATMAPPER PRO</div>
        <div class="nav-sub">Automated MITRE ATT&CK Detection · ML + Regex + LLM · v2.0</div>
    </div>
    <div class="nav-pills">
        <span class="nav-pill green">REGEX · 50 RULES</span>
        <span class="nav-pill purple">XGBOOST · 99.4%</span>
        <span class="nav-pill">MITRE ATT&CK v14</span>
        <span class="nav-pill">SE DETECTION</span>
        <span class="nav-pill teal">QWEN3-1.7B</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Settings panel ─────────────────────────────────────────────────────────────
with st.expander("⚙️  Settings & Pipeline", expanded=False):
    sp1, sp2, sp3, sp4 = st.columns(4)
    with sp1:
        st.markdown('<span class="sp-label">ML Confidence Threshold</span>', unsafe_allow_html=True)
        confidence_threshold = st.slider("conf", 0.1, 0.9, 0.45, 0.05, label_visibility="collapsed")
    with sp2:
        st.markdown('<span class="sp-label">Display Options</span>', unsafe_allow_html=True)
        show_benign  = st.checkbox("Show Benign Entries", value=False)
        run_narrator = st.checkbox("AI Narrative (Qwen3)", value=True)
    with sp3:
        st.markdown('<span class="sp-label">Export Formats</span>', unsafe_allow_html=True)
        export_formats = st.multiselect("fmt", ["JSON","CSV","ATT&CK Navigator"],
                                        default=["JSON","CSV"], label_visibility="collapsed")
    with sp4:
        st.markdown('<span class="sp-label">Pipeline Info</span>', unsafe_allow_html=True)
        st.markdown("""
        <div style="font-family:'Share Tech Mono',monospace;font-size:0.62rem;color:#2A5A6A;line-height:1.9;">
            Rules: 50 · Techniques: 16<br>
            ML accuracy: 99.4%<br>
            Model: Qwen3-1.7B<br>
            ATT&CK: Enterprise v14
        </div>""", unsafe_allow_html=True)

    st.markdown('<hr class="div-line">', unsafe_allow_html=True)
    components.html(f'<div style="padding:6px;background:#0B1219;border-radius:6px;">{ARCH_SVG}</div>', height=170)
    st.caption("Regex Gate → ML Scorer → MITRE Mapper → SE Hook → LLM Narrator → Dashboard")

st.markdown('<hr class="div-line">', unsafe_allow_html=True)

# defaults if settings panel never opened
if "confidence_threshold" not in dir():
    confidence_threshold = 0.45
if "show_benign" not in dir():
    show_benign = False
if "run_narrator" not in dir():
    run_narrator = True
if "export_formats" not in dir():
    export_formats = ["JSON", "CSV"]

# ── Input ──────────────────────────────────────────────────────────────────────
st.markdown('<span class="sec-title">📂  Log Input</span>', unsafe_allow_html=True)
tab1, tab2 = st.tabs(["📁  Upload Log File", "⌨️  Paste Log Lines"])
log_lines = []

with tab1:
    uploaded = st.file_uploader("file", type=["log","txt"], label_visibility="collapsed")
    if uploaded:
        log_lines = [l.strip() for l in uploaded.read().decode("utf-8", errors="ignore").splitlines() if l.strip()]
        st.success(f"✓ Loaded **{len(log_lines)}** lines from `{uploaded.name}`")

with tab2:
    raw = st.text_area("paste", height=150,
        placeholder="powershell -enc ABC123==\nmimikatz sekurlsa::logonpasswords\nvssadmin delete shadows /all /quiet",
        label_visibility="collapsed")
    if raw:
        log_lines = [l.strip() for l in raw.splitlines() if l.strip()]

st.markdown("<br>", unsafe_allow_html=True)
cb, ci = st.columns([1, 3])
with cb:
    go = st.button("⚡  ANALYZE LOGS", disabled=len(log_lines)==0, use_container_width=True)
with ci:
    if log_lines:
        st.markdown(
            f'<p style="font-family:\'Share Tech Mono\',monospace;font-size:0.68rem;'
            f'color:#2A6A7A;padding-top:12px;">{len(log_lines)} lines ready · regex → ml → mitre → se → narrator</p>',
            unsafe_allow_html=True)

# ── Analyze ────────────────────────────────────────────────────────────────────
if go and log_lines:
    with st.spinner("Running detection pipeline..."):
        dets = analyze_batch(log_lines)
        dets = [enrich_with_se(d) for d in dets]
        for d in dets:
            if d["source"] == "ml" and d["confidence"] < confidence_threshold:
                d["is_malicious"] = False
                d["technique_id"] = "BENIGN"
        os.makedirs("reports", exist_ok=True)
        st.session_state["dets"]      = dets
        st.session_state["path_json"] = export_json(dets)
        st.session_state["path_csv"]  = export_csv(dets)
        st.session_state["path_nav"]  = export_navigator(dets)

# ── Results ────────────────────────────────────────────────────────────────────
if "dets" in st.session_state:
    dets    = st.session_state["dets"]
    mal     = [d for d in dets if d["is_malicious"]]
    ben     = [d for d in dets if not d["is_malicious"]]
    display = dets if show_benign else mal

    st.markdown('<hr class="div-line">', unsafe_allow_html=True)
    st.markdown('<span class="sec-title">📊  Summary</span>', unsafe_allow_html=True)

    c1,c2,c3,c4,c5 = st.columns(5)
    c1.metric("TOTAL LOGS",  len(dets))
    c2.metric("MALICIOUS",   len(mal))
    c3.metric("BENIGN",      len(ben))
    c4.metric("TACTICS HIT", len({d["tactic"] for d in mal}))
    c5.metric("TECHNIQUES",  len({d["technique_id"] for d in mal}))

    if not mal:
        st.markdown('<hr class="div-line">', unsafe_allow_html=True)
        st.success("✅ No malicious activity detected.")
    else:
        st.markdown('<hr class="div-line">', unsafe_allow_html=True)

        # Top detection
        top  = max(mal, key=lambda x: x["confidence"])
        cpct = int(top["confidence"]*100)
        sev  = "CRITICAL" if cpct>=90 else "HIGH" if cpct>=75 else "MEDIUM"
        st.markdown(f"""
        <div class="top-banner">
            <div class="top-sev">🚨 HIGHEST CONFIDENCE DETECTION — {sev}</div>
            <div class="top-title">{top['technique_id']} · {top.get('technique_name','')}</div>
            <span class="badge b-tactic">{top['tactic']}</span>
            <span class="badge {'b-regex' if top['source']=='regex' else 'b-ml'}">{top['source'].upper()}</span>
            <span style="color:#FF4040;font-family:'Share Tech Mono',monospace;font-size:0.82rem;font-weight:700;letter-spacing:1px;">{cpct}% CONFIDENCE</span>
            <code class="d-log">{top['log_line']}</code>
        </div>""", unsafe_allow_html=True)

        # Severity
        sv1,sv2,sv3,sv4 = st.columns(4)
        sv1.metric("🔴 CRITICAL ≥90%", len([d for d in mal if d["confidence"]>=0.90]))
        sv2.metric("🟠 HIGH ≥75%",     len([d for d in mal if 0.75<=d["confidence"]<0.90]))
        sv3.metric("🟡 MEDIUM ≥60%",   len([d for d in mal if 0.60<=d["confidence"]<0.75]))
        sv4.metric("🟢 LOW <60%",      len([d for d in mal if d["confidence"]<0.60]))
        st.markdown('<hr class="div-line">', unsafe_allow_html=True)

        # Kill chain
        st.markdown('<span class="sec-title">⛓  Kill Chain</span>', unsafe_allow_html=True)
        st.caption("Unique tactics in detection order — reconstructed attack progression")
        seen_t, kc = [], []
        for d in mal:
            if d["tactic"] not in seen_t:
                seen_t.append(d["tactic"]); kc.append(d)
        kc_html = '<div class="kc-wrap">'
        for i,d in enumerate(kc):
            cp  = int(d["confidence"]*100)
            col = "#FF4040" if cp>=90 else "#FF8C2A" if cp>=75 else "#FFD830" if cp>=60 else "#00D49A"
            kc_html += f'<div class="kc-step"><div class="kc-num">STEP {i+1:02d}</div><div class="kc-tech">{d["technique_id"]}</div><div class="kc-tact">{d["tactic"]}</div><div class="kc-conf" style="color:{col}">{cp}%</div></div>'
            if i < len(kc)-1: kc_html += '<div class="kc-arr">→</div>'
        kc_html += '</div>'
        st.markdown(kc_html, unsafe_allow_html=True)
        st.markdown('<hr class="div-line">', unsafe_allow_html=True)

        # Narrative
        if run_narrator:
            st.markdown('<span class="sec-title">🤖  AI Attack Narrative</span>', unsafe_allow_html=True)
            with st.spinner("Qwen3-1.7B generating narrative..."):
                narrative = generate_narrative(dets)
            st.markdown(f'<div class="narrative">{narrative}</div>', unsafe_allow_html=True)
            st.markdown('<hr class="div-line">', unsafe_allow_html=True)

        # Charts
        st.markdown('<span class="sec-title">📈  Visual Analysis</span>', unsafe_allow_html=True)
        ch1,ch2 = st.columns(2)
        with ch1:
            tc = {}
            for d in mal: tc[d["tactic"]] = tc.get(d["tactic"],0)+1
            fig,ax = plt.subplots(figsize=(6,3.2))
            fig.patch.set_facecolor('#0F1923'); ax.set_facecolor('#0F1923')
            cnts = list(tc.values())
            ax.bar(list(tc.keys()), cnts,
                   color=["#FF4040" if c==max(cnts) else "#00D49A" for c in cnts],
                   width=0.5, edgecolor='#1A2A3A', linewidth=0.5)
            for i,(k,v) in enumerate(tc.items()):
                ax.text(i, v+0.05, str(v), ha='center', va='bottom', color='#4A8A9A', fontsize=8, fontfamily='monospace')
            ax.set_title("Detections by Tactic", color='#3A6A7A', fontsize=9, pad=8, fontfamily='monospace')
            ax.tick_params(colors='#2A4A5A', labelsize=7)
            for sp in ax.spines.values(): sp.set_visible(False)
            ax.yaxis.grid(True, color='#141E28', linewidth=0.5); ax.set_axisbelow(True)
            plt.xticks(rotation=28, ha='right'); plt.tight_layout(); st.pyplot(fig)
        with ch2:
            tkc = {}
            for d in mal: tkc[d["technique_id"]] = tkc.get(d["technique_id"],0)+1
            fig2,ax2 = plt.subplots(figsize=(6,3.2))
            fig2.patch.set_facecolor('#0F1923'); ax2.set_facecolor('#0F1923')
            tcnts = list(tkc.values())
            ax2.barh(list(tkc.keys()), tcnts,
                     color=["#FF8C2A" if c>=2 else "#00D49A" for c in tcnts],
                     height=0.45, edgecolor='#1A2A3A', linewidth=0.5)
            ax2.set_title("Technique Hit Frequency", color='#3A6A7A', fontsize=9, pad=8, fontfamily='monospace')
            ax2.tick_params(colors='#2A4A5A', labelsize=7)
            for sp in ax2.spines.values(): sp.set_visible(False)
            ax2.xaxis.grid(True, color='#141E28', linewidth=0.5); ax2.set_axisbelow(True)
            plt.tight_layout(); st.pyplot(fig2)
        st.markdown('<hr class="div-line">', unsafe_allow_html=True)

        # Detection results
        st.markdown('<span class="sec-title">📋  Detection Results</span>', unsafe_allow_html=True)
        fc1,fc2,fc3 = st.columns([2,2,1])
        with fc1:
            tf  = st.selectbox("Tactic",    ["All Tactics"]    + sorted({d["tactic"]       for d in mal}), label_visibility="collapsed")
        with fc2:
            tkf = st.selectbox("Technique", ["All Techniques"] + sorted({d["technique_id"] for d in mal}), label_visibility="collapsed")
        with fc3:
            srt = st.selectbox("Sort", ["Conf ↓","Tactic A-Z"], label_visibility="collapsed")

        filt = list(display)
        if tf  != "All Tactics":    filt = [d for d in filt if d["tactic"]       == tf]
        if tkf != "All Techniques": filt = [d for d in filt if d["technique_id"] == tkf]
        filt = sorted(filt, key=lambda x: x["confidence"], reverse=True) if srt=="Conf ↓" \
               else sorted(filt, key=lambda x: x["tactic"])
        st.caption(f"Showing {len(filt)} of {len(display)} detections")

        for d in filt:
            cp  = int(d["confidence"]*100)
            cls = "c-crit" if cp>=90 else "c-high" if cp>=75 else "c-med" if cp>=60 else "c-low"
            lbl = "CRITICAL" if cp>=90 else "HIGH" if cp>=75 else "MEDIUM" if cp>=60 else "LOW"
            bc  = "b-crit"   if cp>=90 else "b-high" if cp>=75 else "b-med"  if cp>=60 else "b-low"
            sb  = "b-regex" if d["source"]=="regex" else "b-ml"
            se  = d.get("se_analysis")
            seh = f'<span class="badge b-se">SE:{se["se_label"]}</span>' if se and se["se_label"]!="benign" else ""
            st.markdown(f"""
            <div class="d-card {cls}">
                <span class="d-tid">{d['technique_id']}</span> · <span class="d-tn">{d.get('technique_name','')}</span><br>
                <span class="badge b-tactic">{d['tactic']}</span>
                <span class="badge {sb}">{d['source'].upper()}</span>
                <span class="badge {bc}">{lbl} · {cp}%</span>{seh}
                <code class="d-log">{d['log_line']}</code>
            </div>""", unsafe_allow_html=True)
            with st.expander("▸ Details & Remediation"):
                da,db = st.columns([1,2])
                with da:
                    st.metric("Confidence", f"{cp}%")
                    st.metric("Source", d["source"].upper())
                    if d.get("mitre_url"): st.markdown(f"[View on MITRE ↗]({d['mitre_url']})")
                with db:
                    st.markdown(f"**`{d['technique_id']}`** — {d.get('technique_name','')}")
                    st.markdown(f"**Tactic:** {d['tactic']}")
                    if d.get("description"): st.markdown(f"**Description:** {d['description']}")
                    if d.get("remediation"): st.info(f"⚡ **Remediation:** {d['remediation']}")
                    if se and se["se_label"]!="benign": st.warning(f"🎭 **SE:** {se['se_label']} · risk={se['se_risk_score']}")
                st.code(d["log_line"], language="bash")

        st.markdown('<hr class="div-line">', unsafe_allow_html=True)

        # Timeline
        st.markdown('<span class="sec-title">⏱  Attack Chain Timeline</span>', unsafe_allow_html=True)
        st.caption("All detections in log order — full kill chain reconstruction")
        for i,d in enumerate(mal,1):
            cp  = int(d["confidence"]*100)
            col = "#FF4040" if cp>=90 else "#FF8C2A" if cp>=75 else "#FFD830" if cp>=60 else "#00D49A"
            with st.expander(f"Step {i:02d}  ·  {d['technique_id']}  ·  {d.get('technique_name','')}  ·  {d['tactic']}"):
                t1,t2 = st.columns([1,3])
                with t1:
                    st.markdown(f"**Source:** `{d['source'].upper()}`")
                    st.markdown(f"<span style='color:{col};font-size:1.5rem;font-family:monospace;font-weight:700'>{cp}%</span>", unsafe_allow_html=True)
                with t2:
                    if d.get("description"): st.markdown(f"**Description:** {d['description']}")
                    if d.get("remediation"): st.info(f"⚡ {d['remediation']}")
                    se2 = d.get("se_analysis")
                    if se2 and se2["se_label"]!="benign": st.warning(f"🎭 SE: {se2['se_label']} · risk={se2['se_risk_score']}")
                st.code(d["log_line"], language="bash")

        st.markdown('<hr class="div-line">', unsafe_allow_html=True)

        # Remediation
        rems = generate_remediation_summary(dets)
        if rems:
            st.markdown('<span class="sec-title">🔧  Remediation Checklist</span>', unsafe_allow_html=True)
            st.markdown("".join([f'<div class="rem-item"><span class="rem-num">{i:02d}</span><span>{r}</span></div>' for i,r in enumerate(rems,1)]), unsafe_allow_html=True)
            st.markdown('<hr class="div-line">', unsafe_allow_html=True)

    # Exports
    st.markdown('<span class="sec-title">📥  Export Reports</span>', unsafe_allow_html=True)
    e1,e2,e3 = st.columns(3)
    with e1:
        if "path_json" in st.session_state:
            with open(st.session_state["path_json"],"rb") as f:
                st.download_button("⬇️ JSON Report", data=f, file_name="threatmapper_report.json", mime="application/json", use_container_width=True)
    with e2:
        if "path_csv" in st.session_state:
            with open(st.session_state["path_csv"],"rb") as f:
                st.download_button("⬇️ CSV Report", data=f, file_name="threatmapper_report.csv", mime="text/csv", use_container_width=True)
    with e3:
        if "path_nav" in st.session_state:
            with open(st.session_state["path_nav"],"rb") as f:
                st.download_button("⬇️ Navigator Layer", data=f, file_name="navigator_layer.json", mime="application/json", use_container_width=True)
    st.caption("Upload navigator_layer.json → https://mitre-attack.github.io/attack-navigator → Open Existing Layer → Upload from local")

# Footer
st.markdown('<hr class="div-line">', unsafe_allow_html=True)
st.markdown('<p style="text-align:center;font-family:\'Share Tech Mono\',monospace;font-size:0.6rem;color:#1A3040;letter-spacing:3px;">THREATMAPPER PRO · MITRE ATT&CK v14 · ML + REGEX + LLM · PYTHON + STREAMLIT</p>', unsafe_allow_html=True)