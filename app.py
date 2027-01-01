import time
from html import escape

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from bsm import BSM
from detector import SybilDetector
from metrics import PerformanceEvaluator
from mitigation import MitigationEngine
from simulator import TrafficSimulator
from trust_engine import TrustEngine

# ---------------------------------------------------------------------------
# Page configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="TrustVANET Security Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Design tokens
# ---------------------------------------------------------------------------
SAGE = "#00FF66"      # Safe
HONEY = "#FF9900"     # Suspicious
ROSE = "#FF0055"      # Blocked Sybil
BUTTER = "#FFEE00"    # Dynamic Threshold (μ-2σ)
LAVENDER = "#B9ADF7"  # Accent
TEXT = "#EEEAF6"
MUTED = "#A29FBE"
GRID = "rgba(255,255,255,0.08)"
FONT = "Nunito, sans-serif"

# ---------------------------------------------------------------------------
# Global stylesheet
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=Nunito:wght@400;600;700&display=swap');

    :root {
        --bg: #181826;
        --side: #1E1E30;
        --surface: #222236;
        --surface-2: #2B2B44;
        --line: rgba(255,255,255,0.07);
        --text: #EEEAF6;
        --muted: #A29FBE;
        --sage: #00FF66;
        --honey: #FF9900;
        --rose: #FF0055;
        --butter: #FFEE00;
        --lavender: #B9ADF7;
    }

    /* ---------- Base ---------- */
    html, body, .stApp, [data-testid="stAppViewContainer"] {
        background: var(--bg) !important;
        color: var(--text) !important;
        font-family: 'Nunito', sans-serif !important;
    }
    [data-testid="stHeader"] { background: transparent !important; }
    #MainMenu, footer { visibility: hidden; }

    [data-testid="stMainBlockContainer"], .block-container {
        max-width: 1240px !important;
        padding: 2.5rem 2.5rem 4rem 2.5rem !important;
    }
    [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] {
        gap: 1.5rem;
    }

    /* ---------- Header ---------- */
    .hero {
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
        gap: 2rem;
        flex-wrap: wrap;
        padding-bottom: 0.5rem;
    }
    .hero h1 {
        font-family: 'Fraunces', serif;
        font-weight: 600;
        font-size: 2.7rem;
        line-height: 1.1;
        margin: 0 0 0.5rem 0;
        color: var(--text);
    }
    .hero p {
        margin: 0;
        max-width: 620px;
        font-size: 1.05rem;
        line-height: 1.5;
        color: var(--muted);
    }
    .live-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.6rem;
        padding: 0.5rem 1.1rem;
        border-radius: 999px;
        background: var(--surface);
        border: 1px solid var(--line);
        font-weight: 700;
        font-size: 0.95rem;
        color: var(--text);
    }
    .live-pill .dot {
        width: 9px; height: 9px; border-radius: 50%;
        background: var(--sage);
        animation: breathe 1.8s ease-in-out infinite;
    }
    .live-pill.paused .dot { background: var(--honey); animation: none; }
    @keyframes breathe {
        0%, 100% { box-shadow: 0 0 0 0 rgba(0,255,102,0.6); }
        50% { box-shadow: 0 0 0 7px rgba(0,255,102,0); }
    }

    /* ---------- Sidebar ---------- */
    section[data-testid="stSidebar"] {
        background: var(--side) !important;
        border-right: 1px solid var(--line) !important;
    }
    section[data-testid="stSidebar"] > div { padding: 1.5rem 0.75rem; }
    section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 1.2rem; }
    section[data-testid="stSidebar"] * { color: var(--text); }
    section[data-testid="stSidebar"] label p {
        font-size: 0.95rem !important;
        font-weight: 700 !important;
        color: var(--text) !important;
    }
    .side-title {
        font-family: 'Fraunces', serif;
        font-size: 1.4rem;
        font-weight: 600;
        margin: 0;
    }
    .side-sub {
        margin: 0.2rem 0 0 0;
        font-size: 0.88rem;
        color: var(--muted) !important;
    }

    /* Selectbox: White background with black font */
    div[data-baseweb="select"] > div {
        background: #FFFFFF !important;
        border-radius: 8px !important;
        min-height: 42px;
    }
    div[data-baseweb="select"] * { color: #000000 !important; }
    div[data-baseweb="popover"] ul,
    div[data-baseweb="popover"] li {
        background: #FFFFFF !important;
        color: #000000 !important;
    }

    /* Buttons */
    section[data-testid="stSidebar"] .stButton button {
        width: 100%;
        border-radius: 10px;
        padding: 0.55rem 0.8rem;
        font-weight: 700;
        font-size: 0.9rem;
    }

    /* ---------- Cards ---------- */
    div[class*="st-key-card_"] {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 18px;
        padding: 1.5rem 1.8rem;
    }
    .card-head h3 {
        font-family: 'Fraunces', serif;
        font-weight: 600;
        font-size: 1.35rem;
        margin: 0;
        color: var(--text);
    }
    .card-head p {
        margin: 0.25rem 0 0 0;
        font-size: 0.92rem;
        color: var(--muted);
    }

    /* ---------- KPI tiles ---------- */
    .kpi {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 18px;
        padding: 1.3rem 1.5rem;
        height: 100%;
    }
    .kpi .label {
        font-size: 0.95rem;
        font-weight: 700;
        color: #FFFFFF !important;
        margin-bottom: 0.5rem;
    }
    .kpi .value {
        font-family: 'Fraunces', serif;
        font-weight: 600;
        font-size: 2.4rem;
        line-height: 1.05;
        color: #FFFFFF !important;
    }
    .kpi .note {
        display: inline-block;
        margin-top: 0.8rem;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.85rem;
        font-weight: 700;
        background: var(--surface-2);
        color: #FFFFFF !important;
    }

    /* ---------- Tables ---------- */
    .tv-wrap { overflow-x: auto; }
    table.tv {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.95rem;
    }
    table.tv th {
        text-align: left;
        padding: 0.6rem 0.9rem;
        font-weight: 700;
        font-size: 0.9rem;
        color: var(--sage);
        border-bottom: 1px solid var(--line);
    }
    table.tv td {
        padding: 0.85rem 0.9rem;
        color: var(--text);
        border-bottom: 1px solid var(--line);
        vertical-align: middle;
    }
    table.tv tr:last-child td { border-bottom: none; }
    table.tv td.payload {
        max-width: 220px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        color: var(--muted);
    }
    table.tv td.best { color: var(--sage); font-weight: 700; }
    .pill {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.85rem;
        font-weight: 700;
    }
    .pill.rose { background: rgba(255,0,85,0.18); color: var(--rose); }
    .pill.honey { background: rgba(255,153,0,0.18); color: var(--honey); }
    .pill.good { background: rgba(0,255,102,0.18); color: var(--sage); }

    .stat-row { display: flex; gap: 1rem; flex-wrap: wrap; margin-bottom: 0.8rem; }
    .stat {
        flex: 1 1 180px;
        background: var(--surface-2);
        border-radius: 14px;
        padding: 1rem 1.2rem;
    }
    .stat .s-label { font-size: 0.88rem; font-weight: 600; color: var(--muted); }
    .stat .s-value {
        font-family: 'Fraunces', serif;
        font-size: 1.8rem;
        font-weight: 600;
        margin-top: 0.2rem;
    }

    .calm {
        display: flex;
        align-items: center;
        gap: 1rem;
        padding: 1.4rem 1.6rem;
        border-radius: 14px;
        background: rgba(0,255,102,0.08);
        color: var(--text);
        font-size: 1rem;
    }
    .calm b { color: var(--sage); }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def html(markup: str) -> None:
    flat = " ".join(line.strip() for line in markup.strip().splitlines())
    st.markdown(flat, unsafe_allow_html=True)


def card_head(title: str, hint: str) -> None:
    html(f'<div class="card-head"><h3>{title}</h3><p>{hint}</p></div>')


def kpi(label: str, value: str, note: str, tone: str = "") -> str:
    return (
        f'<div class="kpi"><div class="label">{label}</div>'
        f'<div class="value">{value}</div>'
        f'<div class="note {tone}">{note}</div></div>'
    )


def render_header(step=None, live=True) -> None:
    pill_class = "live-pill" if live else "live-pill paused"
    pill_text = f"Live, step {step}" if live and step is not None else "Paused"
    html(f"""
        <div class="hero">
          <div>
            <h1>🛡️ TrustVANET</h1>
            <p>Real-time Sybil attack defense using behavioral correlation
            analysis and dynamic adaptive thresholding (&mu; &minus; 2&sigma;).</p>
          </div>
          <div class="{pill_class}"><span class="dot"></span>{pill_text}</div>
        </div>
        """)


def style_fig(fig, height):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, color=TEXT, size=12),
        height=height,
        margin=dict(l=10, r=10, t=10, b=10),
        hoverlabel=dict(bgcolor="#2B2B44", font_family=FONT),
    )
    return fig


