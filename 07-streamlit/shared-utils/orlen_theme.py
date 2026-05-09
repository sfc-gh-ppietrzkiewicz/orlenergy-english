"""ORLEN brand theme — shared across all RFP demo apps."""

from .orlen_logo import ORLEN_LOGO_B64  # noqa: F401 (re-export)

# ── Colors ──────────────────────────────────────────────────────────────────
ORLEN_RED   = "#E30613"
DARK_RED    = "#8b0000"
MID_RED     = "#c41e1e"
BG_DARK     = "#0e1117"
ACCENT_BLUE = "#29B5E8"
TEXT_GREY   = "#888888"

# Plotly color sequence (first = ORLEN red, then supporting palette)
PLOTLY_COLORS = [
    "#E30613", "#c41e1e", "#FF6B6B", "#29B5E8", "#71D3DC",
    "#F5A623", "#7ED321", "#9B59B6", "#2ECC71", "#3498DB",
]

# ── CSS ──────────────────────────────────────────────────────────────────────
CSS = """
<style>
  /* --- Metric cards --- */
  .metric-card {
    background: linear-gradient(135deg, #8b0000 0%, #c41e1e 100%);
    border-radius: 10px; padding: 16px 20px; margin: 4px 0;
    color: white; text-align: center;
  }
  .metric-card .value { font-size: 26px; font-weight: bold; line-height: 1.2; }
  .metric-card .label { font-size: 11px; opacity: 0.85; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 4px; }
  .metric-card .delta { font-size: 12px; margin-top: 4px; opacity: 0.9; }
  .metric-card .delta.pos { color: #90EE90; }
  .metric-card .delta.neg { color: #FFB6B6; }

  /* --- Sidebar --- */
  div[data-testid="stSidebar"] { background: #0e1117; }
  /* Force all sidebar text to white — SiS may override bg to light */
  div[data-testid="stSidebar"] * {
    color: #ffffff !important;
  }
  div[data-testid="stSidebar"] a { color: #71D3DC !important; text-decoration: none; }
  div[data-testid="stSidebar"] a:hover { color: #29B5E8 !important; text-decoration: underline; }
  .orlen-logo-container { text-align: center; padding: 8px 0 4px 0; }
  .orlen-logo-container img { max-width: 100px; }
  .orlen-divider {
    height: 3px; background: linear-gradient(90deg, #E30613 0%, #8b0000 100%);
    border: none; margin: 6px 0 14px 0; border-radius: 2px;
  }
  .sidebar-kpi { font-size: 13px; padding: 3px 0; color: #ccc; }
  .sidebar-kpi b { color: #E30613 !important; }

  /* --- App header bar --- */
  .orlen-header {
    background: linear-gradient(90deg, #E30613 0%, #8b0000 100%);
    padding: 10px 20px; border-radius: 8px; margin-bottom: 12px;
    color: white; font-weight: bold; font-size: 18px; letter-spacing: 0.5px;
  }
  .orlen-subheader { font-size: 13px; opacity: 0.75; font-weight: normal; }

  /* --- Section labels --- */
  .section-title {
    font-size: 13px; font-weight: 600; color: #E30613;
    text-transform: uppercase; letter-spacing: 1px; margin: 18px 0 6px 0;
    border-bottom: 1px solid #333; padding-bottom: 4px;
  }

  /* --- Status badges --- */
  .badge-green { background:#1e4d2b; color:#90EE90; border-radius:4px; padding:2px 8px; font-size:11px; }
  .badge-red   { background:#4d1e1e; color:#FFB6B6; border-radius:4px; padding:2px 8px; font-size:11px; }
  .badge-amber { background:#4d3d1e; color:#FFD700; border-radius:4px; padding:2px 8px; font-size:11px; }

  /* --- Inline info tips (ℹ️ below section titles) --- */
  .info-tip {
    font-size: 11px; color: #999; line-height: 1.4;
    border-left: 2px solid #E30613; padding: 3px 0 3px 10px;
    margin: -2px 0 10px 0;
  }

  /* --- Sidebar manual panel --- */
  .manual-section { margin-bottom: 10px; }
  .manual-section h4 {
    font-size: 12px; color: #E30613 !important; margin: 0 0 3px 0;
    text-transform: uppercase; letter-spacing: 0.5px;
  }
  .manual-section p, .manual-section li, .manual-section span,
  .manual-section div.manual-body, .manual-section div.manual-body * {
    font-size: 11px; color: #ffffff !important; margin: 2px 0; line-height: 1.4;
  }
  .manual-section b { color: #E30613 !important; }
  .manual-section ul { padding-left: 14px; margin: 2px 0; }
  /* Expander header text in sidebar */
  div[data-testid="stSidebar"] [data-testid="stExpander"] summary span {
    color: #ffffff !important;
  }

  /* --- General --- */
  .stApp header { background: rgba(0,0,0,0); }
  div[data-testid="stDeckGlJsonChart"] iframe { height: 70vh !important; }
</style>
"""


