"""UC9 - Planning the location of EV charging stations (Szczecin district, H3 grid)
Multi-factor scoring: Demand (0-30) + Power grid (0-25) +
Competition (0-20) + Management (0-15) = 0-90 points.
Stakeholder: Vice President Downstream (charging infrastructure)."""

import streamlit as st
import pandas as pd
import pydeck as pdk
import plotly.graph_objects as go
from snowflake.snowpark.context import get_active_session
from utils.orlen_theme import (
    apply_theme, render_sidebar_logo, page_header, metric_row, section,
    info_tip, sidebar_manual,
    ORLEN_RED, DARK_RED, ACCENT_BLUE, PLOTLY_COLORS,
)

st.set_page_config(
    page_title="UC9 — Planowanie stacji EV",
    page_icon="O",
    layout="wide",
)
apply_theme()
session = get_active_session()

# ── Queries ──────────────────────────────────────────────────────────────────

@st.cache_date(ttl=600)
def load_h3_scored():
    df = session.sql("""
        SELECT H3_INDEX, CENTER_LAT, CENTER_LON,
               TOTAL_SCORE, SCORE_TIER,
               DEMAND_SCORE, GRID_SCORE, COMPETITION_SCORE, ZONING_SCORE,
               POI_COUNT, HIGH_DWELL_POI_COUNT,
               PARKING_COUNT, TOTAL_PARKING_CAPACITY,
               DIST_TO_MAJOR_SUBSTATION_M, DIST_TO_ANY_SUBSTATION_M,
               DIST_TO_NEAREST_EV_M, EV_STATIONS_WITHIN_2KM,
               LANDUSE_TYPES, EXCLUDED,
               IN_CONSERVATION_AREA, IN_WATER_AREA, IN_FOREST_AREA,
               SITE_NOTE
        FROM ORLEN_ENGLISH_DEMO.EV_SITE_FINDER.H3_SCORED
    """).to_pandas()
    df.columns = [c.lower() for c in df.columns]
    return df


@st.cache_date(ttl=600)
def load_ev_stations():
    df = session.sql("""
        SELECT OSM_ID, LAT, LON, OPERATOR, BRAND, CAPACITY, MAX_POWER_KW,
               ADDR_CITY, ADDR_STREET
        FROM ORLEN_ENGLISH_DEMO.EV_SITE_FINDER.EXISTING_EV_STATIONS
    """).to_pandas()
    df.columns = [c.lower() for c in df.columns]
    return df


@st.cache_date(ttl=600)
def load_substations():
    df = session.sql("""
        SELECT OSM_ID, LAT, LON, NAME, VOLTAGE, OPERATOR, SUBSTATION_TYPE
        FROM ORLEN_ENGLISH_DEMO.EV_SITE_FINDER.SUBSTATIONS
        WHERE TRY_CAST(SPLIT_PART(VOLTAGE, ';', 1) AS INT) >= 15000
    """).to_pandas()
    df.columns = [c.lower() for c in df.columns]
    return df


# ── SESSION_HEX persistence (cross-tab hex selection) ───────────────────────

def save_hex_selection(h3_hex, center_lat, center_lon, total_score, score_tier, site_note=None):
    """Persist hex selection to SESSION_HEX hybrid table for cross-tab access.

    Uses MERGE to upsert by USERNAME — keeps only the latest selection per user.
    """
    note_val = f"'{site_note}'" if site_note and str(site_note) != 'None' else "NULL"
    try:
        # Delete old rows for this user, then insert fresh
        session.sql("DELETE FROM ORLEN_ENGLISH_DEMO.APP.SESSION_HEX WHERE USERNAME = CURRENT_USER()").collect()
        session.sql(f"""
            INSERT INTO ORLEN_ENGLISH_DEMO.APP.SESSION_HEX
                (USERNAME, SESSION_ID, SELECTED_AT, H3_HEX,
                 CENTER_LAT, CENTER_LON, TOTAL_SCORE, SCORE_TIER, SITE_NOTE)
            SELECT CURRENT_USER(), CURRENT_SESSION()::VARCHAR,
                   DATE_TRUNC('SECOND', CURRENT_TIMESTAMP()),
                   '{h3_hex}', {center_lat}, {center_lon},
                   {total_score}, '{score_tier}', {note_val}
        """).collect()
    except Exception:
        pass  # Don't break app if DB write fails


def get_latest_hex_selection():
    """Read the most recent hex selection for the current user from SESSION_HEX.

    Returns dict with H3_HEX, CENTER_LAT, CENTER_LON, TOTAL_SCORE,
    SCORE_TIER, SITE_NOTE — or None.
    Filters by USERNAME only (SiS assigns different SESSION_ID per page render).
    """
    try:
        rows = session.sql("""
            SELECT H3_HEX, CENTER_LAT, CENTER_LON, TOTAL_SCORE, SCORE_TIER, SITE_NOTE
            FROM ORLEN_ENGLISH_DEMO.APP.SESSION_HEX
            WHERE USERNAME = CURRENT_USER()
            ORDER BY SELECTED_AT DESC
            LIMIT 1
        """).collect()
        if rows:
            return rows[0].as_dict()
    except Exception:
        pass
    return None


# ── Helpers ──────────────────────────────────────────────────────────────────