# ---------------------------------------------------------------------------
# Simulation initialization helper
# ---------------------------------------------------------------------------
def build_sim():
    cfg = st.session_state.active_config
    st.session_state.simulator = TrafficSimulator(
        cfg["num_honest"], cfg["num_sybil"], cfg["gps_noise"], cfg["scenario"]
    )
    st.session_state.trust_engine = TrustEngine()
    st.session_state.detector = SybilDetector()
    st.session_state.mitigation_engine = MitigationEngine()
    st.session_state.history = []
    st.session_state.frame = None


# ---------------------------------------------------------------------------
# Sidebar controls & explicit Apply button
# ---------------------------------------------------------------------------
st.sidebar.markdown(
    '<p class="side-title">🕹️ Simulation Controls</p>'
    '<p class="side-sub">Adjust parameters and click Apply Changes.</p>',
    unsafe_allow_html=True,
)

scenario = st.sidebar.selectbox(
    "Scenario Selection",
    ["Normal Attack", "Traffic Jam (Edge Case)", "No Attack"],
    key="pending_scenario",
)
num_honest = st.sidebar.slider("Honest Vehicles", 5, 20, 10, key="pending_num_honest")
num_sybil = st.sidebar.slider("Sybil Attackers", 2, 8, 4, key="pending_num_sybil")
gps_noise = st.sidebar.slider("GPS Noise Std Dev (m)", 0.0, 5.0, 2.0, key="pending_gps_noise")
sim_speed = st.sidebar.slider("Simulation Step Delay (s)", 0.01, 0.5, 0.05, key="sim_speed")

