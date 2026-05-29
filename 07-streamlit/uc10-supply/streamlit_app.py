"""UC10 - Supply Chain Resilience
Diversification of raw material supplies - risk analysis Middle East,
alternative suppliers, Snowflake Marketplace intelligence.
Stakeholder: Chief Supply Chain Officer · Supply Chain Management."""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from snowflake.snowpark.context import get_active_session
from utils.orlen_theme import (
    apply_theme, render_sidebar_logo, page_header, ORLEN_LOGO_B64,
    ORLEN_RED, DARK_RED, ACCENT_BLUE, PLOTLY_COLORS,
    info_tip, sidebar_manual,
)

st.set_page_config(
    page_title="UC10 — Odporność łańcucha dostaw | ORLEN",
    page_icon="\U0001f6e2\ufe0f",
    layout="wide",
)
apply_theme()
session = get_active_session()

# ── Additional CSS ───────────────────────────────────────────────────────────
st.markdown("""
<style>
  .risk-critical { background:#4d1e1e; color:#FF6B6B; border-radius:4px; padding:2px 10px; font-size:12px; font-weight:700; }
  .risk-high     { background:#4d3d1e; color:#FFD700; border-radius:4px; padding:2px 10px; font-size:12px; font-weight:700; }
  .risk-medium   { background:#1e3d4d; color:#71D3DC; border-radius:4px; padding:2px 10px; font-size:12px; font-weight:700; }
  .risk-low      { background:#1e4d2b; color:#90EE90; border-radius:4px; padding:2px 10px; font-size:12px; font-weight:700; }
  .mp-badge-yes  { background:#1e4d2b; color:#90EE90; border-radius:4px; padding:2px 8px; font-size:11px; }
  .mp-badge-no   { background:#4d1e1e; color:#FFB6B6; border-radius:4px; padding:2px 8px; font-size:11px; }
  .narrative-box {
    background: #1A1A1A; border-left: 3px solid #E30613;
    padding: 11px 16px; border-radius: 4px; color: #DDDDDD;
    font-size: 0.9rem; line-height: 1.55; margin: 6px 0 14px;
  }
  .narrative-box strong { color: #FF4455; }
</style>
""", unsafe_allow_html=True)

def narrative(html):
    st.markdown(f'<div class="narrative-box">{html}</div>', unsafe_allow_html=True)

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    render_sidebar_logo()
    st.markdown("### Odporność łańcucha dostaw")
    st.caption("Dywersyfikacja dostaw — Bliski Wschód")
    st.markdown("---")

    commodities = session.sql(
        "SELECT DISTINCT COMMODITY FROM ("
        "  SELECT COMMODITY FROM ORLEN_ENGLISH_DEMO.RFP.UC10_SHIPPING_ROUTES"
        "  UNION"
        "  SELECT COMMODITY FROM ORLEN_ENGLISH_DEMO.RFP.UC10_SUPPLY_DISRUPTIONS"
        ") ORDER BY 1"
    ).to_pandas()["COMMODITY"].tolist()
    sel_commodity = st.multiselect("Raw material", commodities, default=commodities)

    severity_opts = ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
    sel_severity = st.multiselect("Min. istotność", severity_opts, default=["CRITICAL", "HIGH"])

    st.markdown("---")
    st.markdown(
        "<div class='sidebar-kpi'>Źródła: <b>IEA MODS · Kpler · ICIS</b></div>"
        "<div class='sidebar-kpi'>Region ryzyka: <b>Bliski Wschód</b></div>"
        "<div class='sidebar-kpi'>Platforma: <b>Snowflake Marketplace</b></div>",
        unsafe_allow_html=True,
    )
    st.markdown("---")

    sidebar_manual([
        {"heading": "Target dashboardu",
         "body": "<p>Analysis of the diversification of the ORLEN Group's raw material supply chain."
                 "Answers: <b>what is the risk of supplier and route concentration?</b></p>"},
        {"heading": "Metryki (KPI)",
         "body": "<ul>"
                 "<li><b>Indeks dywersyfikacji</b> — HHI dostawców (im niższy, tym lepiej)</li>"
                 "<li><b>Dostawcy alternatywni</b> — liczba kwalifikowanych zamienników</li>"
                 "<li><b>Ryzyko geopolityczne</b> — scoring regionów dostawczych</li>"
                 "<li><b>Lead time</b> — średni czas dostawy wg trasy</li>"
                 "</ul>"},
        {"heading": "How to read charts",
         "body": "<ul>"
                 "<li><b>Map dostawców</b> — geolokalizacja źródeł raw materials</li>"
                 "<li><b>Risk heatmap</b> — macierz ryzyko vs wpływ wg regionu</li>"
                 "<li><b>Alternatywy</b> — porównanie dostawców zamiennych</li>"
                 "</ul>"},
        {"heading": "Filtry",
         "body": "<p>Wybierz <b>surowiec</b>, <b>region</b> i <b>spriceriusz ryzyka</b>.</p>"},
        {"heading": "Decyzje biznesowe",
         "body": "<ul>"
                 "<li>Plan dywersyfikacji dostawców (cel: HHI < 2500)</li>"
                 "<li>Spriceriusze disruption (Bliski Wschód, Morze Czerwone)</li>"
                 "<li>Kwalifikacja alternatywnych dostawców z Marketplace</li>"
                 "</ul>"},
    ])

    st.link_button(
        "\u2190 Powrot do Hub",
        url="https://app.snowflake.com/sfseeurope/me_demo_603/#/streamlit-apps/ORLEN_ENGLISH_DEMO.RFP.LANDING",
        use_container_width=True,
    )