def _score_color(score):
    """Map score 0-100 to RGBA: red(0) -> yellow(50) -> green(100)."""
    if score <= 0:
        return [80, 80, 80, 100]
    s = min(100, max(0, score))
    if s < 50:
        r, g = 220, int(s * 4.4)
    else:
        r, g = int(220 - (s - 50) * 4.4), 220
    return [r, g, 40, int(120 + s * 0.8)]


def _tier_color(tier):
    return {"EXCELLENT": "#00cc44", "GOOD": "#29B5E8", "MODERATE": "#F5A623",
            "LOW": "#888", "EXCLUDED": "#E30613"}.get(tier, "#888")


def _radar_chart(row, title=""):
    """Create a radar chart for 4 scoring dimensions."""
    cats = ["Demand", "Network", "Konkurencja", "Zagosp."]
    maxes = [30, 25, 20, 15]
    vals = [row["demand_score"], row["grid_score"],
            row["competition_score"], row["zoning_score"]]
    # Normalize to 0-100% for comparable axes
    pcts = [v / m * 100 for v, m in zip(vals, maxes)]
    pcts.append(pcts[0])  # close the polygon
    cats_closed = cats + [cats[0]]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=pcts, theta=cats_closed, fill="toself",
        line=dict(color=ORLEN_RED, width=2),
        fillcolor="rgba(227,6,19,0.2)",
        name=title or "Result",
    ))
    fig.update_layout(
        polar=dict(
            bgcolor="#111",
            radialaxis=dict(visible=True, range=[0, 100], showticklabels=True,
                            tickfont=dict(size=10, color="#888")),
            angularaxis=dict(tickfont=dict(size=11, color="#ccc")),
        ),
        template="plotly_dark", paper_bgcolor="#0e1117",
        height=320, margin=dict(t=40, b=20, l=40, r=40),
        title=dict(text=title, font=dict(size=13, color="#ccc")),
        showlegend=False,
    )
    return fig


# ── Load date ────────────────────────────────────────────────────────────────
h3_df = load_h3_scored()
ev_df = load_ev_stations()
sub_df = load_substations()

active = h3_df[h3_df["excluded"] == False].copy()
top20 = active.nlargest(20, "total_score")
top10 = top20.head(10)

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    render_sidebar_logo()
    st.markdown("### Planowanie stacji EV")
    st.caption("Szczecin district — Siatka H3 res-8")
    st.markdown("---")

    nav = st.radio(
        "Nawigacja",
        ["Przegląd", "Map lokalizacji", "Explorer lokalizacji", "Comparison"],
        label_visibility="collapsed",
    )
    st.markdown("---")

    min_score = st.slider("Min. result", 0, 100, 0, step=5)
    tiers = st.multiselect(
        "Klasy lokalizacji",
        ["EXCELLENT", "GOOD", "MODERATE", "LOW"],
        default=["EXCELLENT", "GOOD", "MODERATE"],
    )

    st.markdown("---")
    show_ev = st.checkbox("Istniejące stacje EV", value=True)
    show_gpz = st.checkbox("Stacje GPZ (110 kV+)", value=True)
    show_top = st.checkbox("Top 10 (znaczniki)", value=True)

    st.markdown("---")
    with st.expander("Model scoringowy"):
        st.markdown("""**Demand** (0-30 points)
- POI density (shops, restaurants)
- Availability of public parking lots

**Power network** (0-25 points)
- Distance to the GPZ 110 kV+ station
- Distance to any substation

**Competition** (0-20 points)
- Distance to existing EV stations
- Opt. zone: 1-5 km (underserved area)

**Development** (0-15 points)
- Area type: commercial > industrial > residential

**Exclusions**: protected areas, waters, forests""")

    st.markdown("---")
    st.markdown(
        f"<div style='font-size:12px;color:#888;'>"
        f"Heksy H3: <b style='color:#ccc;'>{len(h3_df)}</b><br>"
        f"Aktywne: <b style='color:#ccc;'>{len(active)}</b><br>"
        f"Stacje EV: <b style='color:#29B5E8;'>{len(ev_df)}</b><br>"
        f"Stacje GPZ: <b style='color:#F5A623;'>{len(sub_df)}</b></div>",
        unsafe_allow_html=True,
    )

    sidebar_manual([
        {"heading": "Target dashboardu",
         "body": "<p>Analysis of the location of EV charging stations in the Szczecin district."
                 "Answers: <b>where to locate new EV stations?</b></p>"},
        {"heading": "Metryki (KPI)",
         "body": "<ul>"
                 "<li><b>Scoring lokalizacji</b> — wieloczynnikowa oprice 0–100</li>"
                 "<li><b>Demand EV</b> — szacowany ruch pojazdów elektrycznych</li>"
                 "<li><b>Konkurencja</b> — odległość do istniejących ładowarek</li>"
                 "<li><b>Infrastruktura sieciowa</b> — accessność przyłączy energetycznych</li>"
                 "</ul>"},
        {"heading": "How to read charts",
         "body": "<ul>"
                 "<li><b>Map H3</b> — siatka heksagonalna z kolorami scoringu</li>"
                 "<li><b>Top lokalizacje</b> — ranking kandydatów wg resultu</li>"
                 "<li><b>Rozkład czynników</b> — waga każdego kryterium w scoringu</li>"
                 "</ul>"},
        {"heading": "Filtry",
         "body": "<p>Use the sliders to adjust <b>scoring weights</b> (demand, network, competition, development).</p>"},
        {"heading": "Decyzje biznesowe",
         "body": "<ul>"
                 "<li>Wybór lokalizacji nowych stacji EV ORLEN</li>"
                 "<li>Optymalizacja sieci ładowania pod kątem ROI</li>"
                 "<li>Analiza white-spot (areay bez pokrycia)</li>"
                 "</ul>"},
    ])

