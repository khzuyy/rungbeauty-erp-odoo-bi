"""Rừng Beauty — Interactive ERP BI Dashboard (Streamlit + Plotly + Odoo XML-RPC).

Run:
    python -m streamlit run app.py
"""

from __future__ import annotations

import re
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import ml_engine as ml
import odoo_connector as oc

# =============================================================================
# PAGE CONFIG & RỪNG BEAUTY WEBSITE BOTANICAL PALETTE + ARC UI MOTION
# =============================================================================
st.set_page_config(
    page_title="Rừng Beauty — ERP BI Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)

SAGE_DEEP = "#2F5740"      # Rừng Deep Forest (primary accent)
EUCALYPTUS = "#74A283"     # Rừng Sage (matches Website "Liên hệ" button)
SAGE_PALE = "#DCE9E0"      # Soft Sage Mist
SAND = "#C69F6B"           # Warm Chamomile Sand
TERRACOTTA = "#D97706"     # Warm Amber (< 180 ngày / WH/Xa-Date)
BURGUNDY = "#C2413B"       # Muted Terracotta Red (< 90 ngày / danger)
STONE = "#A3ABA6"          # Soft Botanical Stone
ARC_GREEN = "#2F6E49"      # Botanical Green (live / safe / positive)

INK = "#1F2421"
INK_MUTED = "#55605A"
INK_SUBTLE = "#7A857F"
BORDER = "#EAE8E1"
BORDER_STRONG = "#CFE0D5"
GRID = "#F2F1EC"
SURFACE = "#FFFFFF"
SURFACE_MUTED = "#F6F5F0"

CHART_PALETTE = [SAGE_DEEP, EUCALYPTUS, SAND, "#5E8B7E", STONE, "#9DB8A5"]

st.markdown(
    f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&family=Inter:wght@400;500;600&display=swap');

        /* Arc UI v2 motion tokens (from kuratlielia/uiarc registry/motion-tokens.ts) */
        :root {{
            --rb-ease-enter: cubic-bezier(0.16, 1, 0.3, 1);
            --rb-ease-std: cubic-bezier(0.22, 1, 0.36, 1);
            --rb-dur-fast: 140ms;
            --rb-dur-std: 180ms;
            --rb-dur-smooth: 260ms;
            --rb-press: 0.97;
        }}

        @keyframes rbPanelReveal {{
            from {{ opacity: 0; transform: translateY(5px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        @keyframes rbFadeUp {{
            from {{ opacity: 0; transform: translateY(7px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        @keyframes rbChartFade {{
            from {{ opacity: 0; }}
            to {{ opacity: 1; }}
        }}
        @keyframes rbTagPop {{
            from {{ opacity: 0; transform: scale(0.92); }}
            to {{ opacity: 1; transform: scale(1); }}
        }}
        @keyframes rbPulse {{
            0%, 100% {{ opacity: 1; transform: scale(1); }}
            50% {{ opacity: 0.55; transform: scale(1.25); }}
        }}

        /* Smooth Streamlit filter-rerun crossfade (eliminates jarring stale flashes) */
        [data-stale="true"] {{
            opacity: 0.72 !important;
            transition: opacity 220ms var(--rb-ease-std) !important;
        }}
        [data-stale="false"] {{
            opacity: 1 !important;
            transition: opacity 220ms var(--rb-ease-std) !important;
        }}

        html, body, [data-testid="stAppViewContainer"], .stMarkdown, p, span, div, label, input, button, select, textarea {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        }}
        h1, h2, h3, .rb-brand, .kpi-value, .sec-title {{
            font-family: 'Geist', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        }}
        [data-testid="stDecoration"] {{
            display: none !important;
        }}
        header[data-testid="stHeader"] {{
            background: rgba(255, 255, 255, 0.88) !important;
            backdrop-filter: blur(8px);
            -webkit-backdrop-filter: blur(8px);
            border-bottom: 1px solid transparent;
        }}
        [data-testid="stAppViewContainer"] {{
            background: {SURFACE};
            color: {INK};
            scrollbar-gutter: stable;
        }}
        section[data-testid="stMain"],
        section.main {{
            scrollbar-gutter: stable;
            width: 100% !important;
        }}
        [data-testid="stMainBlockContainer"],
        .main .block-container {{
            width: 100% !important;
            max-width: 1400px !important;
            padding-top: 1.65rem !important;
            padding-bottom: 3rem !important;
            box-sizing: border-box !important;
        }}
        div[data-testid="stTabs"],
        div[data-testid="stTabs"] [role="tabpanel"] {{
            width: 100% !important;
        }}
        section[data-testid="stSidebar"] {{
            background: {SURFACE_MUTED} !important;
            border-right: 1px solid {BORDER};
        }}
        section[data-testid="stSidebar"] [data-testid="stTextInput"] input,
        section[data-testid="stSidebar"] [data-baseweb="select"] > div {{
            border-radius: 10px !important;
            border-color: #E2E0D8 !important;
            background: {SURFACE} !important;
            font-size: 0.84rem !important;
        }}
        /* Botanical sage multiselect pills (replace harsh solid black) */
        span[data-baseweb="tag"] {{
            background: #EDF4EF !important;
            color: {SAGE_DEEP} !important;
            border: 1px solid {BORDER_STRONG} !important;
            border-radius: 9999px !important;
            font-weight: 500 !important;
            animation: rbTagPop var(--rb-dur-std) var(--rb-ease-enter) both;
            transition: background-color var(--rb-dur-fast) var(--rb-ease-std), border-color var(--rb-dur-fast) var(--rb-ease-std), transform var(--rb-dur-fast) var(--rb-ease-std);
        }}
        span[data-baseweb="tag"]:hover {{
            background: #E2EFE6 !important;
            transform: translateY(-1px);
        }}
        section[data-testid="stSidebar"] [data-testid="stTextInput"] input:focus,
        section[data-testid="stSidebar"] [data-baseweb="select"] > div:focus-within,
        [data-testid="stTextInput"] input:focus,
        [data-baseweb="select"] > div:focus-within {{
            border-color: #4F7C60 !important;
            box-shadow: 0 0 0 3px rgba(79, 124, 96, 0.14) !important;
            transition: border-color var(--rb-dur-fast) var(--rb-ease-std), box-shadow var(--rb-dur-fast) var(--rb-ease-std);
        }}
        button:active {{
            transform: scale(var(--rb-press)) !important;
        }}
        span[data-baseweb="tag"] span {{
            color: {SAGE_DEEP} !important;
        }}
        span[data-baseweb="tag"] svg {{
            fill: {SAGE_DEEP} !important;
            color: {SAGE_DEEP} !important;
        }}
        section[data-testid="stSidebar"] button[kind="primary"],
        button[kind="primary"] {{
            background: #4F7C60 !important;
            color: #FFFFFF !important;
            border: 1px solid #4F7C60 !important;
            border-radius: 10px !important;
            font-weight: 500 !important;
            font-size: 0.84rem !important;
            letter-spacing: -0.005em;
            box-shadow: none !important;
            transition: background 180ms cubic-bezier(.22,1,.36,1), border-color 180ms cubic-bezier(.22,1,.36,1), transform 140ms ease;
        }}
        section[data-testid="stSidebar"] button[kind="primary"]:hover,
        button[kind="primary"]:hover {{
            background: {SAGE_DEEP} !important;
            border-color: {SAGE_DEEP} !important;
            transform: translateY(-1px);
        }}
        button[kind="secondary"] {{
            border-radius: 10px !important;
            border: 1px solid #E2E0D8 !important;
            background: {SURFACE} !important;
            color: {INK} !important;
            font-weight: 500 !important;
            font-size: 0.84rem !important;
            box-shadow: none !important;
            transition: border-color 160ms ease, background 160ms ease;
        }}
        button[kind="secondary"]:hover {{
            border-color: {BORDER_STRONG} !important;
            background: #EDF4EF !important;
        }}
        .rb-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 1rem;
            padding-bottom: 1.05rem;
            margin-bottom: 1.15rem;
            border-bottom: 1px solid {BORDER};
            flex-wrap: nowrap;
        }}
        h1.rb-brand,
        .rb-brand {{
            font-size: 1.55rem !important;
            font-weight: 600 !important;
            color: {SAGE_DEEP} !important;
            letter-spacing: -0.03em !important;
            line-height: 1.15 !important;
            margin: 0 !important;
            padding: 0 !important;
        }}
        .rb-subtitle {{
            font-size: 0.84rem;
            color: {INK_MUTED};
            margin: 0.25rem 0 0 0;
            letter-spacing: -0.005em;
        }}
        .rb-status-pill {{
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            background: {SURFACE_MUTED};
            border: 1px solid {BORDER};
            border-radius: 9999px;
            padding: 0.34rem 0.88rem;
            font-size: 0.76rem;
            font-weight: 500;
            color: {INK_MUTED};
            white-space: nowrap;
            font-variant-numeric: tabular-nums;
        }}
        .status-dot {{
            width: 7px;
            height: 7px;
            border-radius: 50%;
            display: inline-block;
            flex-shrink: 0;
        }}
        .dot-live {{
            background-color: {ARC_GREEN};
            animation: rbPulse 2.2s ease-in-out infinite;
        }}
        .dot-snap {{ background-color: {SAND}; }}
        .dot-empty {{ background-color: {STONE}; }}
        .sidebar-brand {{
            font-family: 'Geist', 'Inter', sans-serif;
            font-size: 1.12rem;
            font-weight: 600;
            color: {SAGE_DEEP};
            letter-spacing: -0.025em;
            margin-bottom: 0.1rem;
        }}
        .sidebar-sub {{
            font-size: 0.78rem;
            color: {INK_SUBTLE};
            margin-bottom: 0.9rem;
        }}
        .sidebar-section {{
            font-size: 0.75rem;
            font-weight: 500;
            color: {INK_SUBTLE};
            letter-spacing: -0.005em;
            margin: 0.75rem 0 0.45rem 0;
        }}
        .sidebar-status {{
            background: {SURFACE};
            border: 1px solid {BORDER};
            border-radius: 12px;
            padding: 0.7rem 0.85rem;
            font-size: 0.8rem;
            color: {INK_MUTED};
            margin-bottom: 0.8rem;
            line-height: 1.5;
        }}
        /* Botanical Arc metric-card */
        .kpi-card {{
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            background: {SURFACE};
            border: 1px solid {BORDER};
            border-radius: 14px;
            padding: 1.05rem 1.2rem;
            min-height: 122px;
            height: 100%;
            box-shadow: none;
            box-sizing: border-box;
            overflow: hidden;
            animation: rbFadeUp 260ms cubic-bezier(.16, 1, .3, 1) both;
            transition: border-color 180ms cubic-bezier(.22, 1, .36, 1), transform 180ms cubic-bezier(.22, 1, .36, 1), box-shadow 180ms cubic-bezier(.22, 1, .36, 1);
        }}
        .kpi-card:hover {{
            border-color: {BORDER_STRONG};
            transform: translateY(-1px);
            box-shadow: 0 6px 18px -10px rgba(47, 87, 64, 0.16);
        }}
        .kpi-top {{
            display: flex;
            align-items: flex-start;
            justify-content: space-between;
            gap: 0.5rem;
            margin-bottom: 0.7rem;
        }}
        .kpi-label {{
            font-size: 0.8125rem;
            font-weight: 400;
            color: {INK_MUTED};
            letter-spacing: -0.005em;
            line-height: 1.3;
            margin: 0;
        }}
        .kpi-value {{
            font-size: clamp(1.25rem, 1.65vw, 1.55rem);
            font-weight: 500;
            color: {INK};
            line-height: 1.15;
            font-variant-numeric: tabular-nums;
            letter-spacing: -0.03em;
            white-space: nowrap;
        }}
        .kpi-sub {{
            font-size: 0.75rem;
            color: {INK_SUBTLE};
            margin-top: 0.45rem;
            line-height: 1.35;
            font-variant-numeric: tabular-nums;
        }}
        .v2-badge {{
            display: inline-flex;
            align-items: center;
            gap: 0.25rem;
            padding: 2px 8px;
            border-radius: 9999px;
            font-size: 0.72rem;
            font-weight: 500;
            line-height: 1.35;
            width: fit-content;
            max-width: 100%;
            white-space: normal;
            font-variant-numeric: tabular-nums;
            margin-top: 0.5rem;
        }}
        .v2-badge-good {{
            color: {ARC_GREEN};
            background: rgba(47, 110, 73, 0.09);
            border: 1px solid rgba(47, 110, 73, 0.24);
        }}
        .v2-badge-warn {{
            color: #B45309;
            background: rgba(217, 119, 6, 0.09);
            border: 1px solid rgba(217, 119, 6, 0.26);
        }}
        .v2-badge-danger {{
            color: {BURGUNDY};
            background: rgba(194, 65, 59, 0.09);
            border: 1px solid rgba(194, 65, 59, 0.25);
        }}
        .sub-good {{ color: {ARC_GREEN}; font-weight: 500; }}
        .sub-warn {{ color: #B45309; font-weight: 500; }}
        .sub-danger {{ color: {BURGUNDY}; font-weight: 500; }}
        .tab-lead {{
            color: {INK_MUTED};
            font-size: 0.84rem;
            margin: 0.1rem 0 1.05rem 0;
            line-height: 1.5;
        }}
        .sec-title {{
            font-size: 0.9375rem;
            font-weight: 500;
            color: {INK};
            margin: 0.65rem 0 0.4rem 0;
            letter-spacing: -0.015em;
        }}
        .card-divider {{
            height: 1px;
            background: {BORDER};
            margin: 1rem 0;
        }}
        /* Clear separated tab pills matching Rừng Beauty Website (React Aria stTab) */
        div[data-testid="stTabs"] [role="tablist"],
        [role="tablist"][data-rac] {{
            display: inline-flex !important;
            flex-wrap: wrap !important;
            align-items: center !important;
            gap: 5px !important;
            background: {SURFACE_MUTED} !important;
            padding: 5px !important;
            border-radius: 12px !important;
            border: 1px solid {BORDER} !important;
            width: fit-content !important;
            max-width: 100% !important;
            margin-bottom: 1.25rem !important;
            box-shadow: none !important;
        }}
        div[data-testid="stTabs"] .react-aria-SelectionIndicator,
        .react-aria-SelectionIndicator {{
            display: none !important;
            opacity: 0 !important;
            height: 0 !important;
            width: 0 !important;
            background: transparent !important;
            pointer-events: none !important;
        }}
        div[data-testid="stTabs"] [data-testid="stTab"],
        div[data-testid="stTab"][role="tab"] {{
            font-family: 'Inter', sans-serif !important;
            font-weight: 500 !important;
            font-size: 0.79rem !important;
            color: {INK_MUTED} !important;
            padding: 0.38rem 0.68rem !important;
            border-radius: 8px !important;
            border: 1px solid #DFDDD4 !important;
            background-color: {SURFACE} !important;
            box-shadow: none !important;
            transition: background-color 180ms cubic-bezier(.22, 1, .36, 1), border-color 180ms cubic-bezier(.22, 1, .36, 1), color 180ms cubic-bezier(.22, 1, .36, 1), transform 140ms ease !important;
            margin: 0 !important;
            height: auto !important;
            min-height: 2.15rem !important;
            line-height: 1.2 !important;
            outline: none !important;
            cursor: pointer !important;
        }}
        div[data-testid="stTab"][role="tab"] p,
        div[data-testid="stTab"][role="tab"] div {{
            font-size: 0.79rem !important;
            font-weight: 500 !important;
            margin: 0 !important;
            white-space: nowrap !important;
            color: inherit !important;
        }}
        div[data-testid="stTab"][role="tab"]:hover {{
            color: {SAGE_DEEP} !important;
            background-color: #EDF4EF !important;
            border-color: {BORDER_STRONG} !important;
        }}
        div[data-testid="stTab"][role="tab"][aria-selected="true"],
        div[data-testid="stTab"][role="tab"][data-selected="true"] {{
            font-weight: 500 !important;
            color: #FFFFFF !important;
            background-color: {SAGE_DEEP} !important;
            border-color: {SAGE_DEEP} !important;
            box-shadow: 0 2px 6px rgba(47, 87, 64, 0.22) !important;
        }}
        div[data-testid="stTab"][role="tab"][aria-selected="true"] p,
        div[data-testid="stTab"][role="tab"][data-selected="true"] p,
        div[data-testid="stTab"][role="tab"][aria-selected="true"] div,
        div[data-testid="stTab"][role="tab"][data-selected="true"] div {{
            color: #FFFFFF !important;
        }}
        div[data-testid="stTab"][role="tab"]:active {{
            transform: scale(var(--rb-press)) !important;
        }}
        div[data-testid="stTab"][role="tab"]::after,
        div[data-testid="stTab"][role="tab"]::before {{
            display: none !important;
            content: none !important;
        }}
        div[data-testid="stTabs"] [role="tabpanel"] {{
            animation: rbPanelReveal 200ms var(--rb-ease-enter) both;
            will-change: opacity, transform;
        }}
        /* Staggered column reveal (Arc v2 item stagger: 35ms) */
        div[data-testid="stTabs"] [role="tabpanel"] div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {{
            animation: rbFadeUp 280ms var(--rb-ease-enter) both;
        }}
        div[data-testid="stTabs"] [role="tabpanel"] div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(1) {{ animation-delay: 0ms; }}
        div[data-testid="stTabs"] [role="tabpanel"] div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(2) {{ animation-delay: 35ms; }}
        div[data-testid="stTabs"] [role="tabpanel"] div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(3) {{ animation-delay: 70ms; }}
        div[data-testid="stTabs"] [role="tabpanel"] div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(4) {{ animation-delay: 105ms; }}
        div[data-testid="stTabs"] [role="tabpanel"] div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(5) {{ animation-delay: 140ms; }}
        div[data-testid="stTabs"] [role="tabpanel"] div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(6) {{ animation-delay: 175ms; }}
        /* Framed dataframes, expanders & charts */
        div[data-testid="stDataFrame"] {{
            border: 1px solid {BORDER};
            border-radius: 14px;
            overflow: hidden;
            background: {SURFACE};
            transition: border-color var(--rb-dur-std) var(--rb-ease-std);
        }}
        div[data-testid="stDataFrame"]:hover {{
            border-color: {BORDER_STRONG};
        }}
        div[data-testid="stExpander"] {{
            border: 1px solid {BORDER};
            border-radius: 14px;
            background: {SURFACE};
            box-shadow: none;
            transition: border-color var(--rb-dur-std) var(--rb-ease-std), box-shadow var(--rb-dur-std) var(--rb-ease-std);
        }}
        div[data-testid="stExpander"]:hover {{
            border-color: {BORDER_STRONG};
        }}
        div[data-testid="stExpander"] summary {{
            font-weight: 500;
            font-size: 0.86rem;
            color: {INK};
            transition: color var(--rb-dur-fast) var(--rb-ease-std), background-color var(--rb-dur-fast) var(--rb-ease-std);
        }}
        div[data-testid="stExpander"] summary:hover {{
            color: {SAGE_DEEP};
        }}
        div[data-testid="stRadio"] label,
        div[data-testid="stCheckbox"] label {{
            transition: color var(--rb-dur-fast) var(--rb-ease-std), opacity var(--rb-dur-fast) var(--rb-ease-std);
        }}
        div[data-testid="stRadio"] label:hover,
        div[data-testid="stCheckbox"] label:hover {{
            color: {SAGE_DEEP};
        }}
        div[data-testid="stPlotlyChart"] {{
            background: {SURFACE};
            border: 1px solid {BORDER};
            border-radius: 14px;
            padding: 0.45rem 0 0.2rem 0;
            box-sizing: border-box;
            overflow: hidden;
            animation: rbChartFade 220ms var(--rb-ease-enter) both;
            transition: border-color var(--rb-dur-std) var(--rb-ease-std), box-shadow var(--rb-dur-std) var(--rb-ease-std);
        }}
        div[data-testid="stPlotlyChart"] > div,
        div[data-testid="stPlotlyChart"] .js-plotly-plot,
        div[data-testid="stPlotlyChart"] .plot-container,
        div[data-testid="stPlotlyChart"] .svg-container {{
            width: 100% !important;
            max-width: 100% !important;
            margin-left: 0 !important;
            margin-right: 0 !important;
        }}
        div[data-testid="stPlotlyChart"]:hover {{
            border-color: {BORDER_STRONG};
            box-shadow: 0 6px 18px -10px rgba(47, 87, 64, 0.14);
        }}

        @media (prefers-reduced-motion: reduce) {{
            .kpi-card,
            div[data-testid="stPlotlyChart"],
            div[data-testid="stTabs"] [role="tabpanel"],
            div[data-testid="stTabs"] [role="tabpanel"] div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"],
            span[data-baseweb="tag"],
            .dot-live,
            [data-stale="true"],
            [data-stale="false"] {{
                animation: none !important;
                transition: none !important;
                transform: none !important;
            }}
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


def _short_product_label(name: Any, max_len: int = 24) -> str:
    cleaned = re.sub(r"^\[[^\]]+\]\s*", "", str(name or "")).strip()
    if len(cleaned) <= max_len:
        return cleaned
    return cleaned[: max_len - 1].rstrip() + "…"


def fmt_short_vnd(value: float | int | None) -> str:
    if value is None or pd.isna(value):
        return "0 ₫"
    v = float(value)
    if abs(v) >= 1_000_000_000:
        return f"{v / 1_000_000_000:.2f} tỷ"
    if abs(v) >= 1_000_000:
        return f"{v / 1_000_000:.2f} tr"
    if abs(v) >= 1_000:
        return f"{v / 1_000:.0f}k"
    return f"{v:.0f}"


def kpi_card(label: str, value: str, sub: str = "", sub_tone: str = "") -> str:
    tone_map = {
        "sub-good": "v2-badge-good",
        "sub-warn": "v2-badge-warn",
        "sub-danger": "v2-badge-danger",
    }
    if sub:
        if sub_tone in tone_map:
            sub_html = f'<div class="v2-badge {tone_map[sub_tone]}">{sub}</div>'
        else:
            sub_html = f'<div class="kpi-sub">{sub}</div>'
    else:
        sub_html = ""
    return (
        f'<div class="kpi-card">'
        f'<div class="kpi-top"><div class="kpi-label">{label}</div></div>'
        f'<div class="kpi-value">{value}</div>'
        f"{sub_html}"
        f"</div>"
    )


def section_title(text: str) -> None:
    st.markdown(f'<div class="sec-title">{text}</div>', unsafe_allow_html=True)


def _source_info(mode: str) -> tuple[str, str]:
    if mode == "odoo_xmlrpc_live":
        return "dot-live", "Live Odoo XML-RPC"
    if mode == "odoo_mcp_snapshot":
        return "dot-snap", "Snapshot Odoo"
    return "dot-empty", "Chưa đồng bộ"


PLOTLY_ARC_CONFIG = {
    "displayModeBar": False,
    "scrollZoom": False,
    "doubleClick": False,
    "responsive": True,
}


def _apply_chart_layout(fig: go.Figure, height: int = 330, legend_top: bool = True) -> go.Figure:
    is_pie = any(t.type == "pie" for t in fig.data)
    is_scatter = any(t.type == "scatter" for t in fig.data)
    fig.update_layout(
        height=height,
        margin=dict(l=18, r=22, t=38, b=32 if is_pie else 20),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        dragmode=False,
        coloraxis_showscale=False,
        transition=dict(duration=320, easing="cubic-in-out"),
        font=dict(family="Geist, Inter, Segoe UI, sans-serif", size=12, color=INK_MUTED),
        legend=(
            dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
                font=dict(size=11.5, color=INK_MUTED),
                title=None,
            )
            if legend_top and not is_pie
            else dict(
                orientation="h",
                yanchor="top",
                y=-0.04,
                xanchor="center",
                x=0.5,
                font=dict(size=11.5, color=INK_MUTED),
                title=None,
            )
        ),
        hovermode="x unified" if is_scatter else "closest",
        hoverlabel=dict(
            bgcolor=SURFACE,
            bordercolor=BORDER_STRONG,
            namelength=-1,
            font=dict(family="Inter, Segoe UI, sans-serif", color=INK, size=12),
        ),
    )
    is_horizontal_bar = any(getattr(t, "orientation", None) == "h" for t in fig.data)
    if not is_pie:
        fig.update_xaxes(
            nticks=5 if is_horizontal_bar else None,
            showgrid=is_horizontal_bar,
            gridcolor=GRID,
            zeroline=False,
            linecolor="#E5E3DC",
            automargin=True,
            tickfont=dict(color=INK_MUTED, size=11.5),
            title_font=dict(color=INK_SUBTLE, size=11.5),
            showspikes=is_scatter,
            spikemode="across",
            spikecolor="#CFE0D5",
            spikethickness=1,
            spikedash="dot",
        )
        fig.update_yaxes(
            nticks=None if is_horizontal_bar else 5,
            showgrid=not is_horizontal_bar,
            gridcolor=GRID,
            zeroline=False,
            linecolor="#E5E3DC",
            automargin=True,
            tickfont=dict(color=INK_MUTED, size=11.5),
            title_font=dict(color=INK_SUBTLE, size=11.5),
        )
    try:
        fig.update_traces(marker_cornerradius=6, selector=dict(type="bar"))
    except Exception:
        pass
    return fig


def _render_chart(fig: go.Figure, height: int = 330, legend_top: bool = True) -> None:
    st.plotly_chart(
        _apply_chart_layout(fig, height=height, legend_top=legend_top),
        width="stretch",
        config=PLOTLY_ARC_CONFIG,
    )


def _safe_bool_series(df: pd.DataFrame, col: str) -> pd.Series:
    if col not in df.columns:
        return pd.Series([False] * len(df), index=df.index)
    return df[col].fillna(False).astype(str).str.lower().isin(["true", "1", "yes"])


@st.cache_data(show_spinner=False)
def load_cached_data() -> tuple[dict[str, pd.DataFrame], dict]:
    return oc.load_local_datasets(oc.DATA_DIR)


@st.cache_data(show_spinner=False)
def _cached_ml_catalog(products_df: pd.DataFrame, iq_df: pd.DataFrame, lot_df: pd.DataFrame) -> pd.DataFrame:
    return ml.prepare_cosmetic_catalog(products_df, iq_df, lot_df)


@st.cache_resource(show_spinner=False)
def _cached_tfidf_bundle(cache_key: tuple, _catalog_ml: pd.DataFrame):
    return ml.build_tfidf_matrix(_catalog_ml)


@st.cache_data(show_spinner=False)
def _cached_reorder_plan(
    catalog_ml: pd.DataFrame,
    sales_lines_df: pd.DataFrame,
    sales_orders_df: pd.DataFrame,
    lead_time_days: int,
    service_level: float,
    review_cycle_days: int,
    growth_pct: float,
) -> pd.DataFrame:
    return ml.compute_reorder_plan(
        catalog_ml,
        sales_lines_df,
        sales_orders_df,
        lead_time_days=lead_time_days,
        service_level=service_level,
        review_cycle_days=review_cycle_days,
        growth_pct=growth_pct,
    )


# =============================================================================
# LOAD DATA
# =============================================================================
dfs, metadata = load_cached_data()
env_cfg = oc.OdooConfig.from_env()

sales_orders = dfs["sales_orders"].copy()
sales_lines = dfs["sales_lines"].copy()
purchase_orders = dfs["purchase_orders"].copy()
inventory_lots = dfs["inventory_lots"].copy()
inventory_quants = dfs["inventory_quants"].copy()
account_moves = dfs["account_moves"].copy()
crm_leads = dfs["crm_leads"].copy()
products = dfs["products"].copy()

if not sales_orders.empty and "date_order" in sales_orders.columns:
    sales_orders["date_order"] = pd.to_datetime(sales_orders["date_order"], errors="coerce")
    sales_orders["order_date"] = sales_orders["date_order"].dt.date

dot_cls, src_text = _source_info(metadata.get("source_mode", "empty"))
synced_at = metadata.get("synced_at", "N/A")

# =============================================================================
# SIDEBAR — CONNECTION, FILTERS & EXPORT
# =============================================================================
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">Rừng Beauty</div>
        <div class="sidebar-sub">Báo cáo quản trị ERP · Odoo 20.0</div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="sidebar-status">
            <div style="display:flex;align-items:center;gap:0.45rem;font-weight:600;color:{INK};">
                <span class="status-dot {dot_cls}"></span>{src_text}
            </div>
            <div style="margin-top:0.2rem;font-size:0.75rem;color:{INK_SUBTLE};">Cập nhật: {synced_at}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="sidebar-section">Kết nối Odoo</div>', unsafe_allow_html=True)
    with st.expander("Cấu hình & Đồng bộ Live", expanded=False):
        odoo_url = st.text_input("Odoo URL", value=env_cfg.url, key="cfg_url")
        odoo_db = st.text_input("Database", value=env_cfg.db, key="cfg_db")
        odoo_user = st.text_input("Email đăng nhập", value=env_cfg.username, key="cfg_user")
        odoo_key = st.text_input(
            "Odoo API Key",
            value=env_cfg.api_key,
            type="password",
            help="Tạo tại Odoo: Hồ sơ cá nhân > Bảo mật tài khoản > New API Key",
            key="cfg_key",
        )
        sync_clicked = st.button(
            "Đồng bộ Live từ Odoo",
            type="primary",
            width="stretch",
        )
        if sync_clicked:
            with st.spinner("Đang tải dữ liệu trực tiếp từ Odoo XML-RPC..."):
                try:
                    live_cfg = oc.OdooConfig(
                        url=odoo_url.strip().rstrip("/"),
                        db=odoo_db.strip(),
                        username=odoo_user.strip(),
                        api_key=odoo_key.strip(),
                    )
                    client = oc.OdooClient(live_cfg)
                    raw = client.fetch_all_raw(limit=2000)
                    new_dfs = oc.transform_raw_datasets(raw)
                    new_meta = oc.export_datasets(
                        new_dfs,
                        data_dir=oc.DATA_DIR,
                        source_mode="odoo_xmlrpc_live",
                        odoo_url=live_cfg.url,
                    )
                    load_cached_data.clear()
                    st.success(f"Đã đồng bộ lúc {new_meta['synced_at']}.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Đồng bộ thất bại: {exc}")

    st.markdown('<div class="card-divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-section">Bộ lọc dữ liệu</div>', unsafe_allow_html=True)

    include_draft = st.toggle("Bao gồm báo giá nháp (Draft)", value=False)
    allowed_states = ["sale", "done", "draft", "sent"] if include_draft else ["sale", "done"]

    all_channels = (
        sorted(sales_orders["team_id_name"].dropna().unique().tolist())
        if not sales_orders.empty and "team_id_name" in sales_orders.columns
        else []
    )
    selected_channels = st.multiselect(
        "Kênh bán hàng",
        options=all_channels,
        default=all_channels,
    )

    all_cats = (
        sorted(products["categ_id_name"].dropna().unique().tolist())
        if not products.empty and "categ_id_name" in products.columns
        else []
    )
    selected_cats = st.multiselect(
        "Nhóm sản phẩm",
        options=all_cats,
        default=all_cats,
    )

    date_range = None
    if not sales_orders.empty and sales_orders["order_date"].notna().any():
        min_d = sales_orders["order_date"].dropna().min()
        max_d = sales_orders["order_date"].dropna().max()
        if min_d <= max_d:
            date_range = st.date_input(
                "Khoảng ngày đặt hàng",
                value=(min_d, max_d),
                min_value=min_d,
                max_value=max_d,
            )

    st.markdown('<div class="card-divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-section">Xuất Power BI</div>', unsafe_allow_html=True)
    excel_file = oc.DATA_DIR / oc.EXCEL_FILENAME
    if excel_file.exists():
        st.download_button(
            label="Tải bộ dữ liệu Power BI (.xlsx)",
            data=excel_file.read_bytes(),
            file_name=oc.EXCEL_FILENAME,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width="stretch",
        )
    st.caption("Đồng bộ cùng 8 bảng CSV trong `BI_Dashboard/data/`.")

# =============================================================================
# APPLY GLOBAL FILTERS
# =============================================================================
so_f = sales_orders.copy()
if not so_f.empty:
    so_f = so_f[so_f["state"].isin(allowed_states)]
    if selected_channels:
        so_f = so_f[so_f["team_id_name"].isin(selected_channels)]
    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start_d, end_d = date_range
        so_f = so_f[(so_f["order_date"] >= start_d) & (so_f["order_date"] <= end_d)]

sl_f = sales_lines.copy()
if not sl_f.empty:
    if not so_f.empty:
        sl_f = sl_f[sl_f["order_id_id"].isin(so_f["id"].unique())]
    else:
        sl_f = sl_f.iloc[0:0]
    if selected_cats and "categ_id_name" in sl_f.columns and len(selected_cats) < len(all_cats):
        sl_f = sl_f[sl_f["categ_id_name"].isin(selected_cats)]

iq_f = inventory_quants.copy()
if not iq_f.empty and selected_cats and "categ_id_name" in iq_f.columns:
    iq_f = iq_f[iq_f["categ_id_name"].isin(selected_cats)]

lot_f = inventory_lots.copy()
if not lot_f.empty and selected_cats and "categ_id_name" in lot_f.columns:
    lot_f = lot_f[lot_f["categ_id_name"].isin(selected_cats)]

# =============================================================================
# QUIET EDITORIAL HEADER
# =============================================================================
st.markdown(
    f"""
    <div class="rb-header">
        <div>
            <h1 class="rb-brand">Rừng Beauty</h1>
            <p class="rb-subtitle">Báo cáo quản trị ERP · Dữ liệu từ Odoo Online (edu-rungbeauty) · Đơn vị tiền tệ: VNĐ</p>
        </div>
        <div class="rb-status-pill">
            <span class="status-dot {dot_cls}"></span>
            <span>{src_text}</span>
            <span style="color:{BORDER};">|</span>
            <span>{synced_at}</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# =============================================================================
# PRECOMPUTE KPIs
# =============================================================================
rev_untaxed = float(so_f["amount_untaxed"].sum()) if not so_f.empty else 0.0
rev_total = float(so_f["amount_total"].sum()) if not so_f.empty else 0.0
gross_margin = float(so_f["margin"].sum()) if not so_f.empty else 0.0
margin_pct = (gross_margin / rev_untaxed * 100.0) if rev_untaxed > 0 else 0.0
so_count = int(len(so_f))

inv_value = float(iq_f["value"].sum()) if not iq_f.empty else 0.0
inv_qty = float(iq_f["quantity"].sum()) if not iq_f.empty else 0.0
xdate_val = (
    float(iq_f[iq_f["location_id_name"].fillna("").str.contains("Xa-Date", case=False)]["value"].sum())
    if not iq_f.empty
    else 0.0
)

lot_warn_count = 0
lot_missing_exp = 0
if not lot_f.empty:
    lot_warn_count = int(
        lot_f["fefo_status"].isin(["Đã hết hạn", "Cận date (< 90 ngày)", "Cần xả date (< 180 ngày)"]).sum()
    )
    lot_missing_exp = int((lot_f["fefo_status"] == "Chưa khai báo HSD").sum())

open_ar = (
    float(
        account_moves[
            (account_moves["move_type"] == "out_invoice")
            & (account_moves["state"] == "posted")
            & (account_moves["payment_state"] != "paid")
        ]["abs_residual"].sum()
    )
    if not account_moves.empty
    else 0.0
)
open_ap = (
    float(
        account_moves[
            (account_moves["move_type"] == "in_invoice")
            & (account_moves["state"] == "posted")
            & (account_moves["payment_state"] != "paid")
        ]["abs_residual"].sum()
    )
    if not account_moves.empty
    else 0.0
)

crm_pipeline = float(crm_leads["expected_revenue"].sum()) if not crm_leads.empty else 0.0
crm_weighted = float(crm_leads["weighted_revenue"].sum()) if not crm_leads.empty else 0.0

# =============================================================================
# 5 ERP TABS
# =============================================================================
tab_overview, tab_sales, tab_inventory, tab_purchase_acc, tab_crm, tab_ml = st.tabs(
    [
        "Tổng quan",
        "Bán hàng & Lợi nhuận",
        "Kho bãi & FEFO",
        "Mua hàng & Kế toán",
        "CRM & Khách hàng",
        "Dự báo & Gợi ý ML",
    ]
)

# -----------------------------------------------------------------------------
# TAB 1: OVERVIEW
# -----------------------------------------------------------------------------
with tab_overview:
    k1, k2, k3 = st.columns(3)
    with k1:
        st.markdown(
            kpi_card("Doanh thu (có thuế)", f"{fmt_short_vnd(rev_total)} ₫", f"{so_count} đơn · chưa thuế {fmt_short_vnd(rev_untaxed)} ₫"),
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            kpi_card("Lợi nhuận gộp", f"{fmt_short_vnd(gross_margin)} ₫", f"Biên LN: {margin_pct:.1f}%", "sub-good"),
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            kpi_card("Giá trị tồn kho", f"{fmt_short_vnd(inv_value)} ₫", f"{inv_qty:,.0f} đv · Xả date {fmt_short_vnd(xdate_val)} ₫"),
            unsafe_allow_html=True,
        )
    st.markdown('<div style="height:0.65rem"></div>', unsafe_allow_html=True)
    k4, k5, k6 = st.columns(3)
    with k4:
        st.markdown(
            kpi_card(
                "Cảnh báo lô / HSD",
                f"{lot_warn_count} lô",
                f"{lot_missing_exp} lô thiếu HSD",
                "sub-warn" if (lot_warn_count > 0 or lot_missing_exp > 0) else "",
            ),
            unsafe_allow_html=True,
        )
    with k5:
        st.markdown(
            kpi_card("Phải thu (AR)", f"{fmt_short_vnd(open_ar)} ₫", f"Phải trả NCC: {fmt_short_vnd(open_ap)} ₫", "sub-danger" if open_ap > open_ar else ""),
            unsafe_allow_html=True,
        )
    with k6:
        st.markdown(
            kpi_card("Pipeline CRM", f"{fmt_short_vnd(crm_pipeline)} ₫", f"Trọng số: {fmt_short_vnd(crm_weighted)} ₫"),
            unsafe_allow_html=True,
        )

    st.write("")
    c_left, c_right = st.columns([1.45, 1])

    with c_left:
        section_title("Doanh thu & Lợi nhuận gộp theo đơn hàng")
        if not so_f.empty:
            chart_df = so_f.sort_values("date_order").copy()
            fig = go.Figure()
            fig.add_trace(
                go.Bar(
                    x=chart_df["name"],
                    y=chart_df["amount_untaxed"],
                    name="Doanh thu chưa thuế",
                    marker_color=SAGE_DEEP,
                    text=[fmt_short_vnd(v) for v in chart_df["amount_untaxed"]],
                    textposition="outside",
                    textfont=dict(size=11, color=INK_MUTED),
                    hovertemplate="<b>%{x}</b><br>%{fullData.name}: %{y:,.0f} ₫<extra></extra>",
                )
            )
            fig.add_trace(
                go.Bar(
                    x=chart_df["name"],
                    y=chart_df["margin"],
                    name="Lợi nhuận gộp",
                    marker_color=SAND,
                    text=[fmt_short_vnd(v) for v in chart_df["margin"]],
                    textposition="outside",
                    textfont=dict(size=11, color=INK_MUTED),
                    hovertemplate="<b>%{x}</b><br>%{fullData.name}: %{y:,.0f} ₫<extra></extra>",
                )
            )
            fig.update_layout(barmode="group", yaxis_title="VNĐ")
            _render_chart(fig, 340)
        else:
            st.info("Không có đơn hàng phù hợp bộ lọc hiện tại.")

    with c_right:
        section_title("Tỷ trọng doanh thu theo kênh bán")
        if not so_f.empty:
            ch_df = so_f.groupby("team_id_name", as_index=False)["amount_total"].sum()
            fig_ch = px.pie(
                ch_df,
                names="team_id_name",
                values="amount_total",
                hole=0.62,
                color_discrete_sequence=CHART_PALETTE,
            )
            fig_ch.update_traces(
                textposition="inside",
                textinfo="percent+label",
                textfont=dict(size=12, color="#FFFFFF"),
                marker=dict(line=dict(color="#FFFFFF", width=2)),
                hovertemplate="<b>%{label}</b><br>%{value:,.0f} ₫ (%{percent})<extra></extra>",
            )
            fig_ch.update_layout(
                annotations=[
                    dict(
                        text=f"<b>{fmt_short_vnd(ch_df['amount_total'].sum())} ₫</b><br><span style='font-size:11px;color:#7A857F'>Tổng doanh thu</span>",
                        x=0.5,
                        y=0.5,
                        showarrow=False,
                        font=dict(family="Geist, Inter, sans-serif", size=14, color=INK),
                    )
                ]
            )
            _render_chart(fig_ch, 340, legend_top=False)
        else:
            st.info("Chưa có dữ liệu kênh bán.")

    st.write("")
    c_p1, c_p2 = st.columns([1.3, 1])
    with c_p1:
        section_title("Sản phẩm dẫn đầu theo Doanh thu & Lợi nhuận gộp")
        if not sl_f.empty:
            is_del = _safe_bool_series(sl_f, "is_delivery")
            is_disc = _safe_bool_series(sl_f, "is_discount")
            prod_lines = sl_f[~is_del & ~is_disc].copy()
            if not prod_lines.empty:
                top_p = (
                    prod_lines.groupby("product_id_name", as_index=False)[["price_subtotal", "margin", "product_uom_qty"]]
                    .sum()
                    .sort_values("price_subtotal", ascending=True)
                    .tail(10)
                )
                top_p["short_label"] = top_p["product_id_name"].map(lambda x: _short_product_label(x, 26))
                fig_tp = go.Figure()
                fig_tp.add_trace(
                    go.Bar(
                        y=top_p["short_label"],
                        x=top_p["price_subtotal"],
                        customdata=top_p["product_id_name"],
                        hovertemplate="%{customdata}<br>%{x:,.0f} ₫<extra>%{fullData.name}</extra>",
                        name="Doanh thu",
                        orientation="h",
                        marker_color=EUCALYPTUS,
                    )
                )
                fig_tp.add_trace(
                    go.Bar(
                        y=top_p["short_label"],
                        x=top_p["margin"],
                        customdata=top_p["product_id_name"],
                        hovertemplate="%{customdata}<br>%{x:,.0f} ₫<extra>%{fullData.name}</extra>",
                        name="Lợi nhuận gộp",
                        orientation="h",
                        marker_color=SAND,
                    )
                )
                fig_tp.update_layout(barmode="overlay", xaxis_title="VNĐ")
                _render_chart(fig_tp, 360)
            else:
                st.info("Chưa có dòng sản phẩm mỹ phẩm trong phạm vi lọc.")
        else:
            st.info("Chưa có dữ liệu dòng đơn hàng.")

    with c_p2:
        section_title("Tóm tắt bảng dữ liệu đồng bộ")
        summary_rows = [
            {"Bảng dữ liệu": k, "Bản ghi": int(len(v)), "Phân hệ": mod}
            for k, v, mod in [
                ("sales_orders", sales_orders, "Bán hàng"),
                ("sales_lines", sales_lines, "Bán hàng"),
                ("purchase_orders", purchase_orders, "Mua hàng"),
                ("inventory_lots", inventory_lots, "Kho FEFO"),
                ("inventory_quants", inventory_quants, "Tồn kho"),
                ("account_moves", account_moves, "Kế toán"),
                ("crm_leads", crm_leads, "CRM"),
                ("products", products, "Danh mục"),
            ]
        ]
        st.dataframe(pd.DataFrame(summary_rows), width="stretch", hide_index=True, height=360)

# -----------------------------------------------------------------------------
# TAB 2: SALES & MARGIN
# -----------------------------------------------------------------------------
with tab_sales:
    st.markdown(
        '<p class="tab-lead">Phân tích doanh thu và biên lợi nhuận gộp theo đơn hàng, khách hàng và từng SKU mỹ phẩm. Có thể loại trừ phí giao hàng và mã chiết khấu để phản ánh đúng biên lợi nhuận sản phẩm.</p>',
        unsafe_allow_html=True,
    )
    exclude_non_product = st.checkbox("Loại trừ phí giao hàng & mã giảm giá khi phân tích SKU", value=True, key="tab2_excl_non_prod")

    s_col1, s_col2 = st.columns([1.25, 1])
    with s_col1:
        section_title("Biên lợi nhuận gộp (%) theo SKU")
        if not sl_f.empty:
            sl_sku = sl_f.copy()
            if exclude_non_product:
                sl_sku = sl_sku[~_safe_bool_series(sl_sku, "is_delivery") & ~_safe_bool_series(sl_sku, "is_discount")]
            if not sl_sku.empty:
                sku_agg = sl_sku.groupby("product_id_name", as_index=False)[
                    ["price_subtotal", "margin", "product_uom_qty", "qty_delivered"]
                ].sum()
                sku_agg["margin_pct"] = sku_agg.apply(
                    lambda r: round(r["margin"] / r["price_subtotal"] * 100, 1) if r["price_subtotal"] > 0 else 0.0,
                    axis=1,
                )
                sku_agg["short_label"] = sku_agg["product_id_name"].map(lambda x: _short_product_label(x, 22))
                sku_plot = sku_agg.sort_values("margin_pct", ascending=True).reset_index(drop=True)
                top_n = min(3, len(sku_plot))
                bar_colors = [
                    SAGE_DEEP if i >= len(sku_plot) - top_n else EUCALYPTUS
                    for i in range(len(sku_plot))
                ]
                fig_mp = go.Figure(
                    go.Bar(
                        x=sku_plot["margin_pct"],
                        y=sku_plot["short_label"],
                        orientation="h",
                        marker_color=bar_colors,
                        text=[f"{v:.1f}%" for v in sku_plot["margin_pct"]],
                        textposition="outside",
                        cliponaxis=False,
                        textfont=dict(size=10.5, color=INK_MUTED),
                        customdata=sku_plot[["product_id_name", "price_subtotal"]].values,
                        hovertemplate="<b>%{customdata[0]}</b><br>Biên LN gộp: %{x:.1f}%<br>Doanh thu: %{customdata[1]:,.0f} ₫<extra></extra>",
                        showlegend=False,
                    )
                )
                max_mp = float(sku_plot["margin_pct"].max()) if not sku_plot.empty else 50.0
                fig_mp.update_xaxes(range=[0, max(max_mp * 1.24, 10.0)], title="Biên LN gộp (%)")
                _render_chart(fig_mp, 390, legend_top=False)
            else:
                st.info("Không có dòng SKU phù hợp bộ lọc.")
        else:
            st.info("Không có dữ liệu dòng đơn bán.")

    with s_col2:
        section_title("Doanh thu theo khách hàng & trạng thái đơn")
        if not so_f.empty:
            cust_df = (
                so_f.groupby(["partner_id_name", "state_vi"], as_index=False)[["amount_total", "margin"]]
                .sum()
                .sort_values("amount_total", ascending=False)
            )
            fig_cu = px.bar(
                cust_df,
                x="amount_total",
                y="partner_id_name",
                color="state_vi",
                orientation="h",
                color_discrete_sequence=[SAGE_DEEP, SAND, EUCALYPTUS],
                labels={"amount_total": "Doanh thu có thuế (VNĐ)", "partner_id_name": "Khách hàng", "state_vi": "Trạng thái"},
            )
            _render_chart(fig_cu, 390)
        else:
            st.info("Không có đơn hàng trong bộ lọc.")

    st.write("")
    section_title("Chi tiết đơn bán hàng (sale.order)")
    if not so_f.empty:
        disp_so = so_f[
            [
                "name",
                "order_date",
                "partner_id_name",
                "team_id_name",
                "state_vi",
                "invoice_status_vi",
                "amount_untaxed",
                "amount_total",
                "margin",
                "margin_pct",
            ]
        ].rename(
            columns={
                "name": "Mã đơn",
                "order_date": "Ngày đặt",
                "partner_id_name": "Khách hàng",
                "team_id_name": "Kênh bán",
                "state_vi": "Trạng thái",
                "invoice_status_vi": "Hóa đơn",
                "amount_untaxed": "Chưa thuế (VNĐ)",
                "amount_total": "Tổng tiền (VNĐ)",
                "margin": "LN gộp (VNĐ)",
                "margin_pct": "Biên LN (%)",
            }
        )
        st.dataframe(
            disp_so.style.format(
                {
                    "Chưa thuế (VNĐ)": "{:,.0f}",
                    "Tổng tiền (VNĐ)": "{:,.0f}",
                    "LN gộp (VNĐ)": "{:,.0f}",
                    "Biên LN (%)": "{:.1f}%",
                }
            ),
            width="stretch",
            hide_index=True,
        )

    st.write("")
    section_title("Chi tiết dòng sản phẩm (sale.order.line)")
    if not sl_f.empty:
        sl_disp_src = sl_f.copy()
        if exclude_non_product:
            sl_disp_src = sl_disp_src[~_safe_bool_series(sl_disp_src, "is_delivery") & ~_safe_bool_series(sl_disp_src, "is_discount")]
        disp_sl = sl_disp_src[
            [c for c in ["order_id_name", "sku", "product_id_name", "product_uom_qty", "qty_delivered", "price_unit", "purchase_price", "price_subtotal", "margin", "margin_pct"] if c in sl_disp_src.columns]
        ].rename(
            columns={
                "order_id_name": "Mã đơn",
                "sku": "SKU",
                "product_id_name": "Sản phẩm",
                "product_uom_qty": "SL đặt",
                "qty_delivered": "SL đã giao",
                "price_unit": "Đơn giá bán",
                "purchase_price": "Giá vốn",
                "price_subtotal": "Thành tiền",
                "margin": "LN gộp",
                "margin_pct": "Biên LN (%)",
            }
        )
        st.dataframe(disp_sl, width="stretch", hide_index=True)

# -----------------------------------------------------------------------------
# TAB 3: INVENTORY & FEFO ALERTS
# -----------------------------------------------------------------------------
with tab_inventory:
    st.markdown(
        '<p class="tab-lead">Theo dõi tồn kho theo vị trí (WH/Stock, WH/Xa-Date) và kiểm soát hạn sử dụng theo nguyên tắc FEFO để kịp thời luân chuyển các lô cận date.</p>',
        unsafe_allow_html=True,
    )

    i1, i2, i3, i4 = st.columns(4)
    total_avail = float(iq_f["available_quantity"].sum()) if not iq_f.empty else 0.0
    total_resv = float(iq_f["reserved_quantity"].sum()) if not iq_f.empty else 0.0
    with i1:
        st.markdown(kpi_card("Tổng giá trị tồn kho", f"{fmt_short_vnd(inv_value)} ₫", f"{inv_qty:,.0f} đơn vị trong kho"), unsafe_allow_html=True)
    with i2:
        st.markdown(kpi_card("Tồn khả dụng", f"{total_avail:,.0f} sp", f"Đang giữ chỗ: {total_resv:,.0f} sp"), unsafe_allow_html=True)
    with i3:
        st.markdown(
            kpi_card("Giá trị tại WH/Xa-Date", f"{fmt_short_vnd(xdate_val)} ₫", "Ưu tiên xả hàng / GWP", "sub-warn" if xdate_val > 0 else ""),
            unsafe_allow_html=True,
        )
    with i4:
        st.markdown(
            kpi_card("Lô chưa khai báo HSD", f"{lot_missing_exp} lô", f"Cận date <180 ngày: {lot_warn_count} lô", "sub-warn" if lot_missing_exp > 0 else ""),
            unsafe_allow_html=True,
        )

    st.write("")
    ic1, ic2 = st.columns([1.45, 1])

    with ic1:
        section_title("Giá trị tồn kho theo sản phẩm & vị trí")
        if not iq_f.empty:
            active_q = iq_f[iq_f["quantity"] > 0].copy()
            if not active_q.empty:
                active_q["short_name"] = active_q["product_id_name"].map(lambda x: _short_product_label(x, 26))
                val_agg = (
                    active_q.groupby(["short_name", "location_id_name"], as_index=False)["value"]
                    .sum()
                    .sort_values("value", ascending=True)
                )
                fig_iv = px.bar(
                    val_agg,
                    x="value",
                    y="short_name",
                    color="location_id_name",
                    orientation="h",
                    color_discrete_map={"WH/Stock": SAGE_DEEP, "WH/Xa-Date": TERRACOTTA},
                    labels={"value": "Giá trị tồn kho (VNĐ)", "short_name": "Sản phẩm", "location_id_name": "Vị trí kho"},
                )
                _render_chart(fig_iv, 440)
        else:
            st.info("Chưa có dữ liệu tồn kho.")

    with ic2:
        section_title("Phân bố lô theo trạng thái FEFO")
        if not lot_f.empty:
            fefo_counts = lot_f.groupby("fefo_status", as_index=False)["id"].count().rename(columns={"id": "lot_count"})
            color_map = {
                "Đã hết hạn": "#7F1D1D",
                "Cận date (< 90 ngày)": BURGUNDY,
                "Cần xả date (< 180 ngày)": SAND,
                "An toàn (>= 180 ngày)": ARC_GREEN,
                "Chưa khai báo HSD": STONE,
            }
            fig_fe = px.pie(
                fefo_counts,
                names="fefo_status",
                values="lot_count",
                hole=0.6,
                color="fefo_status",
                color_discrete_map=color_map,
            )
            fig_fe.update_traces(
                textinfo="value+percent",
                textfont=dict(size=12, color="#FFFFFF"),
                marker=dict(line=dict(color="#FFFFFF", width=2)),
                hovertemplate="<b>%{label}</b><br>%{value} lô (%{percent})<extra></extra>",
            )
            fig_fe.update_layout(
                annotations=[
                    dict(
                        text=f"<b>{int(fefo_counts['lot_count'].sum())} lô</b><br><span style='font-size:11px;color:#7A857F'>Tổng lô hàng</span>",
                        x=0.5,
                        y=0.5,
                        showarrow=False,
                        font=dict(family="Geist, Inter, sans-serif", size=14, color=INK),
                    )
                ]
            )
            _render_chart(fig_fe, 440, legend_top=False)
        else:
            st.info("Chưa có dữ liệu lô hàng.")

    st.write("")
    section_title("Bảng theo dõi Lô & Hạn sử dụng (Ưu tiên FEFO)")
    if not lot_f.empty:
        lot_disp = lot_f.copy()
        lot_disp["sort_key"] = lot_disp["days_to_expiry"].fillna(99999)
        lot_disp = lot_disp.sort_values(["sort_key", "location_resolved"])

        cols_show = [
            "name",
            "sku",
            "product_id_name",
            "location_resolved",
            "product_qty",
            "lot_value",
            "expiration_date_str",
            "days_to_expiry",
            "fefo_status",
            "fefo_action",
        ]
        cols_show = [c for c in cols_show if c in lot_disp.columns]
        renamed = lot_disp[cols_show].rename(
            columns={
                "name": "Mã lô",
                "sku": "SKU",
                "product_id_name": "Sản phẩm",
                "location_resolved": "Vị trí kho",
                "product_qty": "SL tồn lô",
                "lot_value": "Giá trị lô (VNĐ)",
                "expiration_date_str": "Hạn sử dụng",
                "days_to_expiry": "Số ngày còn lại",
                "fefo_status": "Trạng thái FEFO",
                "fefo_action": "Hành động khuyến nghị",
            }
        )

        def _highlight_fefo(row):
            status = str(row.get("Trạng thái FEFO", ""))
            loc = str(row.get("Vị trí kho", ""))
            if "Đã hết hạn" in status:
                return ["background-color: #FEF2F2; color: #7F1D1D"] * len(row)
            if "Cận date" in status or "Xa-Date" in loc:
                return ["background-color: #FFF7ED; color: #9A3412"] * len(row)
            if "Cần xả date" in status:
                return ["background-color: #FEFCE8; color: #854D0E"] * len(row)
            if "Chưa khai báo" in status:
                return ["background-color: #F5F5F4; color: #57534E"] * len(row)
            return [""] * len(row)

        st.dataframe(renamed.style.apply(_highlight_fefo, axis=1), width="stretch", hide_index=True)

# -----------------------------------------------------------------------------
# TAB 4: PURCHASE & ACCOUNTING
# -----------------------------------------------------------------------------
with tab_purchase_acc:
    st.markdown(
        '<p class="tab-lead">Kiểm soát chu trình mua hàng (đối chiếu 3 chiều PO – Phiếu nhập – Hóa đơn NCC) và công nợ Phải thu (AR) / Phải trả (AP).</p>',
        unsafe_allow_html=True,
    )

    po_total = float(purchase_orders["amount_total"].sum()) if not purchase_orders.empty else 0.0
    po_to_bill = (
        int((purchase_orders["invoice_status"] == "to invoice").sum())
        if not purchase_orders.empty
        else 0
    )
    invoiced_ar_total = (
        float(account_moves[account_moves["move_type"] == "out_invoice"]["abs_total"].sum())
        if not account_moves.empty
        else 0.0
    )

    p1, p2, p3, p4 = st.columns(4)
    with p1:
        st.markdown(kpi_card("Tổng giá trị PO", f"{fmt_short_vnd(po_total)} ₫", f"{len(purchase_orders)} đơn mua hàng"), unsafe_allow_html=True)
    with p2:
        st.markdown(
            kpi_card("PO chờ xuất hóa đơn", f"{po_to_bill} đơn", "Kiểm tra đối chiếu 3-Way Match", "sub-warn" if po_to_bill > 0 else ""),
            unsafe_allow_html=True,
        )
    with p3:
        st.markdown(kpi_card("Phải thu khách (AR)", f"{fmt_short_vnd(open_ar)} ₫", f"Đã xuất HĐ bán: {fmt_short_vnd(invoiced_ar_total)} ₫"), unsafe_allow_html=True)
    with p4:
        st.markdown(
            kpi_card("Phải trả NCC (AP)", f"{fmt_short_vnd(open_ap)} ₫", f"Ròng (AR − AP): {fmt_short_vnd(open_ar - open_ap)} ₫", "sub-danger" if open_ap > open_ar else ""),
            unsafe_allow_html=True,
        )

    st.write("")
    pa1, pa2 = st.columns(2)
    with pa1:
        section_title("Giá trị mua hàng theo trạng thái hóa đơn")
        if not purchase_orders.empty:
            po_grp = purchase_orders.groupby(["partner_id_name", "invoice_status_vi"], as_index=False)["amount_total"].sum()
            fig_po = px.bar(
                po_grp,
                x="partner_id_name",
                y="amount_total",
                color="invoice_status_vi",
                text=[fmt_short_vnd(v) for v in po_grp["amount_total"]],
                color_discrete_sequence=[SAGE_DEEP, SAND],
                labels={"partner_id_name": "Nhà cung cấp", "amount_total": "Giá trị PO (VNĐ)", "invoice_status_vi": "Trạng thái HĐ"},
            )
            fig_po.update_traces(textposition="outside", textfont=dict(size=11, color=INK_MUTED))
            _render_chart(fig_po, 340)
        else:
            st.info("Chưa có dữ liệu đơn mua hàng.")

    with pa2:
        section_title("Công nợ Phải thu (AR) vs Phải trả (AP)")
        if not account_moves.empty:
            am_grp = account_moves.groupby(["doc_type_vi", "payment_status_vi"], as_index=False)["abs_total"].sum()
            fig_am = px.bar(
                am_grp,
                x="doc_type_vi",
                y="abs_total",
                color="payment_status_vi",
                barmode="stack",
                text=[fmt_short_vnd(v) for v in am_grp["abs_total"]],
                color_discrete_sequence=[SAND, TERRACOTTA, SAGE_DEEP],
                labels={"doc_type_vi": "Loại chứng từ", "abs_total": "Giá trị (VNĐ)", "payment_status_vi": "Thanh toán"},
            )
            fig_am.update_traces(textfont=dict(size=11, color="#FFFFFF"))
            _render_chart(fig_am, 340)
        else:
            st.info("Chưa có dữ liệu hóa đơn.")

    st.write("")
    section_title("Danh sách đơn mua hàng (purchase.order)")
    if not purchase_orders.empty:
        po_disp = purchase_orders[
            ["name", "order_date", "partner_id_name", "state_vi", "invoice_status_vi", "amount_untaxed", "amount_total"]
        ].rename(
            columns={
                "name": "Mã PO",
                "order_date": "Ngày đặt",
                "partner_id_name": "Nhà cung cấp",
                "state_vi": "Trạng thái",
                "invoice_status_vi": "Đối chiếu HĐ",
                "amount_untaxed": "Chưa thuế (VNĐ)",
                "amount_total": "Tổng tiền (VNĐ)",
            }
        )
        st.dataframe(po_disp, width="stretch", hide_index=True)

    st.write("")
    section_title("Hóa đơn bán & Hóa đơn nhà cung cấp (account.move)")
    if not account_moves.empty:
        am_disp = account_moves[
            ["name", "doc_type_vi", "partner_id_name", "invoice_date", "invoice_date_due", "payment_status_vi", "abs_total", "abs_residual", "days_overdue"]
        ].rename(
            columns={
                "name": "Số chứng từ",
                "doc_type_vi": "Loại",
                "partner_id_name": "Đối tác",
                "invoice_date": "Ngày hóa đơn",
                "invoice_date_due": "Hạn thanh toán",
                "payment_status_vi": "Thanh toán",
                "abs_total": "Tổng tiền (VNĐ)",
                "abs_residual": "Còn nợ (VNĐ)",
                "days_overdue": "Quá hạn (ngày)",
            }
        )
        st.dataframe(am_disp, width="stretch", hide_index=True)

# -----------------------------------------------------------------------------
# TAB 5: CRM & PIPELINE
# -----------------------------------------------------------------------------
with tab_crm:
    st.markdown(
        '<p class="tab-lead">Theo dõi phễu chuyển đổi khách hàng tiềm năng (CRM Pipeline) theo từng giai đoạn tư vấn và doanh thu kỳ vọng có trọng số xác suất.</p>',
        unsafe_allow_html=True,
    )

    won_count = int(crm_leads["stage_id_name"].fillna("").str.contains("Won", case=False).sum()) if not crm_leads.empty else 0
    total_leads = len(crm_leads)
    win_rate = (won_count / total_leads * 100.0) if total_leads > 0 else 0.0

    cm1, cm2, cm3, cm4 = st.columns(4)
    with cm1:
        st.markdown(kpi_card("Tổng cơ hội CRM", f"{total_leads} cơ hội", f"Đã chốt (Won): {won_count}"), unsafe_allow_html=True)
    with cm2:
        st.markdown(kpi_card("Tỷ lệ chốt đơn", f"{win_rate:.1f}%", "Tính trên tổng cơ hội", "sub-good" if win_rate > 0 else ""), unsafe_allow_html=True)
    with cm3:
        st.markdown(kpi_card("Tổng Pipeline", f"{fmt_short_vnd(crm_pipeline)} ₫", "Doanh thu dự kiến thô"), unsafe_allow_html=True)
    with cm4:
        st.markdown(kpi_card("Doanh thu trọng số", f"{fmt_short_vnd(crm_weighted)} ₫", "Dự kiến × Xác suất (%)"), unsafe_allow_html=True)

    st.write("")
    cr1, cr2 = st.columns(2)

    with cr1:
        section_title("Phễu CRM theo giai đoạn")
        if not crm_leads.empty:
            stage_df = (
                crm_leads.groupby(["stage_id_id", "stage_id_name"], as_index=False)
                .agg(lead_count=("id", "count"), expected_revenue=("expected_revenue", "sum"), weighted_revenue=("weighted_revenue", "sum"))
                .sort_values("stage_id_id")
            )
            fig_fun = px.funnel(
                stage_df,
                y="stage_id_name",
                x="expected_revenue",
                color_discrete_sequence=[SAGE_DEEP],
                text="lead_count",
                labels={"stage_id_name": "Giai đoạn", "expected_revenue": "Doanh thu dự kiến"},
            )
            fig_fun.update_traces(
                texttemplate="%{x:,.0f} ₫ (%{text} cơ hội)",
                textfont=dict(size=11.5, color="#FFFFFF"),
                marker=dict(line=dict(color="#FFFFFF", width=1.5)),
            )
            _render_chart(fig_fun, 350, legend_top=False)
        else:
            st.info("Chưa có dữ liệu CRM.")

    with cr2:
        section_title("Doanh thu dự kiến vs Trọng số xác suất")
        if not crm_leads.empty:
            stage_df["short_stage"] = stage_df["stage_id_name"].astype(str).str.replace(r"\s*\(.*\)", "", regex=True)
            fig_cw = go.Figure()
            fig_cw.add_trace(
                go.Bar(
                    x=stage_df["short_stage"],
                    y=stage_df["expected_revenue"],
                    customdata=stage_df["stage_id_name"],
                    hovertemplate="%{customdata}<br>%{y:,.0f} ₫<extra>%{fullData.name}</extra>",
                    name="Dự kiến thô",
                    marker_color=EUCALYPTUS,
                )
            )
            fig_cw.add_trace(
                go.Bar(
                    x=stage_df["short_stage"],
                    y=stage_df["weighted_revenue"],
                    customdata=stage_df["stage_id_name"],
                    hovertemplate="%{customdata}<br>%{y:,.0f} ₫<extra>%{fullData.name}</extra>",
                    name="Trọng số xác suất",
                    marker_color=SAND,
                )
            )
            fig_cw.update_layout(barmode="group", yaxis_title="VNĐ")
            _render_chart(fig_cw, 350)

    st.write("")
    section_title("Danh sách cơ hội bán hàng (crm.lead)")
    if not crm_leads.empty:
        disp_crm = crm_leads[
            ["name", "partner_id_name", "stage_id_name", "expected_revenue", "probability", "weighted_revenue", "create_date_str"]
        ].rename(
            columns={
                "name": "Cơ hội",
                "partner_id_name": "Khách hàng",
                "stage_id_name": "Giai đoạn",
                "expected_revenue": "DT dự kiến (VNĐ)",
                "probability": "Xác suất (%)",
                "weighted_revenue": "DT trọng số (VNĐ)",
                "create_date_str": "Ngày tạo",
            }
        )
        st.dataframe(
            disp_crm,
            width="stretch",
            hide_index=True,
            column_config={
                "Xác suất (%)": st.column_config.ProgressColumn(
                    "Xác suất (%)", min_value=0, max_value=100, format="%.1f%%", width="medium"
                ),
                "DT dự kiến (VNĐ)": st.column_config.NumberColumn(format="%,.0f ₫"),
                "DT trọng số (VNĐ)": st.column_config.NumberColumn(format="%,.0f ₫"),
            },
        )

# -----------------------------------------------------------------------------
# TAB 6: ML RECOMMENDER & DEMAND FORECASTING
# -----------------------------------------------------------------------------
with tab_ml:
    st.markdown(
        '<p class="tab-lead">Ứng dụng Học máy (TF-IDF + Cosine Similarity kết hợp ưu tiên xả lô FEFO) để gợi ý sản phẩm bán kèm / xây dựng routine theo loại da, và mô hình hồi quy Ridge kết hợp điểm đặt hàng lại (ROP) để dự báo tồn kho và đề xuất nhập hàng.</p>',
        unsafe_allow_html=True,
    )

    catalog_ml = _cached_ml_catalog(products, inventory_quants, inventory_lots)
    if catalog_ml.empty:
        st.info("Chưa có dữ liệu sản phẩm mỹ phẩm để chạy mô hình ML.")
    else:
        @st.fragment
        def _render_ml_section() -> None:
            ml_mode = st.radio(
                "Chế độ phân tích ML",
                options=[
                    "Gợi ý sản phẩm & Routine (Content-Based ML)",
                    "Dự báo nhu cầu & Đề xuất nhập hàng (ROP)",
                ],
                horizontal=True,
                label_visibility="collapsed",
            )
            st.markdown('<div class="card-divider"></div>', unsafe_allow_html=True)

            if ml_mode.startswith("Gợi ý"):
                sim_key = (
                    str(metadata.get("synced_at", "")),
                    tuple(catalog_ml["id"].tolist()),
                    round(float(catalog_ml["available_qty"].sum()), 2),
                )
                vectorizer, tfidf_matrix, sim_matrix = _cached_tfidf_bundle(sim_key, catalog_ml)
                rec_submode = st.radio(
                    "Kịch bản gợi ý",
                    options=[
                        "Gợi ý theo sản phẩm đang xem",
                        "Tư vấn Routine theo Loại da & Ngân sách",
                    ],
                    horizontal=True,
                )

                if rec_submode == "Gợi ý theo sản phẩm đang xem":
                    rc1, rc2, rc3 = st.columns([1.9, 1.1, 1.45])
                    prod_labels = {
                        int(r["id"]): f"[{r['default_code']}] {r['name']}"
                        for _, r in catalog_ml.sort_values(["routine_step", "name"]).iterrows()
                    }
                    with rc1:
                        selected_pid = st.selectbox(
                            "Sản phẩm khách đang xem",
                            options=list(prod_labels.keys()),
                            format_func=lambda x: prod_labels[x],
                        )
                    with rc2:
                        fefo_weight = st.slider("Trọng số ưu tiên tồn / FEFO", 0.0, 0.5, 0.25, 0.05)
                    with rc3:
                        st.markdown('<div style="height:1.65rem"></div>', unsafe_allow_html=True)
                        cross_sell_only = st.checkbox("Chỉ gợi ý khác bước skincare", value=True)

                    src_row = catalog_ml[catalog_ml["id"] == selected_pid].iloc[0]
                    st.markdown(
                        f'<p class="tab-lead" style="margin-top:0.2rem;">Đang phân tích: <strong>{src_row["name"]}</strong> · Bước: {src_row["routine_step"]} · Loại da: {src_row["skin_types"] or "Chưa gắn"} · Giá bán: {fmt_short_vnd(src_row["list_price"])} ₫</p>',
                        unsafe_allow_html=True,
                    )

                    rec_df = ml.recommend_by_product(
                        catalog_ml,
                        sim_matrix,
                        product_id=selected_pid,
                        top_k=6,
                        cross_sell_only=cross_sell_only,
                        fefo_weight=fefo_weight,
                    )

                    if not rec_df.empty:
                        rc_left, rc_right = st.columns([1.25, 1])
                        with rc_left:
                            section_title("Điểm phù hợp (Tương đồng nội dung vs Tổng hợp FEFO)")
                            plot_rec = rec_df.copy().iloc[::-1]
                            plot_rec["short_label"] = plot_rec["name"].map(lambda x: _short_product_label(x, 24))
                            fig_rec = go.Figure()
                            fig_rec.add_trace(
                                go.Bar(
                                    y=plot_rec["short_label"],
                                    x=plot_rec["similarity_pct"],
                                    customdata=plot_rec["name"],
                                    hovertemplate="%{customdata}<br>%{x:.1f}%<extra>%{fullData.name}</extra>",
                                    name="Tương đồng TF-IDF (%)",
                                    orientation="h",
                                    marker_color=EUCALYPTUS,
                                )
                            )
                            fig_rec.add_trace(
                                go.Bar(
                                    y=plot_rec["short_label"],
                                    x=plot_rec["hybrid_score_pct"],
                                    customdata=plot_rec["name"],
                                    hovertemplate="%{customdata}<br>%{x:.1f}%<extra>%{fullData.name}</extra>",
                                    name="Điểm tổng hợp FEFO (%)",
                                    orientation="h",
                                    marker_color=SAGE_DEEP,
                                )
                            )
                            fig_rec.update_layout(barmode="group", xaxis_title="Điểm (%)")
                            _render_chart(fig_rec, 340)

                        with rc_right:
                            section_title("So sánh giá bán & biên lợi nhuận gợi ý")
                            fig_mg = go.Figure(
                                go.Bar(
                                    x=rec_df["default_code"],
                                    y=rec_df["unit_margin_pct"],
                                    marker_color="#4F7C60",
                                    text=[f"{v:.1f}%" for v in rec_df["unit_margin_pct"]],
                                    textposition="outside",
                                    textfont=dict(size=11, color=INK_MUTED),
                                    customdata=rec_df[["name", "available_qty"]].values,
                                    hovertemplate="<b>%{customdata[0]}</b><br>Biên LN gộp: %{y:.1f}%<br>Tồn khả dụng: %{customdata[1]:,.0f} sp<extra></extra>",
                                    showlegend=False,
                                )
                            )
                            fig_mg.update_yaxes(title="Biên LN gộp (%)")
                            _render_chart(fig_mg, 340, legend_top=False)

                        section_title("Top sản phẩm đề xuất bán kèm")
                        rec_disp = rec_df[
                            ["default_code", "name", "routine_step", "skin_types", "list_price", "unit_margin_pct", "available_qty", "similarity_pct", "hybrid_score_pct", "fefo_note"]
                        ].rename(
                            columns={
                                "default_code": "SKU",
                                "name": "Sản phẩm",
                                "routine_step": "Bước skincare",
                                "skin_types": "Loại da",
                                "list_price": "Giá bán (VNĐ)",
                                "unit_margin_pct": "Biên LN (%)",
                                "available_qty": "Tồn khả dụng",
                                "similarity_pct": "Tương đồng (%)",
                                "hybrid_score_pct": "Điểm tổng hợp (%)",
                                "fefo_note": "Ghi chú tồn / FEFO",
                            }
                        )
                        st.dataframe(
                            rec_disp.style.format(
                                {
                                    "Giá bán (VNĐ)": "{:,.0f}",
                                    "Biên LN (%)": "{:.1f}%",
                                    "Tồn khả dụng": "{:,.0f}",
                                    "Tương đồng (%)": "{:.1f}%",
                                    "Điểm tổng hợp (%)": "{:.1f}%",
                                }
                            ),
                            width="stretch",
                            hide_index=True,
                        )

                else:
                    pf1, pf2, pf3, pf4 = st.columns([1.2, 1.5, 1.1, 0.9])
                    with pf1:
                        sel_skin = st.selectbox("Loại da khách hàng", options=ml.SKIN_TYPE_OPTIONS, index=1)
                    with pf2:
                        concern = st.text_input(
                            "Vấn đề da / từ khóa quan tâm",
                            value="cấp ẩm phục hồi dịu nhẹ",
                            placeholder="Ví dụ: kiềm dầu, mờ thâm, mụn ẩn...",
                        )
                    with pf3:
                        max_budget = st.slider("Ngân sách tối đa (VNĐ)", 500_000, 4_500_000, 2_200_000, 100_000, format="%d ₫")
                    with pf4:
                        fefo_w_r = st.slider("Ưu tiên FEFO", 0.0, 0.5, 0.20, 0.05)

                    routine_df, ranked_df = ml.recommend_routine_by_profile(
                        catalog_ml,
                        vectorizer,
                        tfidf_matrix,
                        skin_type=sel_skin,
                        concern_query=concern,
                        max_budget=float(max_budget),
                        fefo_weight=fefo_w_r,
                    )

                    total_combo = float(routine_df["list_price"].sum()) if not routine_df.empty else 0.0
                    total_combo_margin = float(routine_df["unit_margin"].sum()) if not routine_df.empty else 0.0
                    combo_margin_pct = (total_combo_margin / total_combo * 100.0) if total_combo > 0 else 0.0

                    rk1, rk2, rk3 = st.columns(3)
                    with rk1:
                        st.markdown(kpi_card("Số bước Routine", f"{len(routine_df)} sản phẩm", f"Tối đa trong {fmt_short_vnd(max_budget)} ₫"), unsafe_allow_html=True)
                    with rk2:
                        st.markdown(kpi_card("Tổng giá trị Combo", f"{fmt_short_vnd(total_combo)} ₫", f"Còn dư: {fmt_short_vnd(max(0, max_budget - total_combo))} ₫"), unsafe_allow_html=True)
                    with rk3:
                        st.markdown(kpi_card("Lợi nhuận gộp Combo", f"{fmt_short_vnd(total_combo_margin)} ₫", f"Biên LN: {combo_margin_pct:.1f}%", "sub-good"), unsafe_allow_html=True)

                    st.write("")
                    section_title(f"Routine đề xuất cho {sel_skin}")
                    if not routine_df.empty:
                        r_disp = routine_df[
                            ["routine_step", "default_code", "name", "skin_types", "list_price", "available_qty", "hybrid_score_pct", "fefo_note"]
                        ].rename(
                            columns={
                                "routine_step": "Bước",
                                "default_code": "SKU",
                                "name": "Sản phẩm",
                                "skin_types": "Loại da",
                                "list_price": "Giá bán (VNĐ)",
                                "available_qty": "Tồn khả dụng",
                                "hybrid_score_pct": "Độ phù hợp (%)",
                                "fefo_note": "Ghi chú tồn / FEFO",
                            }
                        )
                        st.dataframe(
                            r_disp.style.format(
                                {
                                    "Giá bán (VNĐ)": "{:,.0f}",
                                    "Tồn khả dụng": "{:,.0f}",
                                    "Độ phù hợp (%)": "{:.1f}%",
                                }
                            ),
                            width="stretch",
                            hide_index=True,
                        )
                    else:
                        st.info("Ngân sách hiện tại chưa đủ cho bước nào; hãy tăng ngân sách.")

            else:
                fc1, fc2, fc3, fc4 = st.columns(4)
                with fc1:
                    lead_time = st.slider("Lead Time NCC (ngày)", 3, 21, 7, 1)
                with fc2:
                    service_level = st.selectbox("Mức độ phục vụ", options=[0.90, 0.95, 0.98, 0.99], index=1, format_func=lambda v: f"{int(v * 100)}%")
                with fc3:
                    review_cycle = st.slider("Chu kỳ nhập hàng (ngày)", 7, 45, 21, 1)
                with fc4:
                    growth_pct = st.slider("Kỳ vọng tăng trưởng / Sale (%)", -20, 100, 15, 5)

                reorder_df = _cached_reorder_plan(
                    catalog_ml,
                    sales_lines,
                    sales_orders,
                    lead_time_days=lead_time,
                    service_level=service_level,
                    review_cycle_days=review_cycle,
                    growth_pct=float(growth_pct),
                )

                need_order_cnt = int((reorder_df["suggested_order_qty"] > 0).sum()) if not reorder_df.empty else 0
                total_order_qty = int(reorder_df["suggested_order_qty"].sum()) if not reorder_df.empty else 0
                total_po_budget = float(reorder_df["est_po_cost"].sum()) if not reorder_df.empty else 0.0
                fefo_hold_cnt = int((reorder_df["status"] == "Ưu tiên xả lô cũ (FEFO)").sum()) if not reorder_df.empty else 0

                fk1, fk2, fk3, fk4 = st.columns(4)
                with fk1:
                    st.markdown(kpi_card("SKU đề xuất nhập", f"{need_order_cnt} / {len(reorder_df)} SKU", "Dựa trên ROP & Max"), unsafe_allow_html=True)
                with fk2:
                    st.markdown(kpi_card("Tổng SL đề xuất nhập", f"{total_order_qty:,} sp", f"Chu kỳ {review_cycle} ngày · LT {lead_time} ngày"), unsafe_allow_html=True)
                with fk3:
                    st.markdown(kpi_card("Ngân sách PO dự kiến", f"{fmt_short_vnd(total_po_budget)} ₫", "Tính theo giá vốn hiện tại"), unsafe_allow_html=True)
                with fk4:
                    st.markdown(kpi_card("SKU ưu tiên xả FEFO", f"{fefo_hold_cnt} SKU", "Hạn chế nhập thêm lô mới", "sub-warn" if fefo_hold_cnt > 0 else ""), unsafe_allow_html=True)

                st.write("")
                if not reorder_df.empty:
                    sku_options = reorder_df["product_id"].tolist()
                    sku_labels = {
                        int(r["product_id"]): f"[{r['sku']}] {r['name']} — {r['status']}"
                        for _, r in reorder_df.iterrows()
                    }
                    sel_fc_col1, sel_fc_col2 = st.columns([2.2, 1])
                    with sel_fc_col1:
                        sel_fc_pid = st.selectbox("Chọn SKU xem đường dự báo tồn kho 45 ngày", options=sku_options, format_func=lambda x: sku_labels[x])
                    with sel_fc_col2:
                        mega_boost = st.slider("Hệ số Mega Sale (ngày đôi / 15)", 1.0, 2.5, 1.35, 0.05)

                    sku_row = reorder_df[reorder_df["product_id"] == sel_fc_pid].iloc[0]
                    traj_df = ml.forecast_sku_trajectory(
                        sku_row,
                        horizon_days=45,
                        lead_time_days=lead_time,
                        mega_sale_boost=mega_boost,
                    )

                    section_title(f"Dự báo nhu cầu & tồn kho 45 ngày — {sku_row['sku']} (Ridge Regression)")
                    fig_tr = go.Figure()
                    fig_tr.add_trace(
                        go.Bar(
                            x=traj_df["date"],
                            y=traj_df["forecast_demand"],
                            name="Nhu cầu dự báo/ngày",
                            marker_color=SAGE_PALE,
                            yaxis="y2",
                        )
                    )
                    fig_tr.add_trace(
                        go.Scatter(
                            x=traj_df["date"],
                            y=traj_df["projected_stock"],
                            name="Tồn kho dự báo",
                            mode="lines",
                            line=dict(color=SAGE_DEEP, width=2.5),
                        )
                    )
                    fig_tr.add_trace(
                        go.Scatter(
                            x=traj_df["date"],
                            y=traj_df["rop"],
                            name=f"Điểm đặt hàng ROP ({int(sku_row['rop'])})",
                            mode="lines",
                            line=dict(color=TERRACOTTA, width=1.6, dash="dash"),
                        )
                    )
                    fig_tr.add_trace(
                        go.Scatter(
                            x=traj_df["date"],
                            y=traj_df["target_max"],
                            name=f"Tồn tối đa Max ({int(sku_row['target_max'])})",
                            mode="lines",
                            line=dict(color=SAND, width=1.4, dash="dot"),
                        )
                    )
                    fig_tr.update_layout(
                        yaxis=dict(title="Tồn kho (sp)", gridcolor=GRID, zerolinecolor=BORDER),
                        yaxis2=dict(title="Bán/ngày (sp)", overlaying="y", side="right", showgrid=False, rangemode="tozero"),
                    )
                    _render_chart(fig_tr, 360)

                    st.caption(
                        f"Cơ sở tốc độ bán của {sku_row['sku']}: {sku_row['data_basis']} "
                        f"({sku_row['daily_demand']:.2f} sp/ngày sau điều chỉnh tăng trưởng {growth_pct}%). "
                        f"Tồn khả dụng hiện tại đủ bán khoảng {sku_row['days_of_supply']} ngày."
                    )

                    h_left, h_right = st.columns([3, 1.2])
                    with h_left:
                        section_title("Kế hoạch đề xuất nhập hàng toàn danh mục")
                    with h_right:
                        rfq_bytes = ml.export_rfq_excel_bytes(reorder_df)
                        st.download_button(
                            label="Tải file đề xuất nhập hàng RFQ (.xlsx)",
                            data=rfq_bytes,
                            file_name="rungbeauty_rfq_proposal.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            width="stretch",
                        )

                    plan_disp = reorder_df[
                        [
                            "sku",
                            "name",
                            "status",
                            "available_qty",
                            "daily_demand",
                            "days_of_supply",
                            "rop",
                            "target_max",
                            "suggested_order_qty",
                            "est_po_cost",
                            "data_basis",
                        ]
                    ].rename(
                        columns={
                            "sku": "SKU",
                            "name": "Sản phẩm",
                            "status": "Trạng thái",
                            "available_qty": "Tồn khả dụng",
                            "daily_demand": "Bán/ngày",
                            "days_of_supply": "Ngày đủ bán",
                            "rop": "ROP",
                            "target_max": "Max",
                            "suggested_order_qty": "SL đề xuất nhập",
                            "est_po_cost": "Ngân sách (VNĐ)",
                            "data_basis": "Cơ sở tính",
                        }
                    )

                    def _highlight_plan(row):
                        stt = str(row.get("Trạng thái", ""))
                        if "Cần nhập gấp" in stt:
                            return ["background-color: #FEF2F2; color: #7F1D1D"] * len(row)
                        if "FEFO" in stt:
                            return ["background-color: #FFF7ED; color: #9A3412"] * len(row)
                        if "Theo dõi nhập" in stt:
                            return ["background-color: #FEFCE8; color: #854D0E"] * len(row)
                        return [""] * len(row)

                    st.dataframe(
                        plan_disp.style.apply(_highlight_plan, axis=1).format(
                            {
                                "Tồn khả dụng": "{:,.0f}",
                                "Bán/ngày": "{:.2f}",
                                "Ngày đủ bán": "{:.1f}",
                                "SL đề xuất nhập": "{:,.0f}",
                                "Ngân sách (VNĐ)": "{:,.0f}",
                            }
                        ),
                        width="stretch",
                        hide_index=True,
                    )

        _render_ml_section()
