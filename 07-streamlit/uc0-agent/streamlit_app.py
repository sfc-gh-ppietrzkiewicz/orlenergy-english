"""
UC0 — ORLEN Analyst — Cortex Agent
Agent AI do zapytań w języku naturalnym po danych ORLEN

Version : 2.0.0
Created : 2026-04-01
Updated : 2026-04-12
Deployed: ORLEN_DEMO.RFP.UC0_ORLEN_AGENT
Stage   : @ORLEN_DEMO.RFP.RFP_STAGE/uc0_orlen_agent/
Data    : All UC tables via Cortex Agent + RFP_KNOWLEDGE_BASE

Change log
----------
2026-04-01  v1.0  Initial release.
2026-04-12  v2.0  sidebar_manual + info_tip. Polish translations. Performance caching.
"""

import streamlit as st
import json
import _snowflake
from utils.orlen_theme import apply_theme, info_tip, sidebar_manual

_rerun = st.rerun if hasattr(st, "rerun") else st.experimental_rerun

# ── Page Configuration ─────────────────────────────────────────────────────
st.set_page_config(
    page_title="ORLEN Analyst — Asystent AI",
    page_icon="O",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── ORLEN Brand Theme ─────────────────────────────────────────────────────
apply_theme()

# ── Agent-specific CSS (extends shared theme) ─────────────────────────────
st.markdown("""
<style>
    .stChatMessage { border-radius: 12px; margin-bottom: 8px; }
    .orlen-header {
        background: linear-gradient(135deg, #E30613 0%, #B00010 100%);
        color: white;
        padding: 20px 24px;
        border-radius: 12px;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        gap: 16px;
    }
    .orlen-badge {
        background: rgba(255,255,255,0.15);
        border: 1px solid rgba(255,255,255,0.3);
        color: white;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }
    .tool-chip {
        display: inline-block;
        background: rgba(41,181,232,0.15);
        border: 1px solid rgba(41,181,232,0.3);
        color: #29B5E8;
        padding: 2px 8px;
        border-radius: 10px;
        font-size: 11px;
        margin: 2px;
    }
    .sql-block {
        background: #1E1E1E;
        color: #D4D4D4;
        padding: 12px;
        border-radius: 8px;
        font-family: 'Courier New', monospace;
        font-size: 12px;
        overflow-x: auto;
    }
    .citation-block {
        background: rgba(255,193,7,0.1);
        border-left: 3px solid #FFC107;
        padding: 8px 12px;
        border-radius: 0 8px 8px 0;
        font-size: 12px;
        margin-top: 8px;
    }
    .sample-q {
        cursor: pointer;
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 8px;
        padding: 8px 12px;
        margin: 4px 0;
        background: rgba(255,255,255,0.05);
        font-size: 13px;
        transition: background 0.2s;
    }
    .sample-q:hover { background: rgba(255,255,255,0.1); }
</style>
""", unsafe_allow_html=True)

# ── Snowflake Session ──────────────────────────────────────────────────────
@st.cache_resource
def get_session():
    """Get Snowpark session — works in both container and warehouse runtimes."""
    try:
        return st.connection("snowflake").session()
    except Exception:
        from snowflake.snowpark.context import get_active_session
        return get_active_session()

session = get_session()

AGENT_FQN = "ORLEN_DEMO.RFP.ORLEN_ANALYST"
AGENT_ENDPOINT = "/api/v2/databases/ORLEN_DEMO/schemas/RFP/agents/ORLEN_ANALYST:run"

# ── UC Navigation Links ────────────────────────────────────────────────────
UC_LINKS = {
    "UC1": ("Raport MODS", "UC1_MODS"),
    "UC2": ("Wolumen Hurtowy", "UC2_WHOLESALE"),
    "UC3": ("Przychody MSSF 15", "UC3_REVENUE"),
    "UC4": ("Różnice Kursowe FX", "UC4_FX"),
    "UC5": ("Raport Kosztów", "UC5_COSTS"),
    "UC6": ("Upstream EP", "UC6_UPSTREAM"),
    "UC7": ("Farma Wiatrowa", "UC7_WIND_FARM"),
    "UC8": ("C&P i Architektura", "UC8_RETAIL_HLD"),
    "UC9": ("Planowanie EV", "UC9_EV_PLANNING"),
    "UC10": ("Supply Chain", "UC10_SUPPLY_CHAIN"),
    "UC11": ("NIS2 Cybersecurity", "UC11_NIS2"),
    "UC12": ("CSIRE Monitor", "UC12_CSIRE"),
    "UC13": ("FinOps", "UC13_FINOPS"),
}

@st.cache_data(ttl=3600)
def get_base_url(_session):
    try:
        info = _session.sql(
            "SELECT LOWER(CURRENT_ORGANIZATION_NAME()) AS org, LOWER(CURRENT_ACCOUNT_NAME()) AS acct"
        ).to_pandas().iloc[0]
        return f"https://app.snowflake.com/{info['org']}/{info['acct']}/#/streamlit-apps/ORLEN_DEMO.RFP"
    except Exception:
        return None

BASE_URL = get_base_url(session)

# ── Session State ──────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

# ── Agent Call via REST API ────────────────────────────────────────────────
MAX_HISTORY_TURNS = 10


@st.cache_data(ttl=300)
def call_agent(user_text: str) -> dict:
    """Call ORLEN_ANALYST agent via REST API (_snowflake.send_snow_api_request).

    Returns a dict with keys: text, tool_names, sql_queries, citations, error.
    """
    # Build conversation history
    history = []
    for m in st.session_state.messages[-(MAX_HISTORY_TURNS * 2):]:
        history.append({
            "role": m["role"],
            "content": [{"type": "text", "text": m["content"]}]
        })
    history.append({
        "role": "user",
        "content": [{"type": "text", "text": user_text}]
    })

    payload = {"messages": history}

    result = {
        "text": "",
        "tool_names": [],
        "sql_queries": [],
        "citations": [],
        "charts": [],
        "error": None,
    }

    try:
        resp = _snowflake.send_snow_api_request(
            "POST", AGENT_ENDPOINT, {}, {}, payload, None, 300000
        )

        status = resp.get("status", 200) if isinstance(resp, dict) else 200
        content = resp.get("content", "") if isinstance(resp, dict) else str(resp)

        if status >= 400:
            result["error"] = f"API error (HTTP {status}): {content[:500]}"
            return result

        events = json.loads(content) if isinstance(content, str) else content
        if not isinstance(events, list):
            events = [events]

        for event in events:
            event_type = event.get("event", "")
            data = event.get("data", {})

            # Streaming text deltas
            if event_type == "response.text.delta":
                result["text"] += data.get("text", "")

            # Full text block — only use if no deltas were collected
            elif event_type == "response.text":
                text_obj = data.get("text", {})
                if isinstance(text_obj, dict):
                    full_text = text_obj.get("text", "")
                else:
                    full_text = str(text_obj)
                if full_text and not result["text"]:
                    result["text"] = full_text

            # Tool usage — capture tool name
            elif event_type == "response.tool_use":
                name = data.get("name", "")
                if name and name not in result["tool_names"]:
                    result["tool_names"].append(name)

            # Tool result — extract SQL and citations
            elif event_type == "response.tool_result":
                tr_content = data.get("content", [])
                if not isinstance(tr_content, list):
                    tr_content = [tr_content]
                for entry in tr_content:
                    if not isinstance(entry, dict):
                        continue
                    if entry.get("type") == "json":
                        j = entry.get("json", {})
                        sql_text = j.get("sql", "")
                        if sql_text:
                            result["sql_queries"].append(sql_text)
                        # data_to_chart returns chart spec inside json content
                        chart_s = j.get("chart_spec", "")
                        if chart_s:
                            result["charts"].append(chart_s)
                    title = entry.get("title", "")
                    url = entry.get("source_url", entry.get("url", ""))
                    if title:
                        result["citations"].append({"title": title, "url": url})

            # Non-streaming: full response block (fallback)
            # Only extract from this block if streaming events didn't already populate
            elif event_type == "response":
                content_list = data.get("content", [])
                for item in content_list:
                    itype = item.get("type", "")
                    if itype == "text":
                        if not result["text"]:
                            result["text"] = item.get("text", "")
                    elif itype == "chart":
                        cs = item.get("chart", {}).get("chart_spec", "")
                        if cs and not result["charts"]:
                            result["charts"].append(cs)
                    elif itype == "tool_use":
                        tu = item.get("tool_use", {})
                        tname = tu.get("name", "")
                        if tname and tname not in result["tool_names"]:
                            result["tool_names"].append(tname)
                    elif itype == "tool_result":
                        if result["sql_queries"] or result["charts"]:
                            # Already collected from streaming events — skip to avoid duplicates
                            continue
                        tr = item.get("tool_result", {})
                        tr_c = tr.get("content", [])
                        if not isinstance(tr_c, list):
                            tr_c = [tr_c]
                        for entry in tr_c:
                            if not isinstance(entry, dict):
                                continue
                            if entry.get("type") == "json":
                                j = entry.get("json", {})
                                sql_text = j.get("sql", "")
                                if sql_text:
                                    result["sql_queries"].append(sql_text)
                                chart_s = j.get("chart_spec", "")
                                if chart_s:
                                    result["charts"].append(chart_s)
                            title = entry.get("title", "")
                            url = entry.get("source_url", entry.get("url", ""))
                            if title:
                                result["citations"].append({"title": title, "url": url})

            # Chart event (SSE streaming)
            elif event_type == "response.chart":
                cs = data.get("chart_spec", "")
                if cs:
                    result["charts"].append(cs)

            # Error event
            elif event_type == "error":
                err = data.get("error", {})
                result["error"] = err.get("message", str(data))

    except Exception as e:
        result["error"] = f"Wyjątek: {e}"

    return result


# ── Header ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="orlen-header">
  <div style="font-size:36px;color:#E30613;font-weight:bold;">O</div>
  <div style="flex:1">
    <div style="font-size:22px; font-weight:700; letter-spacing:-0.5px">ORLEN Analyst</div>
    <div style="font-size:13px; opacity:0.85; margin-top:2px">Polskojęzyczny asystent analityczny Grupy ORLEN</div>
  </div>
  <div>
    <span class="orlen-badge">Agent Cortex</span>&nbsp;
    <span class="orlen-badge">claude-sonnet-4-6</span>&nbsp;
    <span class="orlen-badge">UC1-UC13</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Sidebar ────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### Nawigacja ORLEN")

    # UC app links
    st.markdown("**Aplikacje:**")
    for uc_id, (uc_name, uc_app) in UC_LINKS.items():
        if BASE_URL:
            url = f"{BASE_URL}.{uc_app}/view"
            st.markdown(f"[{uc_id} – {uc_name}]({url})", unsafe_allow_html=True)
        else:
            st.markdown(f"**{uc_id}** – {uc_name}")

    st.divider()

    st.markdown("**Briefing dla zarządu:**")
    exec_questions = [
        "Jestem CFO, jakie ryzyka widzisz dzisiaj? Opowiedz mi o najważniejszych KPI z ostatniego dnia.",
        "Jestem CIO, jak dziś wygląda moja infrastruktura? Podaj koszty i ew. obszary do analizy.",
    ]
    for q in exec_questions:
        if st.button(q, key=f"eq_{q[:20]}", use_container_width=True):
            st.session_state["pending_question"] = q

    st.markdown("**Przykładowe pytania:**")
    sample_questions = [
        "Jaki był wolumen sprzedaży oleju napędowego w 2024?",
        "Ile wynosiły przychody hurtowe wg segmentu klienta?",
        "Jakie są różnice kursowe na EUR w ostatnim kwartale?",
        "Jaki jest łączny budżet vs realizacja kosztów?",
        "Jaka była produkcja EP Czech w tonach boe?",
        "Jaka jest dyspozycyjność farmy Kobylnica?",
        "Porównaj EBITDA upstream dla złóż ropy i gazu.",
        "Jakie są aktualne ceny energii PSE?",
        "Jaki jest status compliance NIS2 dla ORLEN?",
        "Jakie są KPI kompletności danych CSIRE?",
        "Jaki jest koszt Cortex AI w ostatnim miesiącu?",
    ]
    for q in sample_questions:
        if st.button(q, key=f"sq_{q[:20]}", use_container_width=True):
            st.session_state["pending_question"] = q

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Wyczyść", use_container_width=True):
            st.session_state.messages = []
            _rerun()
    with col2:
        if st.button("ℹ️ O agencie", use_container_width=True):
            st.session_state["show_info"] = not st.session_state.get("show_info", False)

    if st.session_state.get("show_info", False):
        st.info(
            "**ORLEN Analyst** to agentowy system AI oparty na Snowflake Cortex.\n\n"
            "**Narzędzia:**\n"
            "- UC1 — raport MODS (IEA)\n"
            "- UC2 — sprzedaż hurtowa\n"
            "- UC3 — przychody MSSF 15\n"
            "- UC4 — różnice kursowe FX\n"
            "- UC5 — koszty operacyjne\n"
            "- UC6 — upstream EP\n"
            "- UC7 — farma wiatrowa\n"
            "- UC8 — C&P i architektura\n"
            "- UC9 — planowanie EV\n"
            "- UC10 — supply chain\n"
            "- UC11 — NIS2 cybersecurity\n"
            "- UC12 — CSIRE monitor energii\n"
            "- UC13 — FinOps\n"
            "- Baza wiedzy ORLEN\n"
            "- Wyszukiwarka internetowa\n\n"
            f"Model: claude-sonnet-4-6\n"
            f"Budżet: 600s / 128k tokenów\n"
            f"Agent: `{AGENT_FQN}`"
        )

    sidebar_manual([
        {"heading": "Cel dashboardu",
         "body": "<p>Polskojęzyczny asystent AI z dostępem do wszystkich zbiorów danych ORLEN. "
                 "Odpowiada na pytania dotyczące sprzedaży, kosztów, upstream, energetyki i rynku.</p>"},
        {"heading": "Możliwości",
         "body": "<ul>"
                 "<li><b>RAG</b> — przeszukiwanie bazy wiedzy ORLEN (dokumenty, procedury)</li>"
                 "<li><b>SQL</b> — bezpośrednie zapytania do tabel UC1–UC13</li>"
                 "<li><b>Web</b> — wyszukiwanie aktualnych informacji w internecie</li>"
                 "<li><b>Polski NLP</b> — pełna obsługa języka polskiego</li>"
                 "</ul>"},
        {"heading": "Jak korzystać",
         "body": "<p>Wpisz pytanie w języku polskim w polu czatu. Agent automatycznie wybierze "
                 "odpowiednie źródło danych i wygeneruje odpowiedź z kontekstem.</p>"},
        {"heading": "Przykładowe pytania",
         "body": "<ul>"
                 "<li>Jaka była sprzedaż hurtowa w Q4 2024?</li>"
                 "<li>Pokaż trend kosztów upstream za ostatni rok</li>"
                 "<li>Jakie są prognozy wiatru dla farmy Kobylnica?</li>"
                 "</ul>"},
        {"heading": "Ograniczenia",
         "body": "<ul>"
                 "<li>Dane testowe — nie używać do decyzji produkcyjnych</li>"
                 "<li>Model llama3.1-70b — możliwe halucynacje</li>"
                 "<li>Brak dostępu do systemów zewnętrznych (SAP, AVEVA)</li>"
                 "</ul>"},
    ])

# ── Detect available chat widgets ─────────────────────────────────────────
_HAS_CHAT_INPUT = hasattr(st, "chat_input")
_HAS_CHAT_MESSAGE = hasattr(st, "chat_message")


def _render_message(role, content, *, tools=None, sql_queries=None, citations=None, charts=None):
    """Render a single message, using chat_message if available, else markdown."""
    avatar = "O" if role == "assistant" else "U"
    if _HAS_CHAT_MESSAGE:
        ctx = st.chat_message(role, avatar=avatar)
    else:
        label = "**ORLEN Analyst:**" if role == "assistant" else "**Ty:**"
        ctx = st.container()
        ctx.markdown(label)

    with ctx:
        st.markdown(content)

        if charts:
            for cs in charts:
                try:
                    spec = json.loads(cs) if isinstance(cs, str) else cs
                    st.vega_lite_chart(spec, use_container_width=True)
                except Exception:
                    pass

        if tools:
            chips = "".join(f'<span class="tool-chip">{t}</span>' for t in tools)
            st.markdown(f'<div style="margin-top:6px">{chips}</div>', unsafe_allow_html=True)

        if sql_queries:
            for sq in sql_queries:
                with st.expander("Wygenerowane zapytanie SQL", expanded=False):
                    st.code(sq, language="sql")

        if citations:
            with st.expander("Źródła", expanded=False):
                for cit in citations:
                    if cit.get("url") and cit["url"] != "internal":
                        st.markdown(f"- [{cit['title']}]({cit['url']})")
                    else:
                        st.markdown(f"- {cit['title']}")


# ── Main Chat Area ──────────────────────────────────────────────────────────
# Display conversation history
for msg in st.session_state.messages:
    _render_message(
        msg["role"], msg["content"],
        tools=msg.get("tools"),
        sql_queries=msg.get("sql_queries"),
        citations=msg.get("citations"),
        charts=msg.get("charts"),
    )


# ── Handle sample question click ───────────────────────────────────────────
pending = st.session_state.pop("pending_question", None)

# ── Chat Input (compatible with all SiS runtimes) ─────────────────────────
if _HAS_CHAT_INPUT:
    user_input = st.chat_input(
        "Zapytaj o dane ORLEN po polsku...",
        key="chat_input",
    )
else:
    with st.form("chat_form", clear_on_submit=True):
        _cols = st.columns([6, 1])
        with _cols[0]:
            user_input = st.text_input(
                "Pytanie",
                placeholder="Zapytaj o dane ORLEN po polsku...",
                label_visibility="collapsed",
                key="chat_input",
            )
        with _cols[1]:
            _submitted = st.form_submit_button("Wyślij", use_container_width=True)
        if not _submitted:
            user_input = None

# Either user typed or clicked sample question
query = user_input or pending

# Guard: skip if this query was already asked recently
# (prevents duplicate runs when rerun doesn't clear widget value)
if query:
    _recent = st.session_state.messages[-2:] if len(st.session_state.messages) >= 2 else st.session_state.messages
    already_asked = any(
        m["role"] == "user" and m["content"] == query
        for m in _recent
    )
    if already_asked:
        query = None

if query:
    # Append user message to history and render it inline
    st.session_state.messages.append({"role": "user", "content": query})
    _render_message("user", query)

    # Call agent
    with st.spinner("Analizuję dane ORLEN..."):
        response = call_agent(query)

    answer_text = response["text"]
    tool_names = response["tool_names"]
    citations = response["citations"]
    sql_queries = response["sql_queries"]
    charts = response["charts"]
    error = response["error"]

    if error and not answer_text:
        answer_text = f"Błąd agenta: {error}"

    if not answer_text:
        answer_text = "_Nie udało się uzyskać odpowiedzi od agenta. Spróbuj ponownie._"

    # Append assistant response to history and render inline
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer_text,
        "tools": tool_names,
        "sql_queries": sql_queries,
        "citations": citations,
        "charts": charts,
    })
    _render_message(
        "assistant", answer_text,
        tools=tool_names, sql_queries=sql_queries,
        citations=citations, charts=charts,
    )