# ── Header ─────────────────────────────────────────────────────────────────────
col_logo, col_title = st.columns([1, 8])
with col_logo:
    st.markdown(
        f'<img src="date:image/png;base64,{ORLEN_LOGO_B64}" style="max-width:80px; margin-top:4px;">',
        unsafe_allow_html=True,
    )
with col_title:
    st.markdown("""
<div style="background: linear-gradient(120deg, #1A1A1A 0%, #2C0004 100%);
     border-left: 5px solid #E30613; padding: 14px 26px; border-radius: 6px; margin-bottom: 22px;">
  <h2 style="color: #FFFFFF; margin: 0; font-size: 1.25rem;">\U0001f6e2\ufe0f Odporność łańcucha dostaw — Monitor zakłóceń Bliski Wschód</h2>
  <p style="color: #AAAAAA; margin: 5px 0 0; font-size: 0.80rem;">
    Diversification of raw material supplies &nbsp;\u00b7&nbsp; Geopolitical risk analysis
    &nbsp;\u00b7&nbsp; Wywiad rynkowy Snowflake Marketplace</p>
</div>
""", unsafe_allow_html=True)

# Stakeholder badge
st.markdown(
    "<div style='background:#1a1a1a;border:1px solid #333;border-left:4px solid #E30613;"
    "border-radius:0 8px 8px 0;padding:8px 18px;display:inline-block;margin-bottom:20px;'>"
    "<span style='color:#888;font-size:11px;text-transform:uppercase;letter-spacing:1px;'>Key stakeholder</span><br>"
    "<span style='color:#888;font-size:12px;'>Supply Chain Director · Dywersyfikacja i bezpieczeństwo dostaw</span>"
    "</div>",
    unsafe_allow_html=True,
)

# ── Cached Date Loaders ───────────────────────────────────────────────────────
@st.cache_date(ttl=300)
def load_disruptions():
    return session.sql("SELECT * FROM ORLEN_ENGLISH_DEMO.RFP.UC10_SUPPLY_DISRUPTIONS ORDER BY EVENT_DATE DESC").to_pandas()

@st.cache_date(ttl=300)
def load_routes():
    return session.sql("SELECT * FROM ORLEN_ENGLISH_DEMO.RFP.UC10_SHIPPING_ROUTES").to_pandas()