# ── Filter date ──────────────────────────────────────────────────────────────
filtered = active[
    (active["total_score"] >= min_score) & (active["score_tier"].isin(tiers))
].copy()

# ── Header ───────────────────────────────────────────────────────────────────
page_header(
    "UC9 — Planowanie lokalizacji stacji ładowania EV",
    "Szczecin district · Siatka H3 · Scoring wieloczynnikowy",
)

st.markdown(
    "<div style='background:#1a1a1a;border:1px solid #333;border-left:4px solid #E30613;"
    "border-radius:0 8px 8px 0;padding:8px 18px;display:inline-block;margin-bottom:16px;'>"
    "<span style='color:#888;font-size:11px;text-transform:uppercase;letter-spacing:1px;'>Key stakeholder</span><br>"
    "<span style='color:#888;font-size:12px;'>VP Downstream | Charging infrastructure</span>"
    "</div>",
    unsafe_allow_html=True,
)

# ═════════════════════════════════════════════════════════════════════════════
# PRZEGLĄD
# ═════════════════════════════════════════════════════════════════════════════
if nav == "Przegląd":
    n_excellent = int((active["score_tier"] == "EXCELLENT").sum())
    n_good = int((active["score_tier"] == "GOOD").sum())
    n_excluded = int(h3_df["excluded"].sum()) if "excluded" in h3_df.columns else 0
    avg_score = float(active["total_score"].mean())
    max_score = float(active["total_score"].max())

    metric_row([
        {"label": "Analizowane heksy",  "value": str(len(active)),
         "delta": f"with {len(h3_df)} total", "positive": True},
        {"label": "Wykluczone",         "value": str(n_excluded),
         "delta": "tereny chronione/wody/lasy", "positive": n_excluded == 0},
        {"label": "Wed. result",          "value": f"{avg_score:.1f}",
         "delta": f"max {max_score:.1f}", "positive": avg_score > 35},
        {"label": "EXCELLENT (≥70)",     "value": str(n_excellent),
         "delta": f"+ {n_good} GOOD", "positive": True},
        {"label": "Stacje EV (istn.)",  "value": str(len(ev_df)),
         "delta": f"{len(sub_df)} GPZ", "positive": True},
    ])

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        section("Rozkład klas lokalizacji")
        info_tip("Słupki pokazują liczbę heksów w każdej klasie — EXCELLENT to najlepsze lokalizacje.")
        tier_order = ["EXCELLENT", "GOOD", "MODERATE", "LOW"]
        tier_counts = active["score_tier"].value_counts().reindex(tier_order, fill_value=0)
        fig_tier = go.Figure(go.Bar(
            x=tier_counts.index.tolist(),
            y=tier_counts.values.tolist(),
            marker_color=[_tier_color(t) for t in tier_counts.index],
            text=[str(v) for v in tier_counts.values],
            textposition="auto",
        ))
        fig_tier.update_layout(
            template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
            xaxis_title="", yaxis_title="Count heksów",
            height=320, margin=dict(t=20, b=20),
        )
        st.plotly_chart(fig_tier, use_container_width=True)

    with col2:
        section("Podsumowanie ograniczeń")
        info_tip("Tabela pokazuje status danych wejściowych i liczbę wykluczonych heksów.")
        n_conserv = int(h3_df["in_conservation_area"].sum()) if "in_conservation_area" in h3_df.columns else 0
        n_water = int(h3_df["in_water_area"].sum()) if "in_water_area" in h3_df.columns else 0
        n_forest = int(h3_df["in_forest_area"].sum()) if "in_forest_area" in h3_df.columns else 0
        n_landuse = int((active["landuse_types"] != "unknown").sum())

        st.markdown(f"""| Limitation | Status | Notes |
|---|---|---|
| **Network (ENEA)** | Date loaded | {len(sub_df)} GPZ stations mapped |
| **Development (MPZP)** | OSM Proxy | {n_landuse} hexes from landuse |
| **UDT certificate** | Informational | Required after construction |
| **Existing EV** | {len(ev_df)} stations | Competition analysis done |
| **Protected areas** | {n_conserv} excluded hexes | |
| **Water** | {n_water} excluded hexes | |
| **Forests** | {n_forest} excluded hexes | |""")

    # Score distribution histogram
    section("Rozkład resultów (histogram)")
    info_tip("Linie pionowe oznaczają progi klas — zielona: EXCELLENT ≥70, niebieska: GOOD ≥50.")
    fig_hist = go.Figure(go.Histogram(
        x=active["total_score"], nbinsx=30,
        marker_color=ORLEN_RED, opacity=0.8,
    ))
    fig_hist.add_vline(x=70, line_dash="dash", line_color="#00cc44",
                       annotation_text="EXCELLENT ≥70")
    fig_hist.add_vline(x=50, line_dash="dash", line_color="#29B5E8",
                       annotation_text="GOOD ≥50")
    fig_hist.update_layout(
        template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
        xaxis_title="Result łączny", yaxis_title="Count heksów",
        height=280, margin=dict(t=20, b=20),
    )
    st.plotly_chart(fig_hist, use_container_width=True)

    # Top 10 quick table
    section("Top 10 rekomendowanych lokalizacji")
    info_tip("Ranking heksów wg resultu łącznego — kliknij wiersz, aby zobaczyć szczegóły w Explorerze.")
    t10_display = top10[["h3_index", "center_lat", "center_lon",
                         "total_score", "score_tier",
                         "demand_score", "grid_score",
                         "competition_score", "zoning_score"]].copy()
    t10_display["h3_hex"] = t10_display["h3_index"].apply(lambda x: format(int(x), "x"))
    t10_display = t10_display.rename(columns={
        "h3_hex": "H3 Hex", "total_score": "Result", "score_tier": "Klasa",
        "demand_score": "Demand", "grid_score": "Network",
        "competition_score": "Konkurencja", "zoning_score": "Zagosp.",
        "center_lat": "Lat", "center_lon": "Lon",
    }).drop(columns=["h3_index"]).reset_index(drop=True)
    t10_display.index = t10_display.index + 1
    t10_display.index.name = "#"
    st.dateframe(t10_display, use_container_width=True)


