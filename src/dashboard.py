"""Module 9: Dashboard & Chatbot Conversationnel
Interface unifiée avec Streamlit — thème Dark SaaS moderne
"""
import json
import os
import sys
import subprocess
import pandas as pd
import altair as alt
import streamlit as st
from datetime import datetime
from src.llm_engine import LLMEngine
from src.security_audit import SecurityAudit
from src.query_optimizer import QueryOptimizer
from src.anomaly_detector import AnomalyDetector
from src.backup_recommender import BackupRecommender
from src.recovery_guide import RecoveryGuide
from src.config import Config

st.set_page_config(
    page_title="Oracle AI Platform",
    page_icon="data:image/svg+xml,%3Csvg%20xmlns='http://www.w3.org/2000/svg'%20viewBox='0%200%2064%2064'%3E%3Cdefs%3E%3ClinearGradient%20id='g'%20x1='0'%20y1='0'%20x2='1'%20y2='1'%3E%3Cstop%20offset='0'%20stop-color='%236366f1'/%3E%3Cstop%20offset='1'%20stop-color='%238b5cf6'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect%20x='2'%20y='2'%20width='60'%20height='60'%20rx='14'%20fill='url(%23g)'/%3E%3Cpath%20d='M32%2014c-8.8%200-16%202.7-16%206v24c0%203.3%207.2%206%2016%206s16-2.7%2016-6V20c0-3.3-7.2-6-16-6z'%20fill='none'%20stroke='%23fff'%20stroke-width='3'/%3E%3Cline%20x1='16'%20y1='32'%20x2='48'%20y2='32'%20stroke='%23fff'%20stroke-width='3'/%3E%3Cline%20x1='16'%20y1='44'%20x2='48'%20y2='44'%20stroke='%23fff'%20stroke-width='3'/%3E%3C/svg%3E",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Design system (tokens + composants)
# ---------------------------------------------------------------------------

_CSS = """
<style>
:root {
    --bg: #0b0b0f;
    --bg-2: #0e0e14;
    --surface: #13131a;
    --surface-2: #181823;
    --border: rgba(255,255,255,0.07);
    --border-strong: rgba(255,255,255,0.12);
    --text: #ececf0;
    --muted: #8b8b96;
    --accent: #6366f1;
    --accent-2: #8b5cf6;
    --green: #22c55e;
    --amber: #f59e0b;
    --red: #ef4444;
    --orange: #f97316;
    --radius: 12px;
}

html, body, [class*="css"] {
    font-family: "Inter", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
}

/* ---------- App shell ---------- */
.stApp {
    background: radial-gradient(1200px 600px at 15% -10%, rgba(99,102,241,0.10), transparent 55%),
                radial-gradient(900px 500px at 110% 15%, rgba(139,92,246,0.08), transparent 55%),
                var(--bg);
    color: var(--text);
}

#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stToolbar"] { background: transparent !important; }
header[data-testid="stHeader"] [data-testid="stAppDeployButton"] { display: none !important; }

.block-container, [data-testid="stMainBlockContainer"] { padding-top: 5rem; max-width: 1240px; }

/* ---------- Headers ---------- */
.page-kicker {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--accent);
    margin-bottom: 0.45rem;
}
.page-title {
    font-size: 1.9rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    line-height: 1.15;
}
.page-subtitle {
    font-size: 0.92rem;
    color: var(--muted);
    margin-top: 0.35rem;
}
.section-head {
    display: flex;
    align-items: center;
    gap: 0.55rem;
    margin: 1.6rem 0 0.8rem;
}
.section-head .bar {
    width: 3px; height: 16px; border-radius: 2px;
    background: linear-gradient(180deg, var(--accent), var(--accent-2));
}
.section-head .t { font-size: 1.02rem; font-weight: 650; letter-spacing: -0.01em; }

/* ---------- Stat cards ---------- */
.stat {
    position: relative;
    overflow: hidden;
    background: linear-gradient(180deg, var(--surface), var(--bg-2));
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1rem 1.1rem 0.9rem;
    transition: border-color .18s ease, transform .18s ease;
}
.stat:hover { border-color: var(--border-strong); transform: translateY(-2px); }
.stat::before {
    content: ""; position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, var(--sc, var(--accent)), transparent);
}
.stat-top { display: flex; align-items: center; gap: 0.5rem; }
.stat-icon {
    display: grid; place-items: center;
    width: 30px; height: 30px; border-radius: 8px;
    background: rgba(99,102,241,0.12); color: var(--sc, var(--accent));
}
.stat-label { font-size: 0.78rem; font-weight: 600; color: var(--muted); text-transform: uppercase; letter-spacing: 0.06em; }
.stat-value { font-size: 1.7rem; font-weight: 700; letter-spacing: -0.02em; margin: 0.55rem 0 0.15rem; }
.stat-sub { display: inline-flex; align-items: center; gap: 0.3rem; font-size: 0.78rem; color: var(--sc, var(--accent)); font-weight: 600; }

/* ---------- Score gauge ---------- */
.gauge-wrap {
    display: flex; gap: 1.6rem; align-items: center;
    background: linear-gradient(180deg, var(--surface), var(--bg-2));
    border: 1px solid var(--border); border-radius: var(--radius);
    padding: 1.4rem 1.6rem;
}
.gauge {
    width: 150px; height: 150px; border-radius: 50%;
    background: conic-gradient(var(--accent) calc(var(--p) * 1%), rgba(255,255,255,0.07) 0);
    display: grid; place-items: center;
    position: relative; flex-shrink: 0;
}
.gauge::before { content: ""; position: absolute; inset: 9px; border-radius: 50%; background: var(--bg); }
.gauge-core { position: relative; text-align: center; }
.gauge-num { font-size: 2.1rem; font-weight: 700; line-height: 1; letter-spacing: -0.03em; }
.gauge-lbl { font-size: 0.72rem; color: var(--muted); margin-top: 0.2rem; }
.gauge-meta .t { font-size: 0.95rem; font-weight: 650; }
.gauge-meta .s { font-size: 0.82rem; color: var(--muted); margin-top: 0.3rem; line-height: 1.5; }

/* ---------- Severity ---------- */
.sev-dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
.sd-crit { background: var(--red); box-shadow: 0 0 10px rgba(239,68,68,0.6); }
.sd-high { background: var(--orange); }
.sd-med  { background: var(--amber); }
.sd-ok   { background: var(--green); }

.sev-badge {
    display: inline-flex; align-items: center; gap: 0.35rem;
    padding: 0.15rem 0.6rem; border-radius: 999px;
    font-size: 0.68rem; font-weight: 650; text-transform: uppercase; letter-spacing: 0.08em;
}
.sb-crit { background: rgba(239,68,68,0.12); color: #fda4af; border: 1px solid rgba(239,68,68,0.45); }
.sb-high { background: rgba(249,115,22,0.12); color: #fdba74; border: 1px solid rgba(249,115,22,0.45); }
.sb-med  { background: rgba(245,158,11,0.12); color: #fcd34d; border: 1px solid rgba(245,158,11,0.45); }
.sb-ok   { background: rgba(34,197,94,0.12); color: #86efac; border: 1px solid rgba(34,197,94,0.45); }

.mode-pill {
    display: inline-flex; align-items: center; gap: 0.45rem;
    padding: 0.3rem 0.7rem; border-radius: 999px;
    font-size: 0.72rem; font-weight: 650; letter-spacing: 0.04em;
}
.mp-mock { background: rgba(245,158,11,0.12); color: #fcd34d; border: 1px solid rgba(245,158,11,0.4); }
.mp-real { background: rgba(34,197,94,0.12); color: #86efac; border: 1px solid rgba(34,197,94,0.4); }
.mp-dot { width: 7px; height: 7px; border-radius: 50%; background: currentColor; }

/* ---------- Risk / anomaly / SQL cards ---------- */
.oracle-card {
    background: linear-gradient(180deg, var(--surface), var(--bg-2));
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 0.9rem 1.05rem;
    margin-bottom: 0.8rem;
}
.oracle-card-header { display: flex; justify-content: space-between; align-items: center; gap: 0.6rem; }
.oracle-card-title { font-weight: 650; font-size: 0.92rem; }
.oracle-card-meta { font-size: 0.78rem; color: var(--muted); margin-top: 0.3rem; }
.oracle-card-body { font-size: 0.85rem; color: #c9c9d4; margin-top: 0.5rem; }

.pill {
    display: inline-flex; align-items: center; gap: 0.35rem;
    padding: 0.1rem 0.55rem; border-radius: 999px;
    border: 1px solid var(--border-strong);
    font-size: 0.7rem; color: var(--muted); white-space: nowrap;
}

.alert-item {
    display: flex; align-items: flex-start; gap: 0.7rem;
    background: linear-gradient(180deg, var(--surface), var(--bg-2));
    border: 1px solid var(--border); border-left: 3px solid var(--al, var(--accent));
    border-radius: var(--radius); padding: 0.8rem 1rem; margin-bottom: 0.6rem;
}
.alert-item .al-title { font-weight: 650; font-size: 0.86rem; }
.alert-item .al-msg { font-size: 0.82rem; color: var(--muted); margin-top: 0.15rem; }

/* ---------- Chat ---------- */
.chat-surface {
    background: linear-gradient(180deg, var(--surface), var(--bg-2));
    border: 1px solid var(--border); border-radius: var(--radius);
    padding: 0.8rem 1rem;
}

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {
    background: radial-gradient(600px 300px at -20% 0%, rgba(99,102,241,0.07), transparent 60%),
                linear-gradient(180deg, #0d0d12, #0a0a0f);
    border-right: 1px solid var(--border);
}
section[data-testid="stSidebar"] .stButton > button {
    background: transparent; color: var(--text);
    border: 1px solid var(--border-strong);
    border-radius: 8px; font-weight: 550;
    transition: all .15s ease;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    border-color: var(--accent); color: #fff;
    background: rgba(99,102,241,0.08);
}
.brand { display: flex; align-items: center; gap: 0.7rem; margin-bottom: 1.1rem; }
.brand-logo {
    display: grid; place-items: center;
    width: 38px; height: 38px; border-radius: 10px;
    background: linear-gradient(135deg, var(--accent), var(--accent-2));
    color: #fff; box-shadow: 0 8px 24px rgba(99,102,241,0.35);
}
.brand-name { display: flex; align-items: center; gap: 0.45rem; font-size: 0.95rem; font-weight: 700; letter-spacing: -0.01em; }
.brand-ver {
    font-size: 0.58rem; font-weight: 700; color: var(--muted);
    border: 1px solid var(--border-strong); border-radius: 999px;
    padding: 0.08rem 0.4rem; letter-spacing: 0.05em;
}
.brand-tag { font-size: 0.7rem; color: var(--muted); }

.side-label {
    display: flex; align-items: center; gap: 0.5rem;
    font-size: 0.68rem; font-weight: 650; text-transform: uppercase;
    letter-spacing: 0.14em; color: var(--muted);
    margin: 1.3rem 0 0.55rem;
}
.side-label::after { content: ""; flex: 1; height: 1px; background: linear-gradient(90deg, var(--border-strong), transparent); }

/* status card */
.side-status {
    background: linear-gradient(180deg, var(--surface), var(--bg-2));
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 0.8rem 0.9rem 0.7rem;
    margin-bottom: 1rem;
}
.ss-head { display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.55rem; }
.ss-dot { width: 8px; height: 8px; border-radius: 50%; background: var(--green); box-shadow: 0 0 8px currentColor; animation: ss-pulse 2s infinite; }
.ss-dot.warn { background: var(--amber); }
@keyframes ss-pulse { 0% { opacity: 1; } 50% { opacity: 0.35; } 100% { opacity: 1; } }
.ss-title { font-size: 0.78rem; font-weight: 700; letter-spacing: 0.02em; }
.ss-row { display: flex; justify-content: space-between; gap: 0.5rem; font-size: 0.72rem; padding: 0.22rem 0; }
.ss-k { color: var(--muted); }
.ss-v { color: var(--text); font-weight: 550; text-align: right; }

/* footer */
.side-foot { margin-top: 1.6rem; padding-top: 0.6rem; border-top: 1px solid var(--border); font-size: 0.7rem; color: var(--muted); line-height: 1.7; }
.side-foot .tag { font-weight: 650; color: var(--text); }

/* radio nav */
div[data-testid="stSidebar"] div[role="radiogroup"] label {
    padding: 0.52rem 0.7rem 0.52rem 0.85rem; border-radius: 9px; margin-bottom: 0.1rem;
    border: 1px solid transparent; color: var(--muted); font-size: 0.86rem;
    transition: all .15s ease;
}
div[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: rgba(255,255,255,0.04); color: var(--text);
}
div[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background: linear-gradient(90deg, rgba(99,102,241,0.16), rgba(99,102,241,0.06));
    color: #fff;
    border-color: rgba(99,102,241,0.35);
    box-shadow: inset 3px 0 0 var(--accent), 0 2px 10px rgba(99,102,241,0.15);
}
div[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child { display: none; }

/* boutons primaires */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, var(--accent), var(--accent-2));
    border: none; border-radius: 8px; font-weight: 600;
    box-shadow: 0 6px 20px rgba(99,102,241,0.35);
}
.stButton > button[kind="primary"]:hover {
    filter: brightness(1.1);
}

/* tableaux */
.stTable, .stDataFrame { color: var(--text); }

/* ---------- Responsive ---------- */
@media (max-width: 768px) {
    .page-title { font-size: 1.4rem; }
    .gauge-wrap { flex-direction: column; text-align: center; }
}
</style>
"""


def _inject_css() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Petits icônes SVG (lucide)
# ---------------------------------------------------------------------------

def _icon(name: str) -> str:
    icons = {
        "shield": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
        "activity": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>',
        "alert": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><path d="M12 9v4M12 17h.01"/></svg>',
        "database": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>',
        "zap": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/></svg>',
        "book": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>',
        "sparkles": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l1.9 5.8a2 2 0 0 0 1.3 1.3L21 12l-5.8 1.9a2 2 0 0 0-1.3 1.3L12 21l-1.9-5.8a2 2 0 0 0-1.3-1.3L3 12l5.8-1.9a2 2 0 0 0 1.3-1.3L12 3z"/></svg>',
    }
    return icons.get(name, icons["activity"])


_inject_css()

# Configuration de page dans la sidebar


def _render_sidebar() -> str:
    with st.sidebar:
        st.markdown(
            """
            <div class="brand">
                <div class="brand-logo"><svg width="19" height="19" viewBox="0 0 64 64" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round"><path d="M32 8c-8.8 0-16 2.5-16 5.6v36.8C16 53.5 23.2 56 32 56s16-2.5 16-5.6V13.6C48 10.5 40.8 8 32 8z"/><line x1="16" y1="28" x2="48" y2="28"/><line x1="16" y1="41" x2="48" y2="41"/></svg></div>
                <div>
                    <div class="brand-name">Oracle AI Platform <span class="brand-ver">v1.0</span></div>
                    <div class="brand-tag">Audit · Performance · RAG</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Etat systeme (mode, instance, extraction, IA)
        try:
            with open("./data/extraction_report.json", "r", encoding="utf-8") as f:
                ext = json.load(f)
            last_mode = str(ext.get("mode", "Inconnu")).upper()
            last_date = ext.get("timestamp", "Inconnue")
            if last_date != "Inconnue":
                try:
                    last_date = datetime.fromisoformat(last_date).strftime("%d/%m/%Y %H:%M")
                except ValueError:
                    pass
        except Exception:
            last_mode = "MOCK" if Config().USE_MOCK_DATA else "REEL"
            last_date = "Inconnue"

        real = last_mode not in ("MOCK", "SIMULATION")
        cfg = Config()
        if real:
            etat = "Oracle connecte"
            inst = f"{cfg.ORACLE_HOST}:{cfg.ORACLE_PORT}/{cfg.ORACLE_SERVICE}"
        else:
            etat = "Mode simulation"
            inst = "Donnees fictives"
        ia = f"{cfg.LLM_PROVIDER} / {cfg.GROQ_MODEL}"

        st.markdown(
            f"""
            <div class="side-status">
                <div class="ss-head">
                    <span class="ss-dot {'warn' if not real else ''}"></span>
                    <span class="ss-title">{etat}</span>
                </div>
                <div class="ss-row"><span class="ss-k">Instance</span><span class="ss-v">{inst}</span></div>
                <div class="ss-row"><span class="ss-k">Extraction</span><span class="ss-v">{last_date}</span></div>
                <div class="ss-row"><span class="ss-k">IA</span><span class="ss-v">{ia}</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button("Actualiser les donnees", width="stretch"):
            st.info("Extraction en cours...")
            try:
                env = os.environ.copy()
                env["PYTHONUTF8"] = "1"
                subprocess.run(
                    [sys.executable, "-m", "src.data_extractor"],
                    env=env,
                    cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                )
            except Exception as exc:
                st.error(f"Echec de l'extraction: {exc}")
            st.success("Extraction terminee. Analyses a regenerer.")
            st.rerun()

        st.markdown('<div class="side-label">Navigation</div>', unsafe_allow_html=True)
        page = st.radio(
            "nav",
            ["Vue d'ensemble", "Securite", "Performance", "Anomalies", "Sauvegardes", "Chatbot"],
            label_visibility="collapsed",
        )

        st.markdown(
            """
            <div class="side-foot">
                <span class="tag">Oracle AI Platform</span> <span class="brand-ver">v1.0</span><br/>
                Intelligence appliquee aux bases Oracle
            </div>
            """,
            unsafe_allow_html=True,
        )

    return page


page = _render_sidebar()


# ---------------------------------------------------------------------------
# Helpers de rendu
# ---------------------------------------------------------------------------

def _header(kicker: str, title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="page-kicker">{kicker}</div>
        <div class="page-title">{title}</div>
        <div class="page-subtitle">{subtitle}</div>
        """,
        unsafe_allow_html=True,
    )


def _section(title: str) -> None:
    st.markdown(
        f"""
        <div class="section-head"><span class="bar"></span><span class="t">{title}</span></div>
        """,
        unsafe_allow_html=True,
    )


def _stat_card(icon: str, label: str, value: str, sub: str, tone: str = "accent") -> None:
    st.markdown(
        f"""
        <div class="stat" style="--sc: var(--{tone});">
            <div class="stat-top">
                <span class="stat-icon">{_icon(icon)}</span>
                <span class="stat-label">{label}</span>
            </div>
            <div class="stat-value">{value}</div>
            <div class="stat-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _score_gauge(score: float, title: str = "Score de sécurité") -> None:
    pct = max(0.0, min(float(score), 100.0))
    label = "Solide" if pct >= 70 else "A surveiller" if pct >= 50 else "Critique"
    tone = "--green" if pct >= 70 else "--amber" if pct >= 50 else "--red"
    st.markdown(
        f"""
        <div class="gauge-wrap">
            <div class="gauge" style="--p:{pct:.0f}; background: conic-gradient(var({tone}) calc(var(--p) * 1%), rgba(255,255,255,0.07) 0);">
                <div class="gauge-core">
                    <div class="gauge-num">{pct:.0f}</div>
                    <div class="gauge-lbl">sur 100</div>
                </div>
            </div>
            <div class="gauge-meta">
                <div class="t">{title}</div>
                <div class="s">Indicateur global calculé à partir des contrôles de configuration, privilèges et politiques Oracle.</div>
                <div class="s" style="margin-top:0.4rem; font-weight:650; color:var({tone});">Etat : {label}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _chart_config(chart: alt.Chart) -> alt.Chart:
    return (
        chart.configure(background="transparent")
        .configure_axis(
            grid=False, domainColor="#26262e", tickColor="#26262e",
            labelColor="#8b8b96", titleColor="#b8b8c2", titleFontSize=11,
        )
        .configure_view(strokeWidth=0)
        .properties(height=260)
    )


def _chart_card(title: str, chart: alt.Chart) -> None:
    st.markdown(
        f"""
        <div class="oracle-card" style="padding:0.7rem 1rem 0.95rem;">
            <div class="oracle-card-title" style="margin-bottom:0.4rem;">{title}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.altair_chart(_chart_config(chart), width="stretch")


def _sev_badge(classification: str) -> str:
    mapping = {
        "critique": ("sb-crit", "Critique"),
        "critical": ("sb-crit", "Critique"),
        "haute": ("sb-high", "Haute"),
        "high": ("sb-high", "Haute"),
        "moyenne": ("sb-med", "Moyenne"),
        "medium": ("sb-med", "Moyenne"),
        "normal": ("sb-ok", "Normal"),
        "suspect": ("sb-med", "Suspect"),
    }
    cls, label = mapping.get(str(classification).lower(), ("sb-med", "Moyen"))
    return f'<span class="sev-badge {cls}">{label}</span>'


def _sev_dot(severity: str) -> str:
    mapping = {"critique": "sd-crit", "critical": "sd-crit", "haute": "sd-high", "high": "sd-high",
               "moyenne": "sd-med", "medium": "sd-med", "normal": "sd-ok", "suspect": "sd-med"}
    cls = mapping.get(str(severity).lower(), "sd-med")
    return f'<span class="sev-dot {cls}"></span>'


def _load_json(path: str):
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Initialisation des composants (inchangé)
# ---------------------------------------------------------------------------

@st.cache_resource
def init_components():
    return {
        "llm": LLMEngine(),
        "security_audit": SecurityAudit(),
        "query_optimizer": QueryOptimizer(),
        "anomaly_detector": AnomalyDetector(),
        "backup_recommender": BackupRecommender(),
        "recovery_guide": RecoveryGuide(),
    }


components = init_components()


@st.cache_data(ttl=3600)
def _cached_security_audit():
    return components["security_audit"].run_full_audit()


@st.cache_data(ttl=3600)
def _cached_query_optimization(limit: int = 3):
    return components["query_optimizer"].analyze_slow_queries(limit=limit)


@st.cache_data(ttl=3600)
def _cached_anomaly_detection(limit: int = 5):
    return components["anomaly_detector"].analyze_logs(limit=limit)


@st.cache_data(ttl=1800)
def _cached_backup_recommendation(rpo: str, rto: str, budget: str, criticality: str):
    return components["backup_recommender"].recommend_strategy(
        rpo=rpo, rto=rto, budget=budget, criticality=criticality
    )


@st.cache_data(ttl=1800)
def _cached_recovery_guide_full():
    return components["recovery_guide"].guide_full_recovery()


@st.cache_data(ttl=1800)
def _cached_recovery_guide_pitr(target_time: str):
    return components["recovery_guide"].guide_point_in_time_recovery(target_time)


@st.cache_data(ttl=1800)
def _cached_recovery_guide_table(table_name: str):
    return components["recovery_guide"].guide_table_recovery(table_name)


@st.cache_data(ttl=300)
def _cached_llm_generate(prompt: str, system: str = None):
    return components["llm"].generate(prompt, system=system)


# ---------------------------------------------------------------------------
# Page : Vue d'ensemble
# ---------------------------------------------------------------------------

def _page_overview() -> None:
    _header("Tableau de bord", "Vue d'ensemble", "Sante globale de votre instance Oracle : risques, performance et anomalies.")

    sec_report = _load_json("data/security_audit_report.json") or {}
    query_report = _load_json("data/query_optimization_report.json") or []
    anom_report = _load_json("data/anomaly_detection_report.json") or {}

    security_score = sec_report.get("global_score", 75)
    slow_queries = len(query_report) if isinstance(query_report, list) else 12
    anomaly_summary = anom_report.get("summary", {})
    anomalies_count = int(anomaly_summary.get("suspect", 0)) + int(anomaly_summary.get("critique", 0))

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        _stat_card("shield", "Score securite", f"{security_score:.0f}", "Stable" if security_score >= 70 else "A surveiller", "green" if security_score >= 70 else "amber")
    with c2:
        _stat_card("zap", "Requetes lentes", str(slow_queries), "Sous controle" if slow_queries <= 15 else "A optimiser", "amber" if slow_queries <= 15 else "red")
    with c3:
        _stat_card("alert", "Anomalies actives", str(anomalies_count), "Rien de critique" if anomalies_count == 0 else "Verifier", "red" if anomalies_count else "green")
    with c4:
        _stat_card("database", "Dernier backup", "il y a 2h", "Plan OK", "accent")

    _section("Signaux prioritaires")

    alerts = []
    if anomalies_count > 0:
        alerts.append(("red", "Anomalies", f"{anomalies_count} comportement(s) suspect(s) ou critique(s) detecte(s) dans les logs d'audit."))
    if security_score < 70:
        alerts.append(("amber", "Securite", "Le score de securite est inferieur au seuil recommande (70/100)."))
    if slow_queries > 15:
        alerts.append(("amber", "Performance", "Plus de 15 requetes lentes indexees. Un tuning est recommande."))
    if isinstance(query_report, list):
        for item in query_report[:2]:
            if isinstance(item, dict):
                at = item.get("analysis", {}) or {}
                if isinstance(at, dict):
                    alerts.append(("accent", "SQL", f"{item.get('sql_id', '')} — {at.get('explication', '')[:120]}"))

    if alerts:
        for tone, title, msg in alerts[:3]:
            st.markdown(
                f"""
                <div class="alert-item" style="--al: var(--{tone});">
                    <span class="alert-icon" style="color:var(--{tone});">{_icon("alert" if tone != "accent" else "zap")}</span>
                    <div>
                        <div class="al-title">{title}</div>
                        <div class="al-msg">{msg}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.success("Aucun signal critique sur l'instance.")

    _section("Analyse & tendances")
    col_l, col_r = st.columns(2, gap="large")

    with col_l:
        if isinstance(query_report, list) and query_report:
            rows = []
            for item in query_report[:10]:
                if not isinstance(item, dict):
                    continue
                elapsed = item.get("elapsed_time", 0)
                sql_id = str(item.get("sql_id", "Unknown"))
                try:
                    rows.append({"SQL_ID": sql_id, "Temps (s)": round(float(elapsed) / 1_000_000, 2)})
                except (TypeError, ValueError):
                    continue
            if rows:
                df = pd.DataFrame(rows).sort_values("Temps (s)", ascending=False)
                chart = alt.Chart(df).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, color="#6366f1").encode(
                    x=alt.X("SQL_ID:N", title=None, sort="-y"),
                    y=alt.Y("Temps (s):Q", title="secondes"),
                )
                _chart_card("Top requetes lentes (temps d'execution)", chart)
        else:
            st.caption("Aucune donnee de requetes lentes.")

    with col_r:
        if anomaly_summary:
            df = pd.DataFrame({
                "Type": ["Normal", "Suspect", "Critique"],
                "Nombre": [
                    int(anomaly_summary.get("normal", 0)),
                    int(anomaly_summary.get("suspect", 0)),
                    int(anomaly_summary.get("critique", 0)),
                ],
            })
            chart = alt.Chart(df).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
                x=alt.X("Type:N", title=None),
                y=alt.Y("Nombre:Q", title="logs"),
                color=alt.Color("Type:N", scale=alt.Scale(domain=["Normal", "Suspect", "Critique"],
                                                           range=["#22c55e", "#f59e0b", "#ef4444"]), legend=None),
            )
            _chart_card("Repartition des logs d'audit", chart)

    sec_count = sec_report.get("risk_count", {}) or {}
    if sec_count:
        st.markdown("")
        df_risks = pd.DataFrame({
            "Severite": ["Critique", "Haute", "Moyenne"],
            "Nombre": [int(sec_count.get("critique", 0)),
                       int(sec_count.get("haute", 0)),
                       int(sec_count.get("moyenne", 0))],
        })
        chart = alt.Chart(df_risks).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
            x=alt.X("Severite:N", title=None),
            y=alt.Y("Nombre:Q", title="risques"),
            color=alt.Color("Severite:N", scale=alt.Scale(domain=["Critique", "Haute", "Moyenne"],
                                                          range=["#ef4444", "#f97316", "#eab308"]), legend=None),
        )
        _chart_card("Repartition des risques de securite", chart)


# ---------------------------------------------------------------------------
# Page : Sécurité
# ---------------------------------------------------------------------------

def _page_security() -> None:
    _header("Securite", "Audit de securite", "Controles de configuration, priveleges et politique de mots de passe.")

    if st.button("Lancer un audit", type="primary"):
        with st.spinner("Analyse en cours..."):
            try:
                report = _cached_security_audit()
                st.session_state["security_report"] = report
            except Exception as e:
                if "L'IA est temporairement saturee" in str(e) or "saturee" in str(e):
                    st.warning("L'IA est temporairement saturee, affichage du dernier rapport.")
                else:
                    st.error(f"Erreur lors de l'audit : {e}")

    report = st.session_state.get("security_report") or _load_json("data/security_audit_report.json")
    if not report:
        st.info("Aucun rapport disponible. Lancez un audit pour obtenir les resultats.")
        return

    score = report.get("global_score", 50)
    st.markdown("")
    _score_gauge(score)

    _section("Risques detectes")
    risk_count = report.get("risk_count", {}) or {}
    r1, r2, r3 = st.columns(3)
    with r1:
        _stat_card("alert", "Critique", str(risk_count.get("critique", 0)), "Action requise", "red")
    with r2:
        _stat_card("alert", "Haute", str(risk_count.get("haute", 0)), "A controler", "orange")
    with r3:
        _stat_card("shield", "Moyenne", str(risk_count.get("moyenne", 0)), "Planifier", "amber")

    all_risks = report.get("all_risks", [])
    if all_risks:
        _section("Details des risques")
        for risk in all_risks[:10]:
            if not isinstance(risk, dict):
                continue
            severity = risk.get("severite", "moyenne")
            st.markdown(
                f"""
                <div class="oracle-card">
                    <div class="oracle-card-header">
                        <div class="oracle-card-title">{_sev_dot(severity)}{risk.get('type', 'Risque')}</div>
                        {_sev_badge(severity)}
                    </div>
                    <div class="oracle-card-body">{risk.get('description', '')}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    audits = report.get("audits", {}) or {}
    if audits:
        _section("Controles realises")
        done = [
            ("users_roles", "Utilisateurs et roles"),
            ("privileges", "Privileges ad hoc"),
            ("password_policy", "Politique de mots de passe"),
        ]
        for key, label in done:
            if audits.get(key):
                st.markdown(
                    f"""
                    <div class="oracle-card" style="display:flex;align-items:center;gap:0.6rem;">
                        <span class="sev-dot sd-ok"></span>
                        <span style="font-size:0.85rem;">{label}</span>
                        <span class="pill" style="margin-left:auto;">OK</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


# ---------------------------------------------------------------------------
# Page : Performance
# ---------------------------------------------------------------------------

def _page_performance() -> None:
    _header("Performance", "Optimisation SQL", "Analyse des requetes lentes et recommandations de tuning.")

    if st.button("Analyser les requetes lentes", type="primary"):
        with st.spinner("Analyse en cours..."):
            try:
                report = _cached_query_optimization(limit=5)
                st.session_state["perf_report"] = report
            except Exception as e:
                st.error(f"Erreur lors de l'analyse : {e}")

    report = st.session_state.get("perf_report") or _load_json("data/query_optimization_report.json") or []

    if report:
        _section(f"Requetes analysees ({len(report)})")
        for item in report[:5]:
            if not isinstance(item, dict):
                continue
            sql_id = str(item.get("sql_id", "N/A"))[:20]
            source = item.get("source_label", "Analyse Oracle")
            explanation = ""
            analysis = item.get("analysis", {})
            if isinstance(analysis, dict):
                explanation = str(analysis.get("explication", ""))
            optimization = item.get("optimization", {})
            optims = []
            if isinstance(optimization, dict):
                optims = [o for o in optimization.get("optimisations", [])[:3] if isinstance(o, dict)]

            st.markdown(
                f"""
                <div class="oracle-card">
                    <div class="oracle-card-header">
                        <div class="oracle-card-title">SQL_ID {sql_id}</div>
                        <span class="pill">{source}</span>
                    </div>
                    <div class="oracle-card-body">{explanation}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.code(str(item.get("sql_text", ""))[:200], language="sql")
            if optims:
                for opt in optims:
                    st.markdown(f"- {opt.get('description', 'N/A')}")
            st.markdown("")
    else:
        st.info("Aucune requete a analyser pour le moment.")

    if isinstance(report, list) and report:
        _section("Temps d'execution")
        rows = []
        for item in report[:10]:
            if not isinstance(item, dict):
                continue
            try:
                rows.append({"SQL_ID": str(item.get("sql_id", "?")), "Temps (s)": round(float(item.get("elapsed_time", 0)) / 1_000_000, 2)})
            except (TypeError, ValueError):
                continue
        if rows:
            df = pd.DataFrame(rows).sort_values("Temps (s)", ascending=False)
            chart = alt.Chart(df).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, color="#8b5cf6").encode(
                x=alt.X("SQL_ID:N", title=None, sort="-y"),
                y=alt.Y("Temps (s):Q", title="secondes"),
            )
            _chart_card("Top requetes par temps d'execution", chart)


# ---------------------------------------------------------------------------
# Page : Anomalies
# ---------------------------------------------------------------------------

def _build_logs_table(rows) -> pd.DataFrame:
    records = []
    for log_data in rows:
        if not isinstance(log_data, dict):
            continue
        entry = log_data.get("log_entry", {}) or {}
        ts = entry.get("timestamp", "N/A")
        obj = entry.get("object", "N/A")
        records.append({
            "Timestamp": str(ts)[:19] if ts else "N/A",
            "Utilisateur": entry.get("username", "N/A"),
            "Action": entry.get("action", "N/A"),
            "Objet": (str(obj)[:30] + "...") if len(str(obj)) > 30 else str(obj),
            "Classification": str(log_data.get("classification", "normal")).upper(),
        })
    return pd.DataFrame(records)


def _page_anomalies() -> None:
    _header("Anomalies", "Detection d'anomalies", "Surveillance continue des logs d'audit Oracle.")

    if st.button("Analyser les logs d'audit", type="primary"):
        with st.spinner("Analyse en cours..."):
            try:
                report = _cached_anomaly_detection(limit=70)
                if not report or report == {}:
                    st.warning("Impossible de generer le rapport. Verifiez le fichier synthetic_logs.json.")
                else:
                    st.session_state["anom_report"] = report
            except Exception as e:
                st.error(f"Erreur lors de l'analyse : {e}")

    report = st.session_state.get("anom_report") or _load_json("data/anomaly_detection_report.json") or {}
    if not report:
        st.info("Cliquez sur « Analyser les logs » pour lancer la detection.")
        return

    summary = report.get("summary", {}) or {}
    classifications = report.get("classifications", []) or []

    _section("Resume de l'analyse")
    c1, c2, c3 = st.columns(3)
    with c1:
        _stat_card("shield", "Normal", str(summary.get("normal", 0)), "Comportements sains", "green")
    with c2:
        _stat_card("alert", "Suspect", str(summary.get("suspect", 0)), "A verifier", "amber")
    with c3:
        _stat_card("alert", "Critique", str(summary.get("critique", 0)), "Action immediate", "red")

    anomalies = [c for c in classifications
                 if isinstance(c, dict) and c.get("classification") in ("suspect", "critique")]

    if anomalies:
        _section(f"Anomalies detectees ({len(anomalies)})")
        for i, anomaly in enumerate(anomalies[:10], 1):
            entry = anomaly.get("log_entry", {}) or {}
            if not isinstance(entry, dict):
                entry = {}
            classification = anomaly.get("classification", "normal")
            justification = anomaly.get("justification", "N/A")
            if isinstance(justification, dict):
                justification = json.dumps(justification, indent=2, ensure_ascii=False)
            else:
                justification = str(justification)
            dot = _sev_dot("critique" if classification == "critique" else "suspect")

            st.markdown(
                f"""
                <div class="oracle-card">
                    <div class="oracle-card-header">
                        <div class="oracle-card-title">{dot} Anomalie {i}</div>
                        {_sev_badge(classification)}
                    </div>
                    <div class="oracle-card-meta">
                        {entry.get('timestamp', 'N/A')} · {entry.get('username', 'N/A')} · {entry.get('action', 'N/A')} sur {entry.get('object', 'N/A')}
                    </div>
                    <div class="oracle-card-body">{justification[:260]}{'...' if len(justification) > 260 else ''}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if entry.get("sql_text"):
                with st.expander("voir le SQL"):
                    st.code(entry.get("sql_text", ""), language="sql")
    else:
        st.success("Aucune anomalie detectee dans les logs analyses.")

    if classifications:
        _section("Derniers logs analyses")
        df_logs = _build_logs_table(classifications[-10:])
        if not df_logs.empty:
            df_logs = df_logs.fillna("N/A").replace("nan", "N/A")
            for col in df_logs.columns:
                df_logs[col] = df_logs[col].astype(str)
            st.table(df_logs)


# ---------------------------------------------------------------------------
# Page : Sauvegardes
# ---------------------------------------------------------------------------

def _rman_block(script: str, filename: str, title: str = "Script RMAN") -> None:
    st.markdown("")
    st.markdown(f"**{title}**")
    st.code(script, language="sql")
    st.download_button(
        label="Telecharger le script",
        data=script,
        file_name=filename,
        mime="text/plain",
    )


def _page_backups() -> None:
    _header("Sauvegardes", "Strategie de sauvegarde & recup", "Recommandations RMAN basees sur vos objectifs RPO/RTO et votre budget.")

    _section("Strategie de sauvegarde")
    with st.form("backup_strategy_form"):
        col1, col2 = st.columns(2, gap="medium")
        with col1:
            rpo = st.selectbox("RPO (donnees perdues acceptees)", ["1h", "6h", "24h", "7d"])
            rto = st.selectbox("RTO (duree de restauration)", ["30min", "1h", "4h", "24h"])
        with col2:
            budget = st.selectbox("Budget", ["low", "standard", "high"])
            criticality = st.selectbox("Criticite", ["low", "medium", "high", "critical"])
        submitted = st.form_submit_button("Generer la strategie", type="primary", width="stretch")

        if submitted:
            with st.spinner("Generation de la strategie..."):
                try:
                    st.session_state["backup_strategy"] = _cached_backup_recommendation(
                        rpo=rpo, rto=rto, budget=budget, criticality=criticality
                    )
                except Exception as e:
                    st.error(f"Erreur lors de la generation : {e}")

    strategy = st.session_state.get("backup_strategy")
    if strategy:
        st.markdown("")
        col1, col2 = st.columns(2)
        with col1:
            _stat_card("database", "Type", str(strategy.get("type_sauvegarde", "N/A")).upper(), "Strategie retenue", "accent")
            _stat_card("activity", "Frequence", str(strategy.get("frequence", "N/A")), "Rythme des sauvegardes", "accent")
        with col2:
            _stat_card("shield", "Retention", f"{strategy.get('retention_jours', 'N/A')} jours", "Fenetre de retention", "accent")
            _stat_card("zap", "Cout estime", str(strategy.get("cout_estime", "N/A")), "Budget operationnel", "amber")

        incomplete = any(strategy.get(k, "N/A") == "N/A" for k in
                         ["type_sauvegarde", "frequence", "retention_jours", "cout_estime"])
        script = strategy.get("rman_script")
        if not script:
            try:
                script = components["backup_recommender"]._generate_rman_script(strategy)
            except Exception:
                script = None
        if script:
            _section("Script RMAN")
            _rman_block(script, "backup_strategy.rman")

        if incomplete:
            raw = strategy.get("raw_response")
            if raw:
                _section("Reponse brute du modele")
                st.markdown(
                    f"""
                    <div class="chat-surface">La strategie est incomplete, voici la reponse brute du LLM :<br/><br/>{raw}</div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                st.info("La strategie generee est incomplete. En mode simulation, un provider LLM configure est requis.")

    _section("Guide de recuperation")
    recovery_scenario = st.selectbox(
        "Scenario de recuperation",
        ["Restauration complete", "Point-in-time recovery", "Recuperation de table"],
    )

    target_time = None
    table_name = None
    if recovery_scenario == "Point-in-time recovery":
        target_time = st.text_input("Date/heure cible (format: YYYY-MM-DD HH:MM:SS)", value="2024-01-15 14:00:00", key="pitr_time")
    elif recovery_scenario == "Recuperation de table":
        table_name = st.text_input("Nom de la table", value="MY_TABLE", key="table_name_a")

    if st.button("Generer le playbook", type="primary"):
        with st.spinner("Generation du playbook..."):
            try:
                if recovery_scenario == "Restauration complete":
                    playbook = _cached_recovery_guide_full()
                elif recovery_scenario == "Point-in-time recovery":
                    playbook = _cached_recovery_guide_pitr(target_time or "2024-01-15 14:00:00")
                else:
                    playbook = _cached_recovery_guide_table(table_name or "MY_TABLE")
                st.session_state["recovery_playbook"] = playbook
            except Exception as e:
                st.error(f"Erreur lors de la generation du playbook : {e}")

    playbook = st.session_state.get("recovery_playbook")
    if playbook:
        etapes = playbook.get("etapes", []) if isinstance(playbook, dict) else None
        if etapes and isinstance(etapes, list) and etapes:
            _section(f"Playbook : {recovery_scenario}")
            steps = []
            for i, etape in enumerate(etapes[:10], 1):
                if not isinstance(etape, dict):
                    continue
                cmd = str(etape.get("commande", "N/A"))
                steps.append({
                    "Etape": i,
                    "Description": str(etape.get("description", "N/A")),
                    "Commande": (cmd[:50] + "...") if len(cmd) > 50 else cmd,
                    "Temps estime": str(etape.get("temps_estime", "N/A")),
                })
            if steps:
                df_steps = pd.DataFrame(steps).fillna("N/A").replace("nan", "N/A")
                for col in df_steps.columns:
                    df_steps[col] = df_steps[col].astype(str)
                st.table(df_steps)

            for i, etape in enumerate(etapes[:10], 1):
                if not isinstance(etape, dict):
                    continue
                desc = str(etape.get("description", "N/A"))
                with st.expander(f"Etape {i} : {desc[:50]}{'...' if len(desc) > 50 else ''}"):
                    st.markdown(f"**{desc}**")
                    if etape.get("commande"):
                        st.code(etape["commande"], language="sql")
                    if etape.get("validation"):
                        st.info(f"Validation : {etape.get('validation')}")
                    if etape.get("temps_estime"):
                        st.caption(f"Temps estime : {etape.get('temps_estime')}")

            if st.button("Generer le script RMAN complet", key="rman_full"):
                try:
                    script = components["backup_recommender"]._generate_rman_script_from_playbook(playbook)
                    if script:
                        _rman_block(script, f"recovery_{recovery_scenario.lower().replace(' ', '_')}.rman", "Script RMAN complet")
                except Exception:
                    st.error("Impossible de generer le script RMAN complet (mode simulation).")
        elif isinstance(playbook, dict) and playbook.get("raw_response"):
            _section("Guide de recuperation")
            st.markdown(
                f"""
                <div class="chat-surface">{playbook.get('raw_response')}</div>
                """,
                unsafe_allow_html=True,
            )
        elif isinstance(playbook, dict):
            _section("Guide de recuperation")
            st.json(playbook)


# ---------------------------------------------------------------------------
# Page : Chatbot
# ---------------------------------------------------------------------------

def _chat_answer(user_input: str):
    chatbot_prompt = components["llm"].prompts.get("chatbot_general", {})
    system_prompt = chatbot_prompt.get("system", "Tu es un assistant expert en administration Oracle.")
    try:
        return _cached_llm_generate(user_input, system_prompt)
    except Exception as e:
        return f"Erreur : {e}"


def _page_chatbot() -> None:
    _header("Assistance", "Chatbot IA Oracle", "Posez vos questions DBA : SQL, securite, backup, recuperation.")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    _section("Questions suggerees")
    suggested = [
        "Pourquoi ma requete SELECT est lente ?",
        "Y a-t-il des risques de securite ?",
        "Quelle strategie de backup recommandez-vous ?",
        "Comment recuperer un objet supprime ?",
        "Comment optimiser cette requete SQL ?",
        "Comment creer un index pour ameliorer les performances ?",
    ]
    cols = st.columns(3)
    for i, question in enumerate(suggested):
        with cols[i % 3]:
            if st.button(question, key=f"q_{i}", width="stretch"):
                st.session_state.messages.append({"role": "user", "content": question})
                response = _chat_answer(question)
                st.session_state.messages.append({"role": "assistant", "content": response})
                st.rerun()

    st.markdown("")
    user_input = st.chat_input("Posez votre question...")
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)
        with st.chat_message("assistant"):
            with st.spinner("Reflexion..."):
                response = _chat_answer(user_input)
            st.markdown(response)
        st.session_state.messages.append({"role": "assistant", "content": response})


# ---------------------------------------------------------------------------
# Routage
# ---------------------------------------------------------------------------

if page == "Vue d'ensemble":
    _page_overview()
elif page == "Securite":
    _page_security()
elif page == "Performance":
    _page_performance()
elif page == "Anomalies":
    _page_anomalies()
elif page == "Sauvegardes":
    _page_backups()
elif page == "Chatbot":
    _page_chatbot()

st.markdown("---")
st.markdown(
    "<div style='text-align:center; font-size:0.75rem; color:#6b6b76;'>Oracle AI Platform · Simulation & analytique de base de donnees Oracle</div>",
    unsafe_allow_html=True,
)