@st.cache_date(ttl=300)
def load_suppliers():
    return session.sql("SELECT * FROM ORLEN_ENGLISH_DEMO.RFP.UC10_ALTERNATIVE_SUPPLIERS ORDER BY COMMODITY, DIVERSIFICATION_PRIORITY DESC").to_pandas()

@st.cache_date(ttl=300)
def load_marketplace():
    return session.sql("SELECT * FROM ORLEN_ENGLISH_DEMO.RFP.UC10_MARKETPLACE_CATALOG ORDER BY PRIORITY DESC").to_pandas()

@st.cache_date(ttl=300)
def load_mods_me():
    return session.sql("""
        SELECT * FROM ORLEN_ENGLISH_DEMO.RFP.UC1_MODS
        WHERE REGION = 'Middle East'
        ORDER BY REPORT_DATE, COUNTRY
    """).to_pandas()

@st.cache_date(ttl=300)
def load_mods_importers():
    return session.sql("""
        SELECT * FROM ORLEN_ENGLISH_DEMO.RFP.UC1_MODS
        WHERE COUNTRY IN ('China','India','Japan','Poland','Germany')
        ORDER BY REPORT_DATE, COUNTRY
    """).to_pandas()


disruptions_df = load_disruptions()
routes_df = load_routes()
suppliers_df = load_suppliers()
marketplace_df = load_marketplace()
mods_me_df = load_mods_me()
mods_importers_df = load_mods_importers()