# ═════════════════════════════════════════════════════════════════════════════
# MAPA LOKALIZACJI
# ═════════════════════════════════════════════════════════════════════════════
elif nav == "Map lokalizacji":
    section("Map scoringowa H3 — Szczecin district")
    info_tip("Kolor heksa odpowiada resultowi: zielony = wysoki, czerwony = niski. Kliknij heks, aby wybrać.")
    st.caption(
        f"Wyświetlono {len(filtered)} heksów (min. result ≥{min_score}, "
        f"klasy: {', '.join(tiers)})"
    )

    layers = []

    # H3 hexagons
    if len(filtered) > 0:
        filtered["color"] = filtered["total_score"].apply(_score_color)
        filtered["h3_hex"] = filtered["h3_index"].apply(lambda x: format(int(x), "x"))
        filtered["_tooltip"] = filtered.apply(
            lambda r: (
                f'<div style="font-family:Arial;padding:6px">'
                f'<b style="font-size:14px">Result: {r["total_score"]:.0f}/90</b> ({r["score_tier"]})<br>'
                f'Demand: {r["demand_score"]:.0f} | Network: {r["grid_score"]:.0f}<br>'
                f'Konkurencja: {r["competition_score"]:.0f} | Zagosp.: {r["zoning_score"]:.0f}<br>'
                f'POI: {r["poi_count"]:.0f} | Parking: {r["parking_count"]:.0f}<br>'
                f'Odl. GPZ: {r["dist_to_major_substation_m"]:.0f}m<br>'
                f'Odl. EV: {r["dist_to_nearest_ev_m"]:.0f}m<br>'
                f'Landuse: {r["landuse_types"]}</div>'
            ),
            axis=1,
        )
        hex_date = filtered[["h3_hex", "center_lat", "center_lon",
                             "total_score", "score_tier", "color",
                             "_tooltip"]].to_dict("records")
        layers.append(pdk.Layer(
            "H3HexagonLayer",
            date=hex_date,
            get_hexagon="h3_hex",
            get_fill_color="color",
            get_line_color=[255, 255, 255, 40],
            line_width_min_pixels=1,
            extruded=False,
            pickable=True,
            opacity=0.7,
        ))
        # Clickable center-point layer for hex selection
        # (H3HexagonLayer on_select may not return objects in all SiS versions)
        click_date = filtered[["h3_hex", "center_lat", "center_lon",
                               "total_score", "score_tier"]].to_dict("records")
        layers.append(pdk.Layer(
            "ScatterplotLayer",
            date=click_date,
            get_position=["center_lon", "center_lat"],
            get_radius=250,
            get_fill_color=[0, 0, 0, 1],
            pickable=True,
        ))

    # EV stations
    if show_ev and len(ev_df) > 0:
        ev_display = ev_df.copy()
        ev_display["_tooltip"] = ev_display.apply(
            lambda r: (
                f'<div style="font-family:Arial;padding:6px">'
                f'<b style="color:#00c8ff;font-size:14px">Station EV</b><br>'
                f'Operator: {r["operator"] or "—"}<br>'
                f'Złącza: {r["capacity"] or "?"}<br>'
                f'Power maks: {r["max_power_kw"] or "?"} kW<br>'
                f'{r["addr_street"] or ""}, {r["addr_city"] or ""}</div>'
            ),
            axis=1,
        )
        layers.append(pdk.Layer(
            "ScatterplotLayer",
            date=ev_display,
            get_position=["lon", "lat"],
            get_radius=120,
            get_fill_color=[0, 200, 255, 200],
            pickable=True,
        ))

    # GPZ substations
    if show_gpz and len(sub_df) > 0:
        sub_display = sub_df.copy()
        sub_display["_tooltip"] = sub_display.apply(
            lambda r: (
                f'<div style="font-family:Arial;padding:6px">'
                f'<b style="color:#ff8c00;font-size:14px">{r["name"] or "GPZ"}</b><br>'
                f'Napięcie: {r["voltage"]}<br>'
                f'Operator: {r["operator"] or "—"}<br>'
                f'Type: {r["substation_type"] or "—"}</div>'
            ),
            axis=1,
        )
        layers.append(pdk.Layer(
            "ScatterplotLayer",
            date=sub_display,
            get_position=["lon", "lat"],
            get_radius=200,
            get_fill_color=[255, 140, 0, 220],
            pickable=True,
        ))

    # Top 10 markers
    if show_top and len(top10) > 0:
        top_markers = top10.copy()
        top_markers["_tooltip"] = [
            f'<div style="font-family:Arial;padding:6px">'
            f'<b style="font-size:14px">#{i+1} Result: {r["total_score"]:.0f}</b></div>'
            for i, (_, r) in enumerate(top_markers.iterrows())
        ]
        layers.append(pdk.Layer(
            "ScatterplotLayer",
            date=top_markers,
            get_position=["center_lon", "center_lat"],
            get_radius=300,
            get_fill_color=[255, 255, 255, 180],
            get_line_color=[0, 255, 0, 255],
            line_width_min_pixels=3,
            styeared=True,
            filled=False,
            pickable=True,
        ))

    # Map tooltip
    tooltip = {"html": "{_tooltip}", "style": {"background": "#1a1a2e", "color": "#fff",
               "font-size": "12px", "border-radius": "6px", "padding": "0"}}

    deck = pdk.Deck(
        layers=layers,
        initial_view_state=pdk.ViewState(
            latitude=53.43, longitude=14.55, zoom=11, pitch=0,
        ),
        tooltip=tooltip,
        map_style="mapbox://styles/mapbox/dark-v11",
    )

    # Render map with hex selection support
    try:
        event = st.pydeck_chart(
            deck, on_select="rerun", selection_mode="single-object",
            key="ev_map", use_container_width=True,
        )
    except TypeeError:
        st.pydeck_chart(deck, use_container_width=True)
        event = None

    # Handle hex selection from map click
    map_selected = None
    if event is not None:
        try:
            sel = event.selection
            objects = sel.get("objects", {}) if isinstance(sel, dict) else getattr(sel, "objects", {})
            if isinstance(objects, dict):
                for layer_objects in objects.values():
                    if isinstance(layer_objects, list) and layer_objects:
                        obj = layer_objects[0]
                        if isinstance(obj, dict) and "h3_hex" in obj:
                            map_selected = obj
                            break
        except Exception:
            pass

    if map_selected:
        h3_hex = map_selected["h3_hex"]
        sel_lat = float(map_selected.get("center_lat", 53.43))
        sel_lon = float(map_selected.get("center_lon", 14.55))
        sel_score = float(map_selected.get("total_score", 0))
        sel_tier = map_selected.get("score_tier", "")
        # Look up site_note from the dateframe
        note_match = h3_df[h3_df["h3_index"] == int(h3_hex, 16)]
        sel_note = note_match.iloc[0]["site_note"] if len(note_match) > 0 and pd.notna(note_match.iloc[0]["site_note"]) else None
        st.session_state["selected_hex"] = {
            "h3_hex": h3_hex,
            "center_lat": sel_lat,
            "center_lon": sel_lon,
            "total_score": sel_score,
            "score_tier": sel_tier,
            "site_note": sel_note,
        }
        # Persist to SESSION_HEX for cross-tab access
        save_hex_selection(h3_hex, sel_lat, sel_lon, sel_score, sel_tier, sel_note)

    # Load hex from DB if nothing was just clicked on the map
    if not map_selected and "selected_hex" not in st.session_state:
        db_hex = get_latest_hex_selection()
        if db_hex:
            st.session_state["selected_hex"] = {
                "h3_hex": db_hex["H3_HEX"],
                "center_lat": float(db_hex["CENTER_LAT"]),
                "center_lon": float(db_hex["CENTER_LON"]),
                "total_score": float(db_hex["TOTAL_SCORE"]),
                "score_tier": db_hex["SCORE_TIER"],
                "site_note": db_hex.get("SITE_NOTE"),
            }

    # Show selected hex info panel
    sel_hex = st.session_state.get("selected_hex")
    if sel_hex:
        st.markdown("---")
        section("Wybrany heks H3")
        info_tip("Panel podsumowuje wybrany heks — kliknij na mapie lub w tabeli, aby zmienić wybór.")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("H3 Index", sel_hex["h3_hex"])
        c2.metric("Result", f"{sel_hex['total_score']:.0f}/90")
        c3.metric("Klasa", sel_hex["score_tier"])
        c4.metric("Pozycja", f"{sel_hex['center_lat']:.4f}N, {sel_hex['center_lon']:.4f}E")

        # Look up full details from dateframe
        match = h3_df[h3_df["h3_index"].apply(lambda x: format(int(x), "x")) == sel_hex["h3_hex"]]
        if not match.empty:
            r = match.iloc[0]
            note = r.get("site_note")
            if pd.notna(note) and note:
                st.warning(f"Note: {note}")
            st.markdown(
                f"Demand: **{r['demand_score']:.0f}**/30 | "
                f"Network: **{r['grid_score']:.0f}**/25 | "
                f"Konkurencja: **{r['competition_score']:.0f}**/20 | "
                f"Zagosp.: **{r['zoning_score']:.0f}**/15"
            )

        _lat, _lon = sel_hex['center_lat'], sel_hex['center_lon']
        gmap_url = f"https://www.google.com/maps/@{_lat},{_lon},500m/date=!3m1!1e3"
        geoportal_url = f"https://www.geoportal.gov.pl/map#tab-map:{_lon}/{_lat}/18/orto/osm"
        st.markdown(f"[Ortofoto — Google Maps]({gmap_url}) | [Ortofoto — Geoportal]({geoportal_url})")
        st.info("Przejdź do **Explorer lokalizacji** aby zobaczyć pełne data.")

    # Legend
    st.markdown(
        "<div style='display:flex;gap:16px;margin-top:8px;font-size:12px;color:#888;'>"
        "<span>EXCELLENT (≥70)</span>"
        "<span>GOOD (≥50)</span>"
        "<span>🟠 MODERATE (≥30)</span>"
        "<span>LOW (<30)</span>"
        "<span style='color:#00c8ff;'>● Station EV</span>"
        "<span style='color:#ff8c00;'>● GPZ 110kV+</span>"
        "<span style='color:#00ff00;'>○ Top 10</span>"
        "</div>",
        unsafe_allow_html=True,
    )


