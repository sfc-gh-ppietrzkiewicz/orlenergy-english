"""
UC1 — Raport MODS (Monthly Oil Data Service)
Globalna analiza podaży/popytu na produkty naftowe z plików IEA MODS.
Interesariusz: Wiceprezes ds. Downstream (decyzje handlowe i logistyczne).
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from snowflake.snowpark.context import get_active_session
from utils.orlen_theme import (
    apply_theme, render_sidebar_logo, page_header, metric_row, section,
    info_tip, sidebar_manual,
)

st.set_page_config(page_title="UC1 — Raport MODS", page_icon="O", layout="wide")
apply_theme()

session = get_active_session()

# ── Cached data loaders ───────────────────────────────────────────────────────
_TABLE = "ORLEN_DEMO.RFP.UC1_MODS"


@st.cache_data(ttl=300)
def get_filter_options():
    """Load filter options once — regions, products, date range."""
    regions = session.sql(
        f"SELECT DISTINCT REGION FROM {_TABLE} ORDER BY 1"
    ).to_pandas()["REGION"].tolist()
    products = session.sql(
        f"SELECT DISTINCT PRODUCT_GROUP FROM {_TABLE} ORDER BY 1"
    ).to_pandas()["PRODUCT_GROUP"].tolist()
    dates = session.sql(
        f"SELECT MIN(REPORT_DATE) AS mn, MAX(REPORT_DATE) AS mx FROM {_TABLE}"
    ).to_pandas()
    date_min = pd.to_datetime(dates["MN"][0]).date()
    date_max = pd.to_datetime(dates["MX"][0]).date()
    return regions, products, date_min, date_max


@st.cache_data(ttl=300)
def load_data(regions: tuple, products: tuple, date_from: str, date_to: str):
    """Main filtered dataset — cached on filter values."""
    r = "','".join(regions)
    p = "','".join(products)
    return session.sql(f"""
        SELECT REPORT_DATE, COUNTRY, REGION, PRODUCT_GROUP,
               SUPPLY_KBPD, DEMAND_KBPD, NET_IMPORTS_KBPD, STOCKS_MBBLS, DAYS_FORWARD_COVER
        FROM {_TABLE}
        WHERE REGION IN ('{r}')
          AND PRODUCT_GROUP IN ('{p}')
          AND REPORT_DATE BETWEEN '{date_from}' AND '{date_to}'
        ORDER BY REPORT_DATE
    """).to_pandas()


@st.cache_data(ttl=300)
def load_kpis(regions: tuple, products: tuple, date_from: str, date_to: str):
    """KPI values for latest + previous month — computed in SQL."""
    r = "','".join(regions)
    p = "','".join(products)
    return session.sql(f"""
        WITH filtered AS (
            SELECT * FROM {_TABLE}
            WHERE REGION IN ('{r}') AND PRODUCT_GROUP IN ('{p}')
              AND REPORT_DATE BETWEEN '{date_from}' AND '{date_to}'
        ),
        top2 AS (
            SELECT DISTINCT REPORT_DATE FROM filtered
            ORDER BY REPORT_DATE DESC LIMIT 2
        )
        SELECT f.REPORT_DATE,
               SUM(f.SUPPLY_KBPD) AS SUPPLY, SUM(f.DEMAND_KBPD) AS DEMAND,
               SUM(f.NET_IMPORTS_KBPD) AS NET_IMPORTS, SUM(f.STOCKS_MBBLS) AS STOCKS,
               AVG(f.DAYS_FORWARD_COVER) AS FWD_COVER
        FROM filtered f JOIN top2 t ON f.REPORT_DATE = t.REPORT_DATE
        GROUP BY f.REPORT_DATE ORDER BY f.REPORT_DATE DESC
    """).to_pandas()


@st.cache_data(ttl=300)
def load_trend(regions: tuple, products: tuple, date_from: str, date_to: str):
    """Supply vs Demand trend — aggregated in SQL."""
    r = "','".join(regions)
    p = "','".join(products)
    return session.sql(f"""
        SELECT REPORT_DATE,
               SUM(SUPPLY_KBPD) AS SUPPLY_KBPD,
               SUM(DEMAND_KBPD) AS DEMAND_KBPD,
               SUM(NET_IMPORTS_KBPD) AS NET_IMPORTS_KBPD
        FROM {_TABLE}
        WHERE REGION IN ('{r}') AND PRODUCT_GROUP IN ('{p}')
          AND REPORT_DATE BETWEEN '{date_from}' AND '{date_to}'
        GROUP BY REPORT_DATE ORDER BY REPORT_DATE
    """).to_pandas()


@st.cache_data(ttl=300)
def load_region_pie(regions: tuple, products: tuple, date_from: str, date_to: str):
    """Supply by region for the latest month."""
    r = "','".join(regions)
    p = "','".join(products)
    return session.sql(f"""
        SELECT REGION, SUM(SUPPLY_KBPD) AS SUPPLY_KBPD
        FROM {_TABLE}
        WHERE REGION IN ('{r}') AND PRODUCT_GROUP IN ('{p}')
          AND REPORT_DATE BETWEEN '{date_from}' AND '{date_to}'
          AND REPORT_DATE = (
              SELECT MAX(REPORT_DATE) FROM {_TABLE}
              WHERE REGION IN ('{r}') AND PRODUCT_GROUP IN ('{p}')
                AND REPORT_DATE BETWEEN '{date_from}' AND '{date_to}')
        GROUP BY REGION ORDER BY SUPPLY_KBPD DESC
    """).to_pandas()


@st.cache_data(ttl=300)
def load_product_bars(regions: tuple, products: tuple, date_from: str, date_to: str):
    """Supply vs Demand by product group."""
    r = "','".join(regions)
    p = "','".join(products)
    return session.sql(f"""
        SELECT PRODUCT_GROUP,
               SUM(SUPPLY_KBPD) AS SUPPLY_KBPD,
               SUM(DEMAND_KBPD) AS DEMAND_KBPD
        FROM {_TABLE}
        WHERE REGION IN ('{r}') AND PRODUCT_GROUP IN ('{p}')
          AND REPORT_DATE BETWEEN '{date_from}' AND '{date_to}'
        GROUP BY PRODUCT_GROUP ORDER BY PRODUCT_GROUP
    """).to_pandas()


@st.cache_data(ttl=300)
def load_forward_cover(regions: tuple, products: tuple, date_from: str, date_to: str):
    """OECD forward cover trend."""
    r = "','".join(regions)
    p = "','".join(products)
    return session.sql(f"""
        SELECT REPORT_DATE, AVG(DAYS_FORWARD_COVER) AS DAYS_FORWARD_COVER
        FROM {_TABLE}
        WHERE REGION IN ('{r}') AND PRODUCT_GROUP IN ('{p}')
          AND REPORT_DATE BETWEEN '{date_from}' AND '{date_to}'
        GROUP BY REPORT_DATE ORDER BY REPORT_DATE
    """).to_pandas()


@st.cache_data(ttl=300)
def load_net_imports(regions: tuple, products: tuple, date_from: str, date_to: str):
    """Net import flows by region over time."""
    r = "','".join(regions)
    p = "','".join(products)
    return session.sql(f"""
        SELECT REPORT_DATE, REGION, SUM(NET_IMPORTS_KBPD) AS NET_IMPORTS_KBPD
        FROM {_TABLE}
        WHERE REGION IN ('{r}') AND PRODUCT_GROUP IN ('{p}')
          AND REPORT_DATE BETWEEN '{date_from}' AND '{date_to}'
        GROUP BY REPORT_DATE, REGION ORDER BY REPORT_DATE, REGION
    """).to_pandas()


@st.cache_data(ttl=300)
def load_stocks(regions: tuple, products: tuple, date_from: str, date_to: str):
    """Stocks by product group over time."""
    r = "','".join(regions)
    p = "','".join(products)
    return session.sql(f"""
        SELECT REPORT_DATE, PRODUCT_GROUP, SUM(STOCKS_MBBLS) AS STOCKS_MBBLS
        FROM {_TABLE}
        WHERE REGION IN ('{r}') AND PRODUCT_GROUP IN ('{p}')
          AND REPORT_DATE BETWEEN '{date_from}' AND '{date_to}'
        GROUP BY REPORT_DATE, PRODUCT_GROUP ORDER BY REPORT_DATE, PRODUCT_GROUP
    """).to_pandas()


# ── Sidebar ────────────────────────────────────────────────────────────────────
regions, products, date_min, date_max = get_filter_options()

with st.sidebar:
    render_sidebar_logo()
    st.markdown("### Raport MODS")
    st.caption("Miesięczne dane naftowe — IEA")
    st.markdown("---")

    with st.form("filters"):
        sel_region = st.multiselect("Region", regions, default=regions)
        sel_product = st.multiselect("Grupa produktowa", products, default=products)
        sel_dates = st.date_input("Zakres dat", value=(date_min, date_max),
                                  min_value=date_min, max_value=date_max)
        st.form_submit_button("Zastosuj filtry", use_container_width=True)

    st.markdown("---")
    st.caption("Źródło: pliki IEA MODS (CSV/TXT)")
    st.caption("Głębokość historyczna: 1990 → obecnie")
    st.markdown("---")
    sidebar_manual([
        {"heading": "Cel dashboardu",
         "body": "<p>Odpowiada na pytanie: <b>jak wygląda globalny bilans podaży i popytu na produkty naftowe?</b> "
                 "Wspiera decyzje handlowe i logistyczne Wiceprezesa ds. Downstream.</p>"},
        {"heading": "Metryki (KPI)",
         "body": "<ul>"
                 "<li><b>Podaż łączna</b> — suma produkcji ze wszystkich regionów (tys. baryłek/dobę)</li>"
                 "<li><b>Popyt łączny</b> — suma konsumpcji (tys. baryłek/dobę)</li>"
                 "<li><b>Import netto</b> — import minus eksport; dodatni = kraj jest importerem</li>"
                 "<li><b>Zapasy</b> — rezerwy strategiczne (mln baryłek)</li>"
                 "<li><b>Pokrycie terminowe</b> — ile dni zapasy pokrywają popyt; minimum OECD = 90 dni</li>"
                 "</ul>"},
        {"heading": "Jak czytać wykresy",
         "body": "<ul>"
                 "<li><b>Podaż vs Popyt</b> — linia ciągła (podaż) vs przerywana (popyt). "
                 "Wypełnienie = bilans; nad zerem = nadwyżka</li>"
                 "<li><b>Pie chart</b> — udział regionów w podaży ostatniego miesiąca</li>"
                 "<li><b>Słupki produktowe</b> — porównanie podaży/popytu wg produktu. "
                 "Popyt > podaż = szansa importowa</li>"
                 "<li><b>Pokrycie terminowe</b> — czerwona linia = próg 90 dni OECD. "
                 "Zejście poniżej = alert regulacyjny</li>"
                 "<li><b>Przepływy importu</b> — obszar nad 0 = import netto, pod 0 = eksport</li>"
                 "<li><b>Zapasy wg produktu</b> — trend spadkowy = potencjalne ryzyko podaży</li>"
                 "</ul>"},
        {"heading": "Filtry",
         "body": "<p>Wybierz <b>region</b>, <b>grupę produktową</b> i <b>zakres dat</b>, "
                 "a następnie kliknij <b>Zastosuj filtry</b>. "
                 "Wszystkie wykresy i KPI zaktualizują się po zatwierdzeniu.</p>"},
        {"heading": "Decyzje biznesowe",
         "body": "<ul>"
                 "<li>Planowanie źródeł importu (bilans podaży/popytu wg regionu)</li>"
                 "<li>Monitoring zgodności OECD (pokrycie 90-dniowe)</li>"
                 "<li>Optymalizacja portfela produktowego (luki podaż vs popyt)</li>"
                 "<li>Sygnały wczesnego ostrzegania (trendy zapasów)</li>"
                 "</ul>"},
    ])

# ── Resolve filter values ─────────────────────────────────────────────────────
if not sel_region or not sel_product:
    st.warning("Wybierz co najmniej jeden region i jedną grupę produktową.")
    st.stop()

date_from = sel_dates[0] if isinstance(sel_dates, tuple) and len(sel_dates) == 2 else date_min
date_to   = sel_dates[1] if isinstance(sel_dates, tuple) and len(sel_dates) == 2 else date_max
# Tuples for cache hashability
f_regions  = tuple(sorted(sel_region))
f_products = tuple(sorted(sel_product))
f_from = str(date_from)
f_to   = str(date_to)

# ── Header ────────────────────────────────────────────────────────────────────
page_header("UC1 — Raport MODS", "Miesięczne dane naftowe — Globalna analiza podaży, popytu i handlu")

# Stakeholder badge
st.markdown(
    "<div style='background:#1a1a1a;border:1px solid #333;border-left:4px solid #E30613;"
    "border-radius:0 8px 8px 0;padding:8px 18px;display:inline-block;margin-bottom:20px;'>"
    "<span style='color:#888;font-size:11px;text-transform:uppercase;letter-spacing:1px;'>Główny interesariusz</span><br>"
    "<span style='color:#888;font-size:12px;'>Wiceprezes ds. Downstream · Decyzje handlowe i logistyczne</span>"
    "</div>",
    unsafe_allow_html=True,
)

# ── KPIs (SQL-aggregated) ────────────────────────────────────────────────────
kpi = load_kpis(f_regions, f_products, f_from, f_to)

if kpi.empty:
    st.warning("Brak danych dla wybranych filtrów. Dostosuj filtry w panelu bocznym.")
    st.stop()

cur = kpi.iloc[0]
prv = kpi.iloc[1] if len(kpi) >= 2 else cur

def _delta(cur_val, prv_val):
    return f"{(cur_val - prv_val):+.1f}" if cur_val != prv_val else ""

metric_row([
    {"label": "Podaż łączna (kbpd)",       "value": f"{cur['SUPPLY']:,.0f}",
     "delta": _delta(cur["SUPPLY"], prv["SUPPLY"]), "delta_positive": True},
    {"label": "Popyt łączny (kbpd)",        "value": f"{cur['DEMAND']:,.0f}",
     "delta": _delta(cur["DEMAND"], prv["DEMAND"]), "delta_positive": True},
    {"label": "Import netto (kbpd)",        "value": f"{cur['NET_IMPORTS']:,.0f}",
     "delta": _delta(cur["NET_IMPORTS"], prv["NET_IMPORTS"]), "delta_positive": False},
    {"label": "Zapasy (mbbls)",             "value": f"{cur['STOCKS']:,.0f}",
     "delta": _delta(cur["STOCKS"], prv["STOCKS"]), "delta_positive": True},
    {"label": "Pokrycie terminowe (dni)",   "value": f"{cur['FWD_COVER']:.1f}",
     "delta": _delta(cur["FWD_COVER"], prv["FWD_COVER"]), "delta_positive": True},
])

st.markdown("<br>", unsafe_allow_html=True)

# ── Charts Row 1 ──────────────────────────────────────────────────────────────
col1, col2 = st.columns(2, gap="medium")

with col1:
    section("Podaż vs Popyt — Trend bilansu handlowego")
    info_tip("Linia czerwona = podaż, niebieska przerywana = popyt. Wypełnienie pokazuje bilans — nad zerem oznacza nadwyżkę podaży.")
    agg = load_trend(f_regions, f_products, f_from, f_to)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=agg["REPORT_DATE"], y=agg["SUPPLY_KBPD"],
                             name="Podaż", line=dict(color="#E30613", width=2.5)))
    fig.add_trace(go.Scatter(x=agg["REPORT_DATE"], y=agg["DEMAND_KBPD"],
                             name="Popyt", line=dict(color="#29B5E8", width=2.5, dash="dash")))
    fig.add_trace(go.Scatter(x=agg["REPORT_DATE"],
                             y=agg["SUPPLY_KBPD"] - agg["DEMAND_KBPD"],
                             name="Bilans", fill="tozeroy",
                             line=dict(color="#71D3DC", width=1),
                             fillcolor="rgba(113,211,220,0.1)"))
    fig.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                      legend=dict(orientation="h", y=1.1),
                      xaxis_title="", yaxis_title="kbpd", height=320, margin=dict(t=20, b=20))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    section("Podaż wg regionu (ostatni miesiąc)")
    info_tip("Udział procentowy regionów w globalnej podaży. Wysoka koncentracja = ryzyko dywersyfikacji.")
    reg_agg = load_region_pie(f_regions, f_products, f_from, f_to)
    fig2 = px.pie(reg_agg, names="REGION", values="SUPPLY_KBPD",
                  color_discrete_sequence=["#E30613","#c41e1e","#FF6B6B","#29B5E8","#71D3DC","#F5A623"])
    fig2.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", height=320,
                       margin=dict(t=20, b=20), legend=dict(orientation="v"))
    fig2.update_traces(textinfo="percent+label")
    st.plotly_chart(fig2, use_container_width=True)

# ── Charts Row 2 ──────────────────────────────────────────────────────────────
col3, col4 = st.columns(2, gap="medium")

with col3:
    section("Grupa produktowa — Podaż vs Popyt")
    info_tip("Porównanie słupkowe wg grupy produktowej. Popyt przekraczający podaż sygnalizuje szansę importową lub lukę na rynku.")
    prod_agg = load_product_bars(f_regions, f_products, f_from, f_to)
    fig3 = go.Figure()
    fig3.add_trace(go.Bar(name="Podaż", x=prod_agg["PRODUCT_GROUP"], y=prod_agg["SUPPLY_KBPD"],
                          marker_color="#E30613"))
    fig3.add_trace(go.Bar(name="Popyt", x=prod_agg["PRODUCT_GROUP"], y=prod_agg["DEMAND_KBPD"],
                          marker_color="#29B5E8"))
    fig3.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                       barmode="group", xaxis_title="", yaxis_title="kbpd",
                       height=300, margin=dict(t=20, b=20))
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    section("Pokrycie terminowe OECD — Zgodność 90-dniowa")
    info_tip("Czerwona linia przerywana = obowiązkowe minimum 90 dni zapasów OECD. Spadek poniżej oznacza potencjalny alert regulacyjny.")
    fc_agg = load_forward_cover(f_regions, f_products, f_from, f_to)
    fig4 = go.Figure()
    fig4.add_trace(go.Scatter(x=fc_agg["REPORT_DATE"], y=fc_agg["DAYS_FORWARD_COVER"],
                              name="Pokrycie terminowe", fill="tozeroy",
                              line=dict(color="#F5A623", width=2),
                              fillcolor="rgba(245,166,35,0.15)"))
    fig4.add_hline(y=90, line_dash="dot", line_color="#E30613",
                   annotation_text="Minimum OECD 90 dni", annotation_position="top left")
    fig4.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                       xaxis_title="", yaxis_title="Dni", height=300, margin=dict(t=20, b=20))
    st.plotly_chart(fig4, use_container_width=True)

# ── Net Import Flows by Region — Trade & Logistics Focus ──────────────────────
section("Przepływy importu netto wg regionu — Widok handlu i logistyki")
info_tip("Wartości nad zerem = import netto (kraj kupuje), pod zerem = eksport netto. Kluczowe dla planowania źródeł zaopatrzenia.")
trade_agg = load_net_imports(f_regions, f_products, f_from, f_to)
fig5 = px.area(trade_agg, x="REPORT_DATE", y="NET_IMPORTS_KBPD", color="REGION",
               color_discrete_sequence=["#E30613","#c41e1e","#FF6B6B","#29B5E8","#71D3DC","#F5A623"],
               labels={"NET_IMPORTS_KBPD": "Import netto (kbpd)"})
fig5.add_hline(y=0, line_color="#888", line_width=1)
fig5.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                   xaxis_title="", yaxis_title="Import netto (kbpd)", height=280,
                   margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.05))
st.plotly_chart(fig5, use_container_width=True)

# ── Stocks Trend ──────────────────────────────────────────────────────────────
section("Zapasy OECD wg produktu — Ewolucja miesięczna")
info_tip("Trend spadkowy zapasów = potencjalne ryzyko podaży. Monitoruj szczególnie przy niskim pokryciu terminowym.")
stocks_agg = load_stocks(f_regions, f_products, f_from, f_to)
fig6 = px.area(stocks_agg, x="REPORT_DATE", y="STOCKS_MBBLS", color="PRODUCT_GROUP",
               color_discrete_sequence=["#E30613","#c41e1e","#FF6B6B","#29B5E8","#71D3DC","#F5A623"])
fig6.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                   xaxis_title="", yaxis_title="mbbls", height=260,
                   margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.05))
st.plotly_chart(fig6, use_container_width=True)

# ── Data Source Note ──────────────────────────────────────────────────────────
with st.expander("Źródło danych i zakres"):
    st.markdown("""
    **Źródło:** IEA Monthly Oil Data Service (MODS) — dostawy plików CSV/TXT  
    **Głębokość historyczna:** Dane od **1990 do chwili obecnej** (~35 lat)  
    **Częstotliwość aktualizacji:** Miesięcznie, ~35 dni po końcu miesiąca referencyjnego  
    **Zakres:** Kraje OECD + kluczowe kraje partnerskie IEA spoza OECD  
    **Produkty:** Ropa naftowa, benzyna silnikowa, olej napędowy, paliwo lotnicze/nafta, LPG, nafta ciężka, olej opałowy  
    **Zastosowanie w ORLEN:** Planowanie łańcucha dostaw downstream, decyzje o źródłach importu, monitoring zgodności OECD (obowiązek pokrycia 90-dniowego)
    """)

with st.expander("Surowe dane"):
    df_raw = load_data(f_regions, f_products, f_from, f_to)
    st.dataframe(df_raw, use_container_width=True)