# ── Tabs ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "\u26a0\ufe0f  Command center",
    "\U0001f4ca  Ryzyko dostaw",
    "\U0001f504  Alternatywni dostawcy",
    "\U0001f6d2  Wywiad rynkowy Marketplace",
])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — COMMAND CENTRE
# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    sev_filter = sel_severity if sel_severity else severity_opts
    active = disruptions_df[
        (disruptions_df["STATUS"].isin(["ONGOING", "MONITORING"])) &
        (disruptions_df["SEVERITY"].isin(sev_filter))
    ]
    if sel_commodity:
        active = active[active["COMMODITY"].isin(sel_commodity)]

    total_impact = active["SUPPLY_IMPACT_KBPD"].sum()
    critical_count = len(active[active["SEVERITY"] == "CRITICAL"])
    ongoing_count = len(active[active["STATUS"] == "ONGOING"])
    monitoring_count = len(active[active["STATUS"] == "MONITORING"])
    routes_at_risk = routes_df[routes_df["RISK_LEVEL"].isin(["CRITICAL", "HIGH"])]
    alt_routes = routes_df[routes_df["IS_ALTERNATIVE"] == True]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Zagrożone dostawy", f"{total_impact:,.0f} tys. b/d",
                  delta=f"{critical_count} critical events", delta_color="inverse")
    with c2:
        st.metric("Active interference", str(len(active)),
                  delta=f"{ongoing_count} ongoing · {monitoring_count} monitored", delta_color="inverse")
    with c3:
        st.metric("Routes at risk", str(len(routes_at_risk)),
                  delta=f"of {len(routes_df)} routes in total")
    with c4:
        st.metric("Trasy alternatywne", str(len(alt_routes)),
                  delta="Bypassing bottlenecks", delta_color="normal")

    st.divider()

    # Dynamic narrative from current active disruptions
    def build_narrative(df):
        critical_events = df[df["SEVERITY"] == "CRITICAL"].sort_values("SUPPLY_IMPACT_KBPD", ascending=False)
        high_events = df[df["SEVERITY"] == "HIGH"].sort_values("SUPPLY_IMPACT_KBPD", ascending=False)
        total = df["SUPPLY_IMPACT_KBPD"].sum()
        n_critical = len(critical_events)
        n_high = len(high_events)

        lines = []
        lines.append(
            f"<strong>Sytuacja:</strong> Aktywnych <strong>{len(df)}</strong> zakłóceń "
            f"({n_critical} krytycznych, {n_high} wysokich) · "
            f"łączne zagrożenie: <strong>{total:,.0f} tys. b/d</strong>"
        )

        # Top 3 CRITICAL
        top = critical_events.head(3)
        if not top.empty:
            lines.append("<strong>Najpoważniejsze zdarzenia:</strong>")
            items = []
            for _, r in top.iterrows():
                name = r["EVENT_NAME"].replace("GDELT: ", "")
                items.append(
                    f"<li><strong>{name}</strong><br>"
                    f"<span style='color:#999;font-size:0.82em;'>{r['COMMODITY']} · {r['SUPPLY_IMPACT_KBPD']:,.0f} tys. b/d</span></li>"
                )
            lines.append("<ul style='margin:4px 0 8px 16px;padding:0;'>" + "".join(items) + "</ul>")

        # Most affected commodity
        by_comm = df.groupby("COMMODITY")["SUPPLY_IMPACT_KBPD"].sum().sort_values(ascending=False)
        if not by_comm.empty:
            top_comm = by_comm.index[0]
            top_val = by_comm.iloc[0]
            lines.append(f"<strong>The most endangered raw material:</strong> {top_comm} ({top_val:,.0f} thousand b/d)")

        # Latest event
        latest = df.sort_values("EVENT_DATE", ascending=False).iloc[0]
        latest_name = latest["EVENT_NAME"].replace("GDELT: ", "")
        lines.append(f"<strong>Ostatnie zdarzenie</strong> ({latest['EVENT_DATE']}): {latest_name}")

        return "<br>".join(lines)

    if not active.empty:
        narrative(build_narrative(active))
    else:
        narrative("<strong>Sytuacja:</strong> Brak aktywnych zakłóceń w łańcuchu dostaw dla wybranych filtrów.")

    info_tip("Metryki na górze pokazują skalę ryzyka — zdarzenia CRITICAL wymagają natychmiastowej reakcji.")

    col_l, col_r = st.columns(2)
    with col_l:
        with st.container(border=True):
            st.markdown("**Active interference**")
            if not active.empty:
                display_cols = ["EVENT_DATE", "EVENT_NAME", "COMMODITY", "SEVERITY", "SUPPLY_IMPACT_KBPD", "STATUS"]
                st.dateframe(active[display_cols], hide_index=True, use_container_width=True, height=300)
            else:
                st.info("No active interference for selected filters.")

    with col_r:
        with st.container(border=True):
            st.markdown("**Impact on deliveries by raw material**")
            if not active.empty:
                impact_by_commodity = active.groupby("COMMODITY")["SUPPLY_IMPACT_KBPD"].sum().reset_index()
                impact_by_commodity = impact_by_commodity.sort_values("SUPPLY_IMPACT_KBPD", ascending=True)
                fig = px.bar(
                    impact_by_commodity, x="SUPPLY_IMPACT_KBPD", y="COMMODITY",
                    orientation="h", color_discrete_sequence=["#E30613"],
                    labels={"SUPPLY_IMPACT_KBPD": "Supplies at risk (thousand b/d)", "COMMODITY": ""},
                )
                fig.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                    font_color="#ccc", height=300, margin=dict(l=0, r=10, t=10, b=0),
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data o wpływie dla wybranych filtrów.")

    st.divider()
    with st.container(border=True):
        st.markdown("**Trasy transportowe — przegląd ryzyka**")
        route_display = routes_df[["ROUTE_NAME", "ORIGIN_COUNTRY", "COMMODITY", "TRANSIT_DAYS",
                                    "ANNUAL_VOLUME_KBPD", "RISK_LEVEL", "CHOKEPOINT", "IS_ALTERNATIVE"]].copy()
        route_display["TYPE"] = route_display["IS_ALTERNATIVE"].map({True: "\U0001f7e2 Alternatywna", False: "\U0001f534 Bieżąca"})
        route_display = route_display.drop(columns=["IS_ALTERNATIVE"])
        if sel_commodity:
            route_display = route_display[route_display["COMMODITY"].isin(sel_commodity)]
        st.dateframe(route_display.sort_values(["RISK_LEVEL", "TRANSIT_DAYS"]),
                     hide_index=True, use_container_width=True, height=400)


# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — SUPPLY RISK ANALYSIS (IEA MODS DATA)
# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown("**Dependency on supplies from the Middle East - IEA MODS date**")
    narrative(
        "Data IEA Monthly Oil Date Service (juz zintegrowane w UC1) pozwalaja na monitoring "
        "zaleznosci ORLEN od dostawcow z Bliskiego Wschodu. Ponizej analiza podazy producentow Bliskiego Wschodu, "
        "eksportu netto regionu oraz demandu glownych odbiorcow surowcow z Bliskiego Wschodu "
        "(Chiny, Indie, Japonia, Polska, Niemcy)."
    )
    info_tip("Compare Middle East supply vs buyer demand - shows whether the region meets the demand of key importers.")

    # Filter to key producers only — Crude Oil (jedyna accessna grupa dla BW)
    key_producers = ["Saudi Arabia", "Iraq", "United Arab Emirates", "Iran", "Kuwait"]
    me_producers = mods_me_df[
        (mods_me_df["COUNTRY"].isin(key_producers)) &
        (mods_me_df["PRODUCT_GROUP"] == "Crude Oil")
    ].copy()

    # Filter importers — Crude Oil
    key_importers = ["China", "India", "Japan", "Poland", "Germany"]
    imp_date = mods_importers_df[
        (mods_importers_df["COUNTRY"].isin(key_importers)) &
        (mods_importers_df["PRODUCT_GROUP"] == "Crude Oil")
    ].copy()

    IMPORTER_LABELS = {"China": "Chiny", "India": "Indie", "Japan": "Japonia", "Poland": "Polska", "Germany": "Niemcy"}
    imp_date["KRAJ"] = imp_date["COUNTRY"].map(IMPORTER_LABELS)

    mc1, mc2, mc3 = st.columns(3)
    with mc1:
        total_supply = me_producers.groupby("REPORT_DATE")["SUPPLY_KBPD"].sum()
        latest_supply = total_supply.iloc[-1] if len(total_supply) > 0 else 0
        st.metric("Middle East Supply (Latest)", f"{latest_supply:,.0f} tys. b/d")
    with mc2:
        demand_valid = imp_date.dropna(subset=["DEMAND_KBPD"])
        demand_valid = demand_valid[demand_valid["DEMAND_KBPD"] != 0]
        if not demand_valid.empty:
            total_demand = demand_valid.groupby("REPORT_DATE")["DEMAND_KBPD"].sum()
            latest_demand = total_demand.iloc[-1]
        else:
            latest_demand = 0
        st.metric("Demand from key customers", f"{latest_demand:,.0f} tys. b/d",
                  delta="Chiny · Indie · Japonia · Polska · Niemcy", delta_color="off")
    with mc3:
        imports_valid = me_producers.dropna(subset=["NET_IMPORTS_KBPD"])
        imports_valid = imports_valid[imports_valid["NET_IMPORTS_KBPD"] != 0]
        if not imports_valid.empty:
            total_imports = imports_valid.groupby("REPORT_DATE")["NET_IMPORTS_KBPD"].sum()
            latest_imports = total_imports.iloc[-1]
        else:
            latest_imports = 0
        export_abs = abs(latest_imports)
        st.metric("Eksport netto Bliskiego Wschodu (ostatni)", f"{export_abs:,.0f} tys. b/d",
                  delta="The region's export surplus", delta_color="normal")

    st.divider()

    # Ostatnie 12 miesięcy dla wykresów
    max_date = pd.Timestamp(me_producers["REPORT_DATE"].max())
    cutoff_12m = max_date - pd.DateOffset(months=12)
    me_prod_12m = me_producers[pd.to_datetime(me_producers["REPORT_DATE"]) >= cutoff_12m]

    with st.container(border=True):
        st.markdown("**Middle East supply by country**")
        if not me_prod_12m.empty:
            fig_supply = go.Figure()
            for country, color in zip(me_prod_12m["COUNTRY"].unique(), PLOTLY_COLORS):
                df_c = me_prod_12m[me_prod_12m["COUNTRY"] == country]
                fig_supply.add_trace(go.Scatter(
                    x=df_c["REPORT_DATE"], y=df_c["SUPPLY_KBPD"],
                    mode="lines+markers", name=country,
                    line=dict(width=2.5, color=color),
                    marker=dict(size=4, color=color),
                ))
            fig_supply.update_layout(
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font_color="#ccc", height=380, margin=dict(l=0, r=10, t=10, b=0),
                legend=dict(orientation="h", yanchor="bottom", y=-0.28),
                yaxis=dict(title="Supply (tys. b/d)", gridcolor="rgba(255,255,255,0.07)"),
                xaxis=dict(title=""),
            )
            st.plotly_chart(fig_supply, use_container_width=True)

    with st.container(border=True):
        st.markdown("**Eksport netto Bliskiego Wschodu wg countryu**")
        if not me_prod_12m.empty:
            fig_imports = go.Figure()
            for country, color in zip(me_prod_12m["COUNTRY"].unique(), PLOTLY_COLORS):
                df_c = me_prod_12m[me_prod_12m["COUNTRY"] == country]
                fig_imports.add_trace(go.Scatter(
                    x=df_c["REPORT_DATE"], y=df_c["NET_IMPORTS_KBPD"],
                    mode="lines+markers", name=country,
                    line=dict(width=2.5, color=color),
                    marker=dict(size=4, color=color),
                ))
            fig_imports.update_layout(
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font_color="#ccc", height=380, margin=dict(l=0, r=10, t=10, b=0),
                legend=dict(orientation="h", yanchor="bottom", y=-0.28),
                yaxis=dict(title="Eksport netto (tys. b/d)", gridcolor="rgba(255,255,255,0.07)"),
                xaxis=dict(title=""),
            )
            st.plotly_chart(fig_imports, use_container_width=True)

    with st.container(border=True):
        st.markdown("**Demand from key customers (ostatnie 12 miesięcy z danymi)**")
        if not imp_date.empty:
            imp_with_demand = imp_date.dropna(subset=["DEMAND_KBPD"]).copy()
            imp_with_demand = imp_with_demand[imp_with_demand["DEMAND_KBPD"] != 0]
            last_12_dates = sorted(imp_with_demand["REPORT_DATE"].unique())[-12:]
            imp_12m = imp_with_demand[imp_with_demand["REPORT_DATE"].isin(last_12_dates)].copy()
            imp_12m["MIESIAC"] = pd.to_datetime(imp_12m["REPORT_DATE"]).dt.strftime("%Y-%m")
            fig_demand = px.bar(
                imp_12m.sort_values("REPORT_DATE"),
                x="MIESIAC", y="DEMAND_KBPD", color="KRAJ",
                barmode="stack",
                color_discrete_sequence=PLOTLY_COLORS,
                labels={"DEMAND_KBPD": "Demand (tys. b/d)", "MIESIAC": "", "KRAJ": "Country"},
            )
            fig_demand.update_layout(
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font_color="#ccc", height=400, margin=dict(l=0, r=10, t=10, b=0),
                legend=dict(orientation="h", yanchor="bottom", y=-0.25),
                yaxis=dict(gridcolor="rgba(255,255,255,0.07)"),
                xaxis=dict(tickangle=-45),
            )
            st.plotly_chart(fig_demand, use_container_width=True)
        else:
            st.info("No data demandu dla wybranej grupy productowej.")




# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — ALTERNATIVE SUPPLIERS
# ══════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown("**Alternatywni dostawcy — opcje dywersyfikacji**")
    narrative(
        "ORLEN juz rozpoczal szybka dywersyfikacje portfolio dostawcow, uwzgledniajac "
        "rynki takie jak <strong>Norwegia (NCS), USA, Francja i Egipt</strong>. "
        "Koncern inwestuje rowniez we wlasne zdolnosci wydobywcze na <strong>Norweskim Szelfie Kontynentalnym</strong>. "
        "Ponizej przegiad alternatywnych dostawcow wg surowca."
    )
    info_tip("Priorytet HIGH oznacza dostawcę gotowego do szybkiego uruchomienia — sprawdź trasę bez wąskich gardeł.")

    sup_filtered = suppliers_df.copy()
    if sel_commodity:
        sup_filtered = sup_filtered[sup_filtered["COMMODITY"].isin(sel_commodity)]
    sup_filtered = sup_filtered[sup_filtered["DIVERSIFICATION_PRIORITY"] != "BLOCKED"]

    commodity_tabs = sorted(sup_filtered["COMMODITY"].unique().tolist())
    if commodity_tabs:
        sub_tabs = st.tabs(commodity_tabs)
        for sub_tab, commodity in zip(sub_tabs, commodity_tabs):
            with sub_tab:
                com_df = sup_filtered[sup_filtered["COMMODITY"] == commodity].copy()
                com_df["PRIORYTET"] = com_df["DIVERSIFICATION_PRIORITY"].map({"HIGH": "Wysoki", "MEDIUM": "Mediocre", "LOW": "Niski"})
                com_df["BEZ_CHOKEPOINT"] = com_df["CHOKEPOINT_FREE"].map({True: "Tak", False: "Nie"})

                sc1, sc2, sc3 = st.columns(3)
                with sc1:
                    st.metric("Accessni dostawcy", str(len(com_df)))
                with sc2:
                    total_export = com_df["AVAILABLE_FOR_EXPORT_KBPD"].sum()
                    st.metric("Łączna zdolność eksportowa", f"{total_export:,.0f} tys. b/d")
                with sc3:
                    avg_transit = com_df["TRANSIT_DAYS_TO_POLAND"].mean()
                    st.metric("Wed. transit time to Poland", f"{avg_transit:.0f} dni")

                col_chart, col_table = st.columns([1, 1.2])
                with col_chart:
                    with st.container(border=True):
                        st.markdown(f"**Export capacity by country**")
                        fig_sup = px.bar(
                            com_df.sort_values("AVAILABLE_FOR_EXPORT_KBPD", ascending=True),
                            x="AVAILABLE_FOR_EXPORT_KBPD", y="SUPPLIER_COUNTRY",
                            orientation="h",
                            color="PRIORYTET",
                            color_discrete_map={"Wysoki": "#E30613", "Mediocre": "#F5A623", "Niski": "#29B5E8"},
                            labels={"AVAILABLE_FOR_EXPORT_KBPD": "Available for export (thousand b/d)", "SUPPLIER_COUNTRY": "", "PRIORYTET": "Priorytet"},
                        )
                        fig_sup.update_layout(
                            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                            font_color="#ccc", height=300, margin=dict(l=0, r=10, t=10, b=0),
                            legend=dict(orientation="h", yanchor="bottom", y=-0.3),
                        )
                        st.plotly_chart(fig_sup, use_container_width=True)

                with col_table:
                    with st.container(border=True):
                        st.markdown(f"**Szczegóły dostawców**")
                        table_df = com_df[["SUPPLIER_COUNTRY", "SUPPLIER_ENTITY", "AVAILABLE_FOR_EXPORT_KBPD",
                                           "TRANSIT_DAYS_TO_POLAND", "BEZ_CHOKEPOINT", "COST_INDEX", "QUALITY_GRADE"]].copy()
                        table_df.columns = ["Country", "Podmiot", "Eksport (tys. b/d)", "Tranzyt (dni)", "No bottlenecks", "Cost Index", "Quality class"]
                        st.dateframe(table_df, hide_index=True, use_container_width=True, height=300)
    else:
        st.info("No suppliers for selected raw material filters.")


# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — MARKETPLACE INTELLIGENCE
# ══════════════════════════════════════════════════════════════════════════════
with tab4:
    st.markdown("**Snowflake Marketplace - Supply Chain Date Providers**")
    narrative(
        "Dzieki <strong>Snowflake Marketplace</strong> ORLEN moze uprofitac dostep do zewnetrznych baz danych "
        "niemal natychmiast, bez koniecznosci budowania skomplikowanych procesow ETL. "
        "Kluczowi dostawcy danych: <strong>Kpler</strong> (cargo tracking w czasie rzeczywistym), "
        "<strong>S&P Global</strong> (prices Platts i analizy rynkowe), "
        "<strong>ICIS</strong> (prices chemikaliow), <strong>Argus Media</strong> (benchmarki cenowe)."
    )
    info_tip("On Marketplace providers give you instant access to date - without ETL construction.")

    mp_on = marketplace_df[marketplace_df["ON_SNOWFLAKE_MARKETPLACE"] == True]
    mp_off = marketplace_df[marketplace_df["ON_SNOWFLAKE_MARKETPLACE"] == False]

    m1, m2, m3 = st.columns(3)
    with m1:
        st.metric("Total suppliers", str(len(marketplace_df)))
    with m2:
        st.metric("Na Marketplace", str(len(mp_on)), delta="Natywna integracja", delta_color="normal")
    with m3:
        st.metric("Wymagane ETL", str(len(mp_off)), delta="Integracja API/plikowa")

    st.divider()

    with st.container(border=True):
        st.markdown("**\u2705 Accessne na Snowflake Marketplace — natychmiastowy access**")
        for _, row in mp_on.iterrows():
            with st.expander(f"\u2b50 {row['PROVIDER_NAME']} — {row['DATA_CATEGORY']}"):
                st.markdown(f"**Zbiór danych:** {row['DATASET_NAME']}")
                st.markdown(f"**Description:** {row['DESCRIPTION']}")
                st.markdown(f"**Surowce:** {row['COMMODITIES_COVERED']}")
                st.markdown(f"**Integracja:** {row['INTEGRATION_METHOD']}")
                st.markdown(f"**Zastosowanie ORLEN:** {row['USE_CASE_FOR_ORLEN']}")
                st.markdown(f"**Priorytet:** `{row['PRIORITY']}`")
                if row['MARKETPLACE_URL']:
                    st.link_button("Open ofertę Marketplace \u2192", url=row['MARKETPLACE_URL'])

    st.markdown("<br>", unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown("**\u26a0\ufe0f Data poza Marketplace**")
        for _, row in mp_off.iterrows():
            with st.expander(f"{row['PROVIDER_NAME']} — {row['DATA_CATEGORY']}"):
                st.markdown(f"**Zbiór danych:** {row['DATASET_NAME']}")
                st.markdown(f"**Description:** {row['DESCRIPTION']}")
                st.markdown(f"**Surowce:** {row['COMMODITIES_COVERED']}")
                st.markdown(f"**Integracja:** {row['INTEGRATION_METHOD']}")
                st.markdown(f"**Zastosowanie ORLEN:** {row['USE_CASE_FOR_ORLEN']}")
                st.markdown(f"**Priorytet:** `{row['PRIORITY']}`")

    st.divider()
    st.markdown("**Macierz priorytetów dostawców danych**")
    fig_mp = px.scatter(
        marketplace_df, x="PRIORITY", y="PROVIDER_NAME",
        color="ON_SNOWFLAKE_MARKETPLACE",
        color_discrete_map={True: "#00C08B", False: "#E83A3A"},
        size=[40] * len(marketplace_df),
        render_mode="svg",
        labels={"PROVIDER_NAME": "", "PRIORITY": "Priorytet", "ON_SNOWFLAKE_MARKETPLACE": "Na Marketplace"},
    )
    fig_mp.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font_color="#ccc", height=350, margin=dict(l=0, r=10, t=10, b=0),
    )
    st.plotly_chart(fig_mp, use_container_width=True)