# ═════════════════════════════════════════════════════════════════════════════
# EXPLORER LOKALIZACJI
# ═════════════════════════════════════════════════════════════════════════════
elif nav == "Explorer lokalizacji":
    section("Top 10 rekomendowanych lokalizacji — szczegóły")
    info_tip("Kliknij wiersz tabeli, aby wybrać lokalizację do analizy szczegółowej poniżej.")
    st.caption("Kliknij wiersz w tabeli lub wybierz heks na mapie (zakładka Map lokalizacji)")

    top10_table = top10[[
        "h3_index", "center_lat", "center_lon",
        "total_score", "score_tier",
        "demand_score", "grid_score", "competition_score", "zoning_score",
        "poi_count", "parking_count",
        "dist_to_major_substation_m", "dist_to_nearest_ev_m",
        "landuse_types", "site_note",
    ]].reset_index(drop=True)
    top10_table["h3_hex"] = top10_table["h3_index"].apply(lambda x: format(int(x), "x"))

    display_cols = {
        "h3_hex": "H3 Hex", "total_score": "Result", "score_tier": "Klasa",
        "demand_score": "Demand", "grid_score": "Network",
        "competition_score": "Konkurencja", "zoning_score": "Zagosp.",
        "poi_count": "POI", "parking_count": "Parkingi",
        "dist_to_major_substation_m": "Odl. GPZ (m)",
        "dist_to_nearest_ev_m": "Odl. EV (m)",
        "landuse_types": "Landuse", "site_note": "Uwaga",
    }
    display_df = top10_table[list(display_cols.keys())].rename(columns=display_cols)
    display_df.index = display_df.index + 1
    display_df.index.name = "#"

    # Interactive table with row selection
    try:
        selection = st.dateframe(
            display_df, use_container_width=True,
            on_select="rerun", selection_mode="single-row",
            key="explorer_top10_sel",
        )
    except TypeeError:
        st.dateframe(display_df, use_container_width=True)
        selection = None

    # Handle table row click → update selected hex
    table_sel_idx = None
    try:
        if selection is not None and hasattr(selection, "selection"):
            sel_state = selection.selection
            if hasattr(sel_state, "rows") and sel_state.rows:
                table_sel_idx = sel_state.rows[0]
                row_date = top10_table.iloc[table_sel_idx]
                row_note = row_date.get("site_note") if pd.notna(row_date.get("site_note")) else None
                st.session_state["selected_hex"] = {
                    "h3_hex": row_date["h3_hex"],
                    "center_lat": float(row_date["center_lat"]),
                    "center_lon": float(row_date["center_lon"]),
                    "total_score": float(row_date["total_score"]),
                    "score_tier": row_date["score_tier"],
                    "site_note": row_note,
                }
                # Persist to SESSION_HEX for cross-tab access
                save_hex_selection(
                    row_date["h3_hex"], float(row_date["center_lat"]),
                    float(row_date["center_lon"]), float(row_date["total_score"]),
                    row_date["score_tier"], row_note,
                )
    except Exception:
        pass

    # Read latest hex from SESSION_HEX (DB-backed, survives tab switches)
    # Always load unless a table row was just clicked (table_sel_idx is set)
    if table_sel_idx is None:
        db_hex = get_latest_hex_selection()
        if db_hex:
            st.session_state["selected_hex"] = {
                "h3_hex": db_hex["H3_HEX"],
                "center_lat": float(db_hex["CENTER_LAT"]),
                "center_lon": float(db_hex["CENTER_LON"]),
                "total_score": float(db_hex["TOTAL_SCORE"]),
                "score_tier": db_hex["SCORE_TIER"],
                "site_note": db_hex.get("SITE_NOTE"),
            }

    # Determine which hex to show: table click > DB-backed > selectbox
    sel_hex = st.session_state.get("selected_hex")

    # If hex from map is in the filtered set, find its full date
    sel_row = None
    if sel_hex:
        match = filtered[filtered["h3_index"].apply(lambda x: format(int(x), "x")) == sel_hex["h3_hex"]]
        if not match.empty:
            sel_row = match.iloc[0]

    # Fallback: selectbox from top10
    section("Analiza szczegółowa lokalizacji")
    info_tip("Radar pokazuje znormalizowane resulti 4 czynników — im większe pole, tym lepsza lokalizacja.")
    options = [
        f"#{i+1} — {row['h3_hex']} (result: {row['total_score']:.0f}, {row['score_tier']})"
        for i, (_, row) in enumerate(top10_table.iterrows())
    ]

    # Pre-select index matching selected_hex if available
    default_idx = 0
    if sel_hex:
        matches = top10_table[top10_table["h3_hex"] == sel_hex.get("h3_hex", "")]
        if not matches.empty:
            default_idx = int(matches.index[0])

    if options:
        sel_idx = st.selectbox("Wybierz lokalizację", range(len(options)),
                               format_func=lambda i: options[i],
                               index=default_idx)
        sel_row_from_table = top10_table.iloc[sel_idx]

        # Use sel_row from map if it's NOT in top10, otherwise use the selectbox row
        if sel_row is None or sel_row["h3_index"] != sel_row_from_table["h3_index"]:
            sel_row = sel_row_from_table

        col_r, col_d = st.columns([1, 1], gap="medium")
        with col_r:
            fig = _radar_chart(sel_row, title=f"#{sel_idx+1} — {format(int(sel_row['h3_index']), 'x')}")
            st.plotly_chart(fig, use_container_width=True)

        h3_hex_str = format(int(sel_row['h3_index']), 'x')
        with col_d:
            st.markdown(f"""
| Parameter | Value |
|---|---|
| **H3 Hex** | `{h3_hex_str}` |
| **Pozycja** | {sel_row['center_lat']:.5f}N, {sel_row['center_lon']:.5f}E |
| **Total Score** | **{sel_row['total_score']:.1f}** / 90 |
| **Klasa** | {sel_row['score_tier']} |
| **Demand** | {sel_row['demand_score']:.0f} / 30 |
| **Net** | {sel_row['grid_score']:.0f} / 25 |
| **Konkurencja** | {sel_row['competition_score']:.0f} / 20 |
| **Zagospodarowanie** | {sel_row['zoning_score']:.0f} / 15 |
| **POI w heksie** | {sel_row['poi_count']:.0f} |
| **Parkingi** | {sel_row['parking_count']:.0f} |
| **Odl. do GPZ** | {sel_row['dist_to_major_substation_m']:.0f} m |
| **Odl. do stacji EV** | {sel_row['dist_to_nearest_ev_m']:.0f} m |
| **EV w promieniu 2 km** | {sel_row.get('ev_stations_within_2km', 'N/A')} |
| **Landuse** | {sel_row['landuse_types']} |
            """)
            note = sel_row.get("site_note")
            if pd.notna(note) and note:
                st.warning(f"Note: {note}")

        # Links: Google Maps + GUGiK ortofoto + ULDK
        lat, lon = float(sel_row['center_lat']), float(sel_row['center_lon'])
        link_cols = st.columns(3)
        with link_cols[0]:
            gmap_url = f"https://www.google.com/maps/@{lat},{lon},500m/date=!3m1!1e3"
            st.markdown(f"[Ortofoto — Google Maps]({gmap_url})")
        with link_cols[1]:
            ortho_url = f"https://mapy.geoportal.gov.pl/imap/Imgp_2.html?gpmap=gp0&pos={lon},{lat},18"
            geoportal_url = f"https://www.geoportal.gov.pl/map#tab-map:{lon}/{lat}/18/orto/osm"
            st.markdown(f"[Ortofoto — Geoportal]({geoportal_url})")
        with link_cols[2]:
            uldk_url = (
                f"https://uldk.gugik.gov.pl/"
                f"?request=GetParcelByXY"
                f"&xy={lon},{lat},4326"
                f"&result=teryt,parcel,region,commune,voivodeship,county"
                f"&srid=4326"
            )
            st.markdown(f"[Wyszukaj działkę (ULDK)]({uldk_url})")