run_simulation = st.sidebar.checkbox("▶️ Run Live Simulation", value=True, key="run")

col_btn1, col_btn2 = st.sidebar.columns(2)
apply_changes = col_btn1.button("✅ Apply", type="primary")
reset_sim = col_btn2.button("🔄 Reset")

# Initialize active config session state
if "active_config" not in st.session_state:
    st.session_state.active_config = {
        "scenario": scenario,
        "num_honest": num_honest,
        "num_sybil": num_sybil,
        "gps_noise": gps_noise,
    }
    build_sim()

# Apply changes or reset when explicit buttons are clicked
if apply_changes or reset_sim:
    st.session_state.active_config = {
        "scenario": st.session_state.pending_scenario,
        "num_honest": st.session_state.pending_num_honest,
        "num_sybil": st.session_state.pending_num_sybil,
        "gps_noise": st.session_state.pending_gps_noise,
    }
    build_sim()


# ---------------------------------------------------------------------------
# Pipeline step computation
# ---------------------------------------------------------------------------
def advance():
    ss = st.session_state
    sim = ss.simulator
    bsms, ground_truth = sim.step()
    all_node_ids = {b.vehicle_id for b in bsms}

    trust_scores = ss.trust_engine.evaluate_bsms(bsms)
    adaptive_thresh = ss.detector.get_adaptive_threshold(trust_scores)
    flagged_sybils = ss.detector.detect_sybil_clusters(trust_scores)
    naive_flagged = ss.detector.run_naive_baseline(bsms)
    ss.mitigation_engine.filter_bsms(bsms, flagged_sybils)

    tv = PerformanceEvaluator.calculate_metrics(
        flagged_sybils, ground_truth, all_node_ids
    )
    nv = PerformanceEvaluator.calculate_metrics(
        naive_flagged, ground_truth, all_node_ids
    )

    ss.history.append({
        "step": sim.step_count,
        "scores": trust_scores.copy(),
        "threshold": adaptive_thresh,
    })
    if len(ss.history) > 30:
        ss.history = ss.history[-30:]

    ss.frame = {
        "step": sim.step_count,
        "bsms": bsms,
        "ground_truth": ground_truth,
        "node_ids": all_node_ids,
        "scores": trust_scores,
        "flagged": flagged_sybils,
        "tv": tv,
        "nv": nv,
        "scenario": ss.active_config["scenario"],
    }


# ---------------------------------------------------------------------------
# Drawing functions
# ---------------------------------------------------------------------------
CHART_CONFIG = {"displayModeBar": False}