def apply_theme():
    """Inject ORLEN CSS into current Streamlit page."""
    import streamlit as st
    st.markdown(CSS, unsafe_allow_html=True)


def render_sidebar_logo():
    """Render ORLEN logo + red divider in sidebar."""
    import streamlit as st
    st.markdown(
        f'<div class="orlen-logo-container">'
        f'<img src="data:image/png;base64,{ORLEN_LOGO_B64}" alt="ORLEN">'
        f'</div><hr class="orlen-divider">',
        unsafe_allow_html=True,
    )


def page_header(title: str, subtitle: str = ""):
    """Render branded page title bar."""
    import streamlit as st
    sub = f'<span class="orlen-subheader"> — {subtitle}</span>' if subtitle else ""
    st.markdown(
        f'<div class="orlen-header">ORLEN Data Platform &nbsp;|&nbsp; {title}{sub}</div>',
        unsafe_allow_html=True,
    )


def metric_card(label: str, value: str, delta: str = "", delta_positive: bool = True) -> str:
    """Return HTML for a single KPI metric card."""
    if delta:
        cls = "pos" if delta_positive else "neg"
        delta_html = f'<div class="delta {cls}">{delta}</div>'
    else:
        delta_html = ""
    return (
        f'<div class="metric-card">'
        f'<div class="label">{label}</div>'
        f'<div class="value">{value}</div>'
        f'{delta_html}'
        f'</div>'
    )


def metric_row(cards: list[dict]) -> None:
    """Render a row of metric cards. Each dict: {label, value, delta?, positive?}"""
    import streamlit as st
    cols = st.columns(len(cards))
    for col, c in zip(cols, cards):
        with col:
            st.markdown(
                metric_card(
                    c["label"], c["value"],
                    c.get("delta", ""),
                    c.get("positive", True),
                ),
                unsafe_allow_html=True,
            )


def section(title: str):
    """Render a section title label."""
    import streamlit as st
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)


def info_tip(text: str):
    """Render a small ℹ️ info note below a section title."""
    import streamlit as st
    st.markdown(f'<div class="info-tip">ℹ️ {text}</div>', unsafe_allow_html=True)


def sidebar_manual(sections):
    """Render a Quick Manual inside a sidebar expander.

    Accepts list of dicts {"heading": ..., "body": ...} OR tuples (heading, body).
    Uses inline styles to guarantee white text regardless of SiS theme.
    """
    import streamlit as st
    with st.expander("📖 Instrukcja dashboardu"):
        for s in sections:
            if isinstance(s, (list, tuple)):
                heading, body = s[0], s[1]
            else:
                heading, body = s["heading"], s["body"]
            st.markdown(
                f'<div style="margin-bottom:10px;">'
                f'<h4 style="font-size:12px;color:#E30613;margin:0 0 3px 0;'
                f'text-transform:uppercase;letter-spacing:0.5px;">{heading}</h4>'
                f'<div style="font-size:11px;color:#ffffff;margin:2px 0;line-height:1.4;">{body}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