# ═════════════════════════════════════════════════════════════════════════════
# PORÓWNANIE
# ═════════════════════════════════════════════════════════════════════════════
elif nav == "Comparison":
    section("Comparison lokalizacji")
    info_tip("Wybierz dwie lokalizacje z Top 20, aby porównać ich profile scoringowe.")
    st.caption("Wybierz dwie lokalizacje z Top 20, aby zobaczyć porównanie.")

    top20_table = top20[[
        "h3_index", "center_lat", "center_lon",
        "total_score", "score_tier",
        "demand_score", "grid_score", "competition_score", "zoning_score",
        "poi_count", "parking_count",
        "dist_to_major_substation_m", "dist_to_nearest_ev_m",
        "landuse_types",
    ]].reset_index(drop=True)
    top20_table["h3_hex"] = top20_table["h3_index"].apply(lambda x: format(int(x), "x"))

    options_20 = [
        f"#{i+1} — {row['h3_hex']} (result: {row['total_score']:.0f})"
        for i, (_, row) in enumerate(top20_table.iterrows())
    ]

    col_a, col_b = st.columns(2, gap="medium")
    with col_a:
        idx_a = st.selectbox("Lokalizacja A", range(len(options_20)),
                             format_func=lambda i: options_20[i], key="cmp_a")
    with col_b:
        default_b = min(1, len(options_20) - 1)
        idx_b = st.selectbox("Lokalizacja B", range(len(options_20)),
                             format_func=lambda i: options_20[i], key="cmp_b",
                             index=default_b)

    row_a = top20_table.iloc[idx_a]
    row_b = top20_table.iloc[idx_b]

    # Side-by-side radar
    col_ra, col_rb = st.columns(2, gap="medium")
    with col_ra:
        fig_a = _radar_chart(row_a, title=f"A: #{idx_a+1} ({row_a['total_score']:.0f} pkt)")
        st.plotly_chart(fig_a, use_container_width=True)
    with col_rb:
        fig_b = _radar_chart(row_b, title=f"B: #{idx_b+1} ({row_b['total_score']:.0f} pkt)")
        st.plotly_chart(fig_b, use_container_width=True)

    # External links for both locations
    def _location_links(row, label):
        lat, lon = float(row["center_lat"]), float(row["center_lon"])
        gmap = f"https://www.google.com/maps/@{lat},{lon},500m/date=!3m1!1e3"
        geoportal = f"https://www.geoportal.gov.pl/map#tab-map:{lon}/{lat}/18/orto/osm"
        uldk = (
            f"https://uldk.gugik.gov.pl/"
            f"?request=GetParcelByXY"
            f"&xy={lon},{lat},4326"
            f"&result=teryt,parcel,region,commune,voivodeship,county"
            f"&srid=4326"
        )
        st.markdown(
            f"**{label}** ({row['h3_hex']}): "
            f"[Ortofoto Google]({gmap}) | "
            f"[Ortofoto Geoportal]({geoportal}) | "
            f"[ULDK (działki)]({uldk})"
        )

    section("Linki zewnętrzne")
    info_tip("Kliknij link, aby otworzyć ortofoto lub wyszukać działkę w serwisie GUGiK.")
    _location_links(row_a, f"A (#{idx_a+1})")
    _location_links(row_b, f"B (#{idx_b+1})")

    # Delta table
    section("Comparison parametrów")
    info_tip("Delta (B-A) pokazuje różnicę — value dodatnia oznacza przewagę lokalizacji B.")
    params = [
        ("Result łączny",       "total_score",                 "pkt"),
        ("Demand",              "demand_score",                 "/ 30"),
        ("Network",               "grid_score",                   "/ 25"),
        ("Konkurencja",        "competition_score",             "/ 20"),
        ("Zagospodarowanie",   "zoning_score",                 "/ 15"),
        ("POI",                "poi_count",                     ""),
        ("Parkingi",           "parking_count",                 ""),
        ("Odl. GPZ",           "dist_to_major_substation_m",   "m"),
        ("Odl. EV",            "dist_to_nearest_ev_m",         "m"),
    ]
    rows = []
    for label, col, unit in params:
        va = float(row_a[col])
        vb = float(row_b[col])
        delta = vb - va
        rows.append({
            "Parametr": label,
            f"A (#{idx_a+1})": f"{va:.0f} {unit}".strip(),
            f"B (#{idx_b+1})": f"{vb:.0f} {unit}".strip(),
            "Delta (B-A)": f"{delta:+.0f}",
        })
    st.dateframe(pd.DateFrame(rows), use_container_width=True, hide_index=True)

    # Combined radar overlay
    section("Radar overlay")
    info_tip("Superimposed radars A (red) and B (blue) - the larger the field, the better the location.")
    cats = ["Demand", "Network", "Konkurencja", "Zagosp."]
    maxes = [30, 25, 20, 15]
    pcts_a = [float(row_a[c]) / m * 100 for c, m in
              zip(["demand_score", "grid_score", "competition_score", "zoning_score"], maxes)]
    pcts_b = [float(row_b[c]) / m * 100 for c, m in
              zip(["demand_score", "grid_score", "competition_score", "zoning_score"], maxes)]
    pcts_a.append(pcts_a[0])
    pcts_b.append(pcts_b[0])
    cats_closed = cats + [cats[0]]

    fig_cmp = go.Figure()
    fig_cmp.add_trace(go.Scatterpolar(
        r=pcts_a, theta=cats_closed, fill="toself", name=f"A (#{idx_a+1})",
        line=dict(color=ORLEN_RED, width=2),
        fillcolor="rgba(227,6,19,0.15)",
    ))
    fig_cmp.add_trace(go.Scatterpolar(
        r=pcts_b, theta=cats_closed, fill="toself", name=f"B (#{idx_b+1})",
        line=dict(color=ACCENT_BLUE, width=2),
        fillcolor="rgba(41,181,232,0.15)",
    ))
    fig_cmp.update_layout(
        polar=dict(
            bgcolor="#111",
            radialaxis=dict(visible=True, range=[0, 100],
                            tickfont=dict(size=10, color="#888")),
            angularaxis=dict(tickfont=dict(size=11, color="#ccc")),
        ),
        template="plotly_dark", paper_bgcolor="#0e1117",
        height=360, margin=dict(t=40, b=20, l=60, r=60),
        legend=dict(orientation="h", y=1.08),
    )
    st.plotly_chart(fig_cmp, use_container_width=True)