def draw_kpis(f):
    tpr_diff = float(f["tv"]["TPR"]) - float(f["nv"]["TPR"])
    fpr_diff = float(f["tv"]["FPR"]) - float(f["nv"]["FPR"])
    flagged, truth = f["flagged"], f["ground_truth"]

    m1, m2, m3, m4 = st.columns(4, gap="large")
    m1.markdown(
        kpi("Active vehicle nodes", f"{len(f['node_ids'])}", "Broadcasting now"),
        unsafe_allow_html=True,
    )
    m2.markdown(
        kpi(
            "Isolated Sybil attackers",
            f"{len(flagged)} / {len(truth)}",
            f"{len(flagged)} isolated" if flagged else "0 detected",
            "bad" if flagged else "",
        ),
        unsafe_allow_html=True,
    )
    m3.markdown(
        kpi(
            "TrustVANET detection (TPR)",
            f"{f['tv']['TPR']}%",
            f"{tpr_diff:+.1f}% vs baseline",
            "good" if tpr_diff >= 0 else "bad",
        ),
        unsafe_allow_html=True,
    )
    m4.markdown(
        kpi(
            "False alarm rate (FPR)",
            f"{f['tv']['FPR']}%",
            f"{fpr_diff:+.1f}% vs baseline",
            "good" if fpr_diff <= 0 else "bad",
        ),
        unsafe_allow_html=True,
    )


def draw_map(f):
    map_data = []
    for b in f["bsms"]:
        status = "🟢 Safe Vehicle"
        if b.vehicle_id in f["flagged"]:
            status = "🔴 Blocked Sybil Attacker"
        elif b.vehicle_id in f["ground_truth"] and f["scenario"] != "No Attack":
            status = "🟠 Suspicious Attacker"

        score = f["scores"].get(b.vehicle_id, 100.0)
        marker_size = max(12, int(score / 6))

        map_data.append({
            "Vehicle ID": b.vehicle_id,
            "X (m)": round(b.x, 2),
            "Y (m)": round(b.y, 2),
            "Speed (m/s)": round(b.speed, 2),
            "Trust Score": round(score, 1),
            "Status": status,
            "Dot Size": marker_size,
        })

    df_map = pd.DataFrame(map_data)

    fig = px.scatter(
        df_map,
        x="X (m)",
        y="Y (m)",
        color="Status",
        hover_name="Vehicle ID",
        hover_data=["Speed (m/s)", "Trust Score"],
        size="Dot Size",
        size_max=16,
        color_discrete_map={
            "🟢 Safe Vehicle": SAGE,
            "🔴 Blocked Sybil Attacker": ROSE,
            "🟠 Suspicious Attacker": HONEY,
        },
    )

    style_fig(fig, 440)
    fig.update_layout(
        showlegend=True,
        uirevision="constant",  # Keeps map position fixed during fast streaming
        xaxis=dict(range=[-10, 160], gridcolor=GRID, title="Road Position X (meters)"),
        yaxis=dict(range=[-10, 110], gridcolor=GRID, title="Lane Position Y"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig, use_container_width=True, config=CHART_CONFIG)


def draw_trust(f):
    recent = st.session_state.history[-30:]
    hist_df = []
    for entry in recent:
        for vid, score in entry["scores"].items():
            hist_df.append({
                "Step": entry["step"],
                "Vehicle": vid,
                "Trust Score": score,
            })
        hist_df.append({
            "Step": entry["step"],
            "Vehicle": "DYNAMIC THRESHOLD (μ-2σ)",
            "Trust Score": entry["threshold"],
        })

    df_chart = pd.DataFrame(hist_df)

    fig = px.line(
        df_chart,
        x="Step",
        y="Trust Score",
        color="Vehicle",
        color_discrete_map={"DYNAMIC THRESHOLD (μ-2σ)": BUTTER},
    )

    style_fig(fig, 410)
    fig.update_layout(
        showlegend=True,
        uirevision="constant",  # Smooth real-time trajectory updates
        xaxis=dict(gridcolor=GRID, title="Simulation Step"),
        yaxis=dict(range=[-5, 105], gridcolor=GRID, title="Trust Score"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig, use_container_width=True, config=CHART_CONFIG)


def draw_feed(f):
    flagged = f["flagged"]
    msgs = sorted(f["bsms"], key=lambda b: b.vehicle_id not in flagged)
    shown = msgs[:8]
    rows = ""
    for b in shown:
        dropped = b.vehicle_id in flagged
        verdict = (
            '<span class="pill rose">Dropped</span>'
            if dropped
            else '<span class="pill good">Accepted</span>'
        )
        payload = escape(str(getattr(b, "payload", "")))
        rows += (
            f"<tr><td><b>{escape(str(b.vehicle_id))}</b></td>"
            f"<td>{getattr(b, 'seq_num', '')}</td>"
            f"<td>{round(b.speed, 1)} m/s</td>"
            f'<td class="payload" title="{payload}">{payload}</td>'
            f"<td>{verdict}</td></tr>"
        )
    html(
        '<div class="tv-wrap"><table class="tv"><thead><tr>'
        "<th>Vehicle</th><th>Seq</th><th>Speed</th><th>Payload</th>"
        "<th>Verdict</th></tr></thead>"
        f"<tbody>{rows}</tbody></table></div>"
        f'<p class="card-foot">Showing {len(shown)} of {len(msgs)} messages'
        " received this step, dropped ones first.</p>"
    )


def draw_isolation(f):
    flagged = f["flagged"]
    if not flagged:
        html("""
            <div class="calm"><span class="big">🌿</span>
            <div><b>Network secure.</b><br>All vehicles are operating normally.</div></div>
            """)
        return
    rows = ""
    for vid in flagged:
        b = next((b for b in f["bsms"] if b.vehicle_id == vid), None)
        loc = f"({round(b.x, 1)}, {round(b.y, 1)})" if b else "N/A"
        payload = escape(str(b.payload)) if b else "N/A"
        score = round(f["scores"].get(vid, 0.0), 1)
        rows += (
            f"<tr><td><b>{escape(str(vid))}</b></td>"
            f'<td><span class="pill honey">{score}</span></td>'
            f"<td>{loc}</td>"
            f'<td class="payload" title="{payload}">{payload}</td>'
            f'<td><span class="pill rose">Blocked &amp; dropped</span></td></tr>'
        )
    html(
        '<div class="tv-wrap"><table class="tv"><thead><tr>'
        "<th>Sybil ID</th><th>Trust score</th><th>Location (X, Y)</th>"
        "<th>Spoofed payload</th><th>Mitigation action</th>"
        f"</tr></thead><tbody>{rows}</tbody></table></div>"
    )


def draw_benchmark(f):
    mit = st.session_state.mitigation_engine
    tv, nv = f["tv"], f["nv"]
    html(f"""
        <div class="stat-row">
          <div class="stat"><div class="s-label">Accepted valid messages</div>
            <div class="s-value" style="color:#00FF66">{mit.accepted_count}</div></div>
          <div class="stat"><div class="s-label">Dropped Sybil messages</div>
            <div class="s-value" style="color:#FF0055">{mit.dropped_count}</div></div>
        </div>
        """)
    html(f"""
        <div class="tv-wrap"><table class="tv"><thead><tr>
          <th>Metric</th><th>TrustVANET (proposed)</th><th>Naive baseline (distance only)</th>
        </tr></thead><tbody>
          <tr><td>Detection rate (TPR)</td><td class="best">{tv['TPR']}%</td><td>{nv['TPR']}%</td></tr>
          <tr><td>False alarm rate (FPR)</td><td class="best">{tv['FPR']}%</td><td>{nv['FPR']}%</td></tr>
        </tbody></table></div>
        """)


# ---------------------------------------------------------------------------
# Main Execution Loop
# ---------------------------------------------------------------------------
if run_simulation:
    advance()

f = st.session_state.frame

if f is None:
    render_header(live=False)
    html("""
        <div class="paused-card">
          <h3>Simulation paused</h3>
          Check &ldquo;Run Live Simulation&rdquo; in the sidebar to start streaming telemetry.
        </div>
        """)
else:
    render_header(step=f["step"], live=run_simulation)
    draw_kpis(f)

    with st.container(key="card_map"):
        card_head(
            "Real-time vehicle map",
            "Every dot is the latest message received from a vehicle. Bigger dots carry higher trust.",
        )
        draw_map(f)

    with st.container(key="card_trust"):
        card_head(
            "Dynamic trust decay tracking",
            "Trust score of each vehicle over time. Anyone sinking below the yellow threshold line gets flagged.",
        )
        draw_trust(f)

    with st.container(key="card_feed"):
        card_head(
            "Live message feed",
            "Broadcasts arriving this step and the filtering action taken for each packet.",
        )
        draw_feed(f)

    col_iso, col_bench = st.columns([3, 2], gap="large")
    with col_iso:
        with st.container(key="card_iso"):
            card_head(
                "Sybil attacker isolation panel",
                "Flagged vehicle identities, physical location, and spoofed payloads.",
            )
            draw_isolation(f)
    with col_bench:
        with st.container(key="card_bench"):
            card_head(
                "Performance benchmark",
                "TrustVANET detection metrics compared against the distance-only baseline.",
            )
            draw_benchmark(f)

# Loop refresh when simulation is active
if run_simulation:
    time.sleep(sim_speed)
    st.rerun()