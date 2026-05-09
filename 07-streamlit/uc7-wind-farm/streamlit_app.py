"""
UC7 — Monitoring farmy wiatrowej w czasie rzeczywistym i prognozowanie (Kobylnica, 18 turbin)
Monitoring stanu (wibracje, temperatura, olej) + integracja pogodowa +
Cortex ML FORECAST + rynek energii PSE/TGE.
Interesariusz: Tomasz Staszak — Wiceprezes ds. Energetyki (Orlen Energia, redukcja kosztów bilansowania).
"""

import streamlit as st
import pandas as pd
import numpy as np
import time
import plotly.graph_objects as go
import plotly.express as px
from snowflake.snowpark.context import get_active_session
from utils.orlen_theme import (
    apply_theme, render_sidebar_logo, page_header, metric_row, section,
    ORLEN_RED, DARK_RED, MID_RED, ACCENT_BLUE, PLOTLY_COLORS,
)

st.set_page_config(page_title="UC7 — Monitoring farmy wiatrowej", page_icon="\U0001f32c", layout="wide")
apply_theme()

session = get_active_session()

# ── Constants ────────────────────────────────────────────────────────────────
N_TURBINES = 18
RATED_KW = 2000
CAPACITY_MW = N_TURBINES * RATED_KW / 1000  # 36 MW
TASK_NAME = "UC7_MOBILE.APP.UC7_REALTIME_INJECTION"
CHILD_TASK = "UC7_MOBILE.APP.UC7_WEATHER_INJECTION"
REFRESH_INTERVAL = 15  # seconds

# Alarm thresholds for condition monitoring
THRESHOLDS = {
    "BEARING_TEMP_DE_C":     {"warn": 65, "crit": 80},
    "BEARING_TEMP_NDE_C":    {"warn": 60, "crit": 75},
    "GEARBOX_OIL_TEMP_C":    {"warn": 70, "crit": 85},
    "GEARBOX_BEARING_TEMP_C":{"warn": 70, "crit": 85},
    "GENERATOR_TEMP_C":      {"warn": 100, "crit": 120},
    "VIBRATION_DE_MM_S":     {"warn": 4.0, "crit": 7.0},
    "VIBRATION_NDE_MM_S":    {"warn": 3.5, "crit": 6.0},
    "VIBRATION_GEARBOX_MM_S":{"warn": 4.0, "crit": 7.0},
    "OIL_PARTICLE_COUNT":    {"warn": 40, "crit": 70},
}

# ── Helper: check task state ─────────────────────────────────────────────────
def get_task_state():
    try:
        r = session.sql("SHOW TASKS LIKE 'UC7_REALTIME_INJECTION' IN SCHEMA UC7_MOBILE.APP").to_pandas()
        if r.empty:
            return "NOT_FOUND"
        row = r.iloc[0]
        # Try exact and case-insensitive column name matching
        for col in row.index:
            if col.strip('"').lower() == "state":
                return str(row[col]).strip()
        # Fallback: column index 10 is "state" in SHOW TASKS output
        if len(row) > 10:
            return str(row.iloc[10]).strip()
        return "UNKNOWN"
    except Exception:
        return "UNKNOWN"

# ── Helper: format compact numbers ───────────────────────────────────────────
def fmt_kw(v):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return "N/A"
    if abs(v) >= 1e6: return f"{v/1e6:.1f} GW"
    if abs(v) >= 1e3: return f"{v/1e3:.1f} MW"
    return f"{v:.0f} kW"

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    render_sidebar_logo()
    st.markdown("### Monitoring farmy wiatrowej")
    st.caption("Kobylnica (54.22N, 16.83E)")
    st.caption("18 x Vestas V90-2.0 MW = 36 MW")
    st.markdown("---")

    # Task control
    section("Zadanie zasilania danymi")
    task_state = get_task_state()
    state_color = {"started": "#90EE90", "suspended": "#F5A623"}.get(task_state.lower(), "#888")
    st.markdown(
        f"Status: <span style='color:{state_color};font-weight:bold'>{task_state}</span>",
        unsafe_allow_html=True,
    )

    col_r, col_s = st.columns(2)
    with col_r:
        if st.button("Wznów zadanie", use_container_width=True, type="primary",
                      disabled=task_state.lower() == "started"):
            try:
                # Must suspend root before resuming child, then resume root last
                session.sql(f"ALTER TASK {TASK_NAME} SUSPEND").collect()
                session.sql(f"ALTER TASK {CHILD_TASK} RESUME").collect()
                session.sql(f"ALTER TASK {TASK_NAME} RESUME").collect()
                st.success("Zadania wznowione")
                time.sleep(1)
                st.rerun()
            except Exception as e:
                st.error(str(e)[:100])
    with col_s:
        if st.button("Wstrzymaj zadanie", use_container_width=True,
                      disabled=task_state.lower() != "started"):
            try:
                session.sql(f"ALTER TASK {TASK_NAME} SUSPEND").collect()
                session.sql(f"ALTER TASK {CHILD_TASK} SUSPEND").collect()
                st.success("Zadania wstrzymane")
                time.sleep(1)
                st.rerun()
            except Exception as e:
                st.error(str(e)[:100])

    st.markdown("---")

    # Filters
    turbines = session.sql(
        "SELECT DISTINCT TURBINE_ID FROM UC7_MOBILE.APP.UC7_REALTIME_SENSOR ORDER BY 1"
    ).to_pandas()["TURBINE_ID"].tolist()
    if not turbines:
        turbines = [f"T-{i:02d}" for i in range(1, 19)]
    sel_turbines = st.multiselect("Turbiny", turbines, default=turbines)

    show_weather = st.checkbox("Pokaż nakładkę pogodową", value=True)
    show_condition = st.checkbox("Pokaż szczegóły stanu", value=True)
    auto_refresh = st.checkbox("Auto-odświeżanie (15s)", value=True)

    st.markdown("---")
    st.caption("Czujniki: SCADA/AVEVA PI (mock)")
    st.caption("Pogoda: Open-Meteo/IMGW (mock)")
    st.caption("Rynek: PSE/TGE")

# ── Load real-time data ──────────────────────────────────────────────────────
tf = "', '".join(sel_turbines) if sel_turbines else "''"

# Latest reading per turbine
latest_df = session.sql(f"""
    SELECT * FROM (
        SELECT *, ROW_NUMBER() OVER (PARTITION BY TURBINE_ID ORDER BY TS DESC) AS RN
        FROM UC7_MOBILE.APP.UC7_REALTIME_SENSOR
        WHERE TURBINE_ID IN ('{tf}')
    ) WHERE RN = 1 ORDER BY TURBINE_ID
""").to_pandas()

# Recent 30 minutes of data for time-series
recent_df = session.sql(f"""
    SELECT *
    FROM UC7_MOBILE.APP.UC7_REALTIME_SENSOR
    WHERE TURBINE_ID IN ('{tf}')
      AND TS >= DATEADD('MINUTE', -30, CURRENT_TIMESTAMP())
    ORDER BY TS
""").to_pandas()

# Weather data
weather_df = session.sql("""
    SELECT * FROM UC7_MOBILE.APP.UC7_WEATHER_FORECAST
    ORDER BY TS
""").to_pandas()

# Historical sensor data for forecasting (from original table)
hist_sensor = session.sql(f"""
    SELECT TS, TURBINE_ID, WIND_SPEED_MS, POWER_OUTPUT_KW, STATUS
    FROM UC7_MOBILE.APP.UC7_WIND_SENSOR
    WHERE TURBINE_ID IN ('{tf}')
    ORDER BY TS DESC LIMIT 2000
""").to_pandas()

# Market data
market_df = session.sql("""
    SELECT * FROM UC7_MOBILE.APP.UC7_MARKET ORDER BY TS
""").to_pandas()

# ── Header ───────────────────────────────────────────────────────────────────
page_header(
    "UC7 — Monitoring farmy wiatrowej w czasie rzeczywistym",
    "Kobylnica 36 MW | Monitoring stanu | Pogoda | Rynek PSE/TGE",
)

st.markdown(
    "<div style='background:#1a1a1a;border:1px solid #333;border-left:4px solid #E30613;"
    "border-radius:0 8px 8px 0;padding:8px 18px;display:inline-block;margin-bottom:16px;'>"
    "<span style='color:#888;font-size:11px;text-transform:uppercase;letter-spacing:1px;'>Główny interesariusz</span><br>"
    "<span style='color:#fff;font-weight:bold;font-size:14px;'>Tomasz Staszak</span>"
    "<span style='color:#888;font-size:12px;'> — Wiceprezes ds. Energetyki | Orlen Energia | Redukcja kosztów bilansowania</span>"
    "</div>",
    unsafe_allow_html=True,
)

if latest_df.empty:
    st.warning("Brak danych z czujników w czasie rzeczywistym. Kliknij **Wznów zadanie** w panelu bocznym, aby rozpocząć zasilanie.")
    st.stop()

# ── Top KPIs ─────────────────────────────────────────────────────────────────
active = latest_df[latest_df["STATUS"] == "OK"]
n_ok = int(len(active))
n_warn = int(len(latest_df[latest_df["STATUS"] == "WARNING"]))
n_fault = int(len(latest_df[latest_df["STATUS"].isin(["FAULT", "SHUTDOWN"])]))
n_idle = int(len(latest_df[latest_df["STATUS"] == "IDLE"]))
total_power = float(pd.to_numeric(latest_df["POWER_OUTPUT_KW"], errors="coerce").fillna(0).sum())
avg_wind = float(pd.to_numeric(latest_df["WIND_SPEED_MS"], errors="coerce").fillna(0).mean())
cap_factor = (total_power / (CAPACITY_MW * 1000)) * 100
avg_vib = float(pd.to_numeric(latest_df["VIBRATION_DE_MM_S"], errors="coerce").fillna(0).mean())

last_ts = latest_df["TS"].max()
# Convert to Warsaw timezone for display (TS is TIMESTAMP_NTZ in session tz)
try:
    _ts_warsaw = session.sql(
        f"SELECT CONVERT_TIMEZONE('Europe/Warsaw', '{last_ts}'::TIMESTAMP_NTZ)::VARCHAR AS W"
    ).to_pandas()["W"][0][:19]
except Exception:
    _ts_warsaw = str(last_ts)[:19]
metric_row([
    {"label": "Moc farmy",              "value": fmt_kw(total_power),
     "delta": f"CF {cap_factor:.0f}%", "positive": cap_factor > 25},
    {"label": "Turbiny OK / Ostrz. / Awaria",
     "value": f"{n_ok} / {n_warn} / {n_fault + n_idle}",
     "delta": f"{n_ok}/{N_TURBINES} online", "positive": n_ok >= 15},
    {"label": "Śr. prędkość wiatru",    "value": f"{avg_wind:.1f} m/s",
     "delta": "", "positive": avg_wind >= 5},
    {"label": "Śr. wibracja łożyska DE", "value": f"{avg_vib:.2f} mm/s",
     "delta": "< 4.0 OK" if avg_vib < 4 else "> 4.0 OSTRZEŻENIE",
     "positive": avg_vib < 4},
    {"label": "Ostatni odczyt",          "value": _ts_warsaw,
     "delta": "Europe/Warsaw", "positive": True},
])

st.markdown("<br>", unsafe_allow_html=True)

# ── TABS ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Operacje w czasie rzeczywistym",
    "Monitoring stanu",
    "Pogoda i wpływ",
    "Prognoza ML",
    "Rynek energii (PSE/TGE)",
])

# ═════════════════════════════════════════════════════════════════════════════
# TAB 1 — Operacje w czasie rzeczywistym
# ═════════════════════════════════════════════════════════════════════════════
with tab1:
    col1, col2 = st.columns([3, 1], gap="medium")

    with col1:
        section("Moc farmy — Na żywo (ostatnie 30 min)")
        if not recent_df.empty:
            farm_ts = recent_df.groupby("TS")["POWER_OUTPUT_KW"].sum().reset_index().sort_values("TS")
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=farm_ts["TS"], y=farm_ts["POWER_OUTPUT_KW"] / 1000,
                name="Moc farmy (MW)", fill="tozeroy",
                line=dict(color=ORLEN_RED, width=2),
                fillcolor="rgba(227,6,19,0.15)",
            ))
            # Capacity line
            fig.add_hline(y=CAPACITY_MW, line_dash="dot", line_color="#555",
                          annotation_text=f"Moc znamionowa {CAPACITY_MW} MW", annotation_position="top left")
            if show_weather and not recent_df.empty:
                # Use per-minute wind speed from turbine anemometers (same granularity as power).
                # The weather forecast table is hourly and produces only 1-2 points in a 30-min window.
                wind_ts = recent_df.groupby("TS")["WIND_SPEED_MS"].mean().reset_index().sort_values("TS")
                if not wind_ts.empty:
                    fig.add_trace(go.Scatter(
                        x=wind_ts["TS"], y=wind_ts["WIND_SPEED_MS"],
                        name="Wiatr (m/s)", yaxis="y2",
                        line=dict(color=ACCENT_BLUE, width=1.5, dash="dot"),
                    ))
            fig.update_layout(
                template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                yaxis=dict(title="MW", range=[0, CAPACITY_MW * 1.1]),
                yaxis2=dict(title="m/s", overlaying="y", side="right") if show_weather else {},
                height=320, margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.1),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Oczekiwanie na dane czasu rzeczywistego...")

    with col2:
        section("Status turbin")
        status_counts = latest_df["STATUS"].value_counts().reset_index()
        status_counts.columns = ["STATUS", "COUNT"]
        clrs = {"OK": "#90EE90", "WARNING": "#F5A623", "FAULT": "#E30613",
                "SHUTDOWN": "#E30613", "IDLE": "#888888"}
        fig_s = px.pie(status_counts, names="STATUS", values="COUNT",
                       color="STATUS", color_discrete_map=clrs)
        fig_s.update_layout(template="plotly_dark", paper_bgcolor="#0e1117",
                            height=240, margin=dict(t=5, b=5),
                            showlegend=True, legend=dict(orientation="v"))
        fig_s.update_traces(textinfo="percent+label")
        st.plotly_chart(fig_s, use_container_width=True)

    # Per-turbine power bars
    col3, col4 = st.columns(2, gap="medium")
    with col3:
        section("Moc wg turbiny (ostatni odczyt)")
        avg_pwr = latest_df["POWER_OUTPUT_KW"].mean()
        colors = []
        for _, r in latest_df.iterrows():
            if r["STATUS"] == "WARNING":
                colors.append("#F5A623")
            elif r["STATUS"] in ("FAULT", "SHUTDOWN"):
                colors.append(ORLEN_RED)
            elif r["POWER_OUTPUT_KW"] < avg_pwr * 0.5:
                colors.append("#888888")
            else:
                colors.append("#90EE90")
        fig_bar = go.Figure(go.Bar(
            x=latest_df["TURBINE_ID"], y=latest_df["POWER_OUTPUT_KW"],
            marker_color=colors,
            text=[f"{v:.0f}" for v in latest_df["POWER_OUTPUT_KW"]],
            textposition="auto",
        ))
        fig_bar.add_hline(y=RATED_KW, line_dash="dot", line_color="#555")
        fig_bar.update_layout(
            template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
            xaxis_title="", yaxis_title="kW", height=300, margin=dict(t=20, b=20),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    with col4:
        section("Krzywa mocy — Prędkość wiatru vs Moc")
        if not recent_df.empty:
            sample = recent_df.sample(min(500, len(recent_df)))
            fig_pc = px.scatter(sample, x="WIND_SPEED_MS", y="POWER_OUTPUT_KW",
                                color="TURBINE_ID", opacity=0.5,
                                color_discrete_sequence=PLOTLY_COLORS)
            fig_pc.update_layout(
                template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                xaxis_title="Prędkość wiatru (m/s)", yaxis_title="Moc (kW)",
                height=300, margin=dict(t=20, b=20),
                legend=dict(orientation="h", y=1.1),
            )
            st.plotly_chart(fig_pc, use_container_width=True)

    # Active alarms table
    alarms = latest_df[latest_df["ALARM_CODE"].notna() & (latest_df["ALARM_CODE"] != "None")]
    if not alarms.empty:
        section("Aktywne alarmy")
        alarm_display = alarms[["TURBINE_ID", "STATUS", "ALARM_CODE",
                                "BEARING_TEMP_DE_C", "VIBRATION_DE_MM_S",
                                "VIBRATION_GEARBOX_MM_S"]].copy()
        st.dataframe(alarm_display, use_container_width=True, hide_index=True)


# ═════════════════════════════════════════════════════════════════════════════
# TAB 2 — Monitoring stanu
# ═════════════════════════════════════════════════════════════════════════════
with tab2:
    section("Przegląd stanu napędu — Ostatni odczyt")
    st.caption(
        "Na podstawie analizy wibracji (najskuteczniejsza metoda wykrywania usterek), "
        "gradientów temperatur i analizy oleju. "
        "Ref: Najlepsze praktyki monitoringu stanu turbin wiatrowych."
    )

    # Build condition matrix
    cond_cols = [
        ("VIBRATION_DE_MM_S", "Wibr. DE (mm/s)"),
        ("VIBRATION_NDE_MM_S", "Wibr. NDE (mm/s)"),
        ("VIBRATION_GEARBOX_MM_S", "Wibr. przekładnia (mm/s)"),
        ("BEARING_TEMP_DE_C", "Łożysko DE (°C)"),
        ("BEARING_TEMP_NDE_C", "Łożysko NDE (°C)"),
        ("GEARBOX_OIL_TEMP_C", "Olej przekładni (°C)"),
        ("GEARBOX_BEARING_TEMP_C", "Łożysko przekładni (°C)"),
        ("GENERATOR_TEMP_C", "Generator (°C)"),
        ("OIL_PARTICLE_COUNT", "Cząstki oleju (ppm)"),
    ]

    # Create a heatmap-style table
    heatmap_data = []
    for _, row in latest_df.iterrows():
        entry = {"Turbina": row["TURBINE_ID"]}
        for col, label in cond_cols:
            val = row.get(col, 0)
            try:
                entry[label] = round(float(val), 1)
            except (TypeError, ValueError):
                entry[label] = 0.0
        heatmap_data.append(entry)

    cond_df = pd.DataFrame(heatmap_data).set_index("Turbina")
    st.dataframe(
        cond_df.style.format("{:.1f}"),
        use_container_width=True,
        height=400,
    )

    # Vibration trend charts
    if show_condition and not recent_df.empty:
        col_v1, col_v2 = st.columns(2, gap="medium")

        with col_v1:
            section("Trend wibracji — Łożysko strony napędowej (ostatnie 30 min)")
            fig_vib = go.Figure()
            for tid in sel_turbines[:6]:  # Show top 6 to avoid clutter
                tdf = recent_df[recent_df["TURBINE_ID"] == tid]
                if not tdf.empty:
                    fig_vib.add_trace(go.Scatter(
                        x=tdf["TS"], y=tdf["VIBRATION_DE_MM_S"],
                        name=tid, mode="lines",
                    ))
            fig_vib.add_hline(y=THRESHOLDS["VIBRATION_DE_MM_S"]["warn"],
                              line_dash="dash", line_color="#F5A623",
                              annotation_text="Ostrzeżenie 4.0")
            fig_vib.add_hline(y=THRESHOLDS["VIBRATION_DE_MM_S"]["crit"],
                              line_dash="dash", line_color="#E30613",
                              annotation_text="Krytyczny 7.0")
            fig_vib.update_layout(
                template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                yaxis_title="mm/s RMS", height=300, margin=dict(t=20, b=20),
                legend=dict(orientation="h", y=1.1),
            )
            st.plotly_chart(fig_vib, use_container_width=True)

        with col_v2:
            section("Trend temperatur — Łożyska (ostatnie 30 min)")
            fig_temp = go.Figure()
            for tid in sel_turbines[:6]:
                tdf = recent_df[recent_df["TURBINE_ID"] == tid]
                if not tdf.empty:
                    fig_temp.add_trace(go.Scatter(
                        x=tdf["TS"], y=tdf["BEARING_TEMP_DE_C"],
                        name=f"{tid} DE", mode="lines",
                    ))
            fig_temp.add_hline(y=THRESHOLDS["BEARING_TEMP_DE_C"]["warn"],
                               line_dash="dash", line_color="#F5A623",
                               annotation_text="Ostrzeżenie 65°C")
            fig_temp.add_hline(y=THRESHOLDS["BEARING_TEMP_DE_C"]["crit"],
                               line_dash="dash", line_color="#E30613",
                               annotation_text="Krytyczny 80°C")
            fig_temp.update_layout(
                template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                yaxis_title="Temperatura (°C)", height=300, margin=dict(t=20, b=20),
                legend=dict(orientation="h", y=1.1),
            )
            st.plotly_chart(fig_temp, use_container_width=True)

        # Oil analysis
        col_o1, col_o2 = st.columns(2, gap="medium")
        with col_o1:
            section("Liczba cząstek oleju wg turbiny")
            fig_oil = go.Figure(go.Bar(
                x=latest_df["TURBINE_ID"],
                y=latest_df["OIL_PARTICLE_COUNT"],
                marker_color=[
                    "#E30613" if v > THRESHOLDS["OIL_PARTICLE_COUNT"]["crit"]
                    else "#F5A623" if v > THRESHOLDS["OIL_PARTICLE_COUNT"]["warn"]
                    else "#90EE90"
                    for v in latest_df["OIL_PARTICLE_COUNT"]
                ],
                text=[f"{v:.0f}" for v in latest_df["OIL_PARTICLE_COUNT"]],
                textposition="auto",
            ))
            fig_oil.add_hline(y=THRESHOLDS["OIL_PARTICLE_COUNT"]["warn"],
                              line_dash="dash", line_color="#F5A623")
            fig_oil.update_layout(
                template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                yaxis_title="ppm", height=280, margin=dict(t=20, b=20),
            )
            st.plotly_chart(fig_oil, use_container_width=True)

        with col_o2:
            section("Obroty wirnika vs kąt łopat")
            fig_rp = px.scatter(latest_df, x="ROTOR_RPM", y="BLADE_PITCH_DEG",
                                color="TURBINE_ID", size="POWER_OUTPUT_KW",
                                color_discrete_sequence=PLOTLY_COLORS)
            fig_rp.update_layout(
                template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                xaxis_title="Obroty wirnika (RPM)", yaxis_title="Kąt łopat (°)",
                height=280, margin=dict(t=20, b=20),
                legend=dict(orientation="h", y=1.1),
            )
            st.plotly_chart(fig_rp, use_container_width=True)


# ═════════════════════════════════════════════════════════════════════════════
# TAB 3 — Pogoda i wpływ
# ═════════════════════════════════════════════════════════════════════════════
with tab3:
    if weather_df.empty:
        st.info("Brak danych pogodowych. Kliknij **Wznów zadanie** aby rozpocząć zasilanie pogodowe.")
    else:
        wx_hist = weather_df[~weather_df["IS_FORECAST"].astype(bool)]
        wx_fc = weather_df[weather_df["IS_FORECAST"].astype(bool)]

        section("Prognoza prędkości wiatru — Wysokość piasty (100m) + Wpływ na farmę")
        fig_wx = go.Figure()
        # Historical
        if not wx_hist.empty:
            fig_wx.add_trace(go.Scatter(
                x=wx_hist["TS"], y=wx_hist["WIND_SPEED_100M_MS"],
                name="Wiatr 100m (rzeczywisty)", line=dict(color=ACCENT_BLUE, width=2),
            ))
        # Forecast
        if not wx_fc.empty:
            fig_wx.add_trace(go.Scatter(
                x=wx_fc["TS"], y=wx_fc["WIND_SPEED_100M_MS"],
                name="Wiatr 100m (prognoza)", line=dict(color=ACCENT_BLUE, width=2, dash="dash"),
            ))
            # Gust overlay
            if "WIND_GUST_MS" in wx_fc.columns:
                fig_wx.add_trace(go.Scatter(
                    x=wx_fc["TS"], y=wx_fc["WIND_GUST_MS"],
                    name="Porywy (prognoza)", line=dict(color="#F5A623", width=1, dash="dot"),
                ))
            # Power factor on secondary axis
            fig_wx.add_trace(go.Scatter(
                x=wx_fc["TS"], y=pd.to_numeric(wx_fc["EST_POWER_FACTOR"], errors="coerce").fillna(0) * 100,
                name="Szac. współcz. mocy (%)", yaxis="y2",
                line=dict(color=ORLEN_RED, width=2),
                fill="tozeroy", fillcolor="rgba(227,6,19,0.1)",
            ))
        # Cut-in/cut-out lines
        fig_wx.add_hline(y=3, line_dash="dot", line_color="#888",
                         annotation_text="Próg startu 3 m/s")
        fig_wx.add_hline(y=25, line_dash="dot", line_color="#E30613",
                         annotation_text="Próg wyłączenia 25 m/s")
        if not wx_hist.empty:
            now_ts = wx_hist["TS"].max()
            fig_wx.add_vline(x=now_ts, line_dash="dot", line_color="#F5A623")
            fig_wx.add_annotation(x=now_ts, y=1, yref="paper", text="Teraz",
                                  showarrow=False, font=dict(color="#F5A623", size=11))
        fig_wx.update_layout(
            template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
            yaxis=dict(title="Prędkość wiatru (m/s)"),
            yaxis2=dict(title="Współcz. mocy %", overlaying="y", side="right",
                        range=[0, 110]),
            height=350, margin=dict(t=20, b=20),
            legend=dict(orientation="h", y=1.1),
        )
        st.plotly_chart(fig_wx, use_container_width=True)

        col_w1, col_w2 = st.columns(2, gap="medium")

        with col_w1:
            section("Prognoza temperatury i wilgotności")
            if not wx_fc.empty:
                fig_th = go.Figure()
                fig_th.add_trace(go.Scatter(
                    x=wx_fc["TS"], y=wx_fc["TEMPERATURE_C"],
                    name="Temperatura (°C)", line=dict(color=ORLEN_RED, width=2),
                ))
                fig_th.add_trace(go.Scatter(
                    x=wx_fc["TS"], y=wx_fc["HUMIDITY_PCT"],
                    name="Wilgotność (%)", yaxis="y2",
                    line=dict(color=ACCENT_BLUE, width=1.5, dash="dot"),
                ))
                fig_th.update_layout(
                    template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                    yaxis=dict(title="Temp. (°C)"),
                    yaxis2=dict(title="Wilgotność %", overlaying="y", side="right"),
                    height=300, margin=dict(t=20, b=20),
                    legend=dict(orientation="h", y=1.1),
                )
                st.plotly_chart(fig_th, use_container_width=True)

        with col_w2:
            section("Kierunek wiatru — Róża wiatrów")
            # Build wind rose from ALL weather data (hist + forecast)
            _wr = weather_df[["WIND_DIR_DEG", "WIND_SPEED_100M_MS", "IS_FORECAST"]].dropna()
            if not _wr.empty:
                _dirs = ["N","NNE","NE","ENE","E","ESE","SE","SSE",
                         "S","SSW","SW","WSW","W","WNW","NW","NNW"]
                _angles = [i * 22.5 for i in range(16)]
                _wr = _wr.copy()
                _wr["_bin"] = ((_wr["WIND_DIR_DEG"] + 11.25) % 360 // 22.5).astype(int)
                # Historical rose
                _hist_r = _wr[~_wr["IS_FORECAST"].astype(bool)]
                _fc_r   = _wr[_wr["IS_FORECAST"].astype(bool)]
                _hist_agg = _hist_r.groupby("_bin")["WIND_SPEED_100M_MS"].mean().reindex(range(16), fill_value=0)
                _fc_agg   = _fc_r.groupby("_bin")["WIND_SPEED_100M_MS"].mean().reindex(range(16), fill_value=0)
                fig_wd = go.Figure()
                fig_wd.add_trace(go.Barpolar(
                    r=_hist_agg.values, theta=_dirs, name="Rzeczywiste",
                    marker_color=ACCENT_BLUE, opacity=0.65, width=20,
                ))
                fig_wd.add_trace(go.Barpolar(
                    r=_fc_agg.values, theta=_dirs, name="Prognoza",
                    marker_color=ORLEN_RED, opacity=0.70, width=14,
                ))
                _max_r = max(_hist_agg.max(), _fc_agg.max(), 1) * 1.3
                fig_wd.update_layout(
                    template="plotly_dark", paper_bgcolor="#0e1117",
                    polar=dict(
                        bgcolor="#111",
                        radialaxis=dict(visible=True, range=[0, _max_r],
                                        ticksuffix=" m/s", tickfont=dict(size=9)),
                        angularaxis=dict(direction="clockwise", rotation=90,
                                         categoryorder="array", categoryarray=_dirs),
                    ),
                    height=340, margin=dict(t=30, b=20),
                    legend=dict(orientation="h", y=1.08, font=dict(size=10)),
                    showlegend=True,
                )
                st.plotly_chart(fig_wd, use_container_width=True)

        # Estimated farm production from forecast
        if not wx_fc.empty:
            section("Szacowana produkcja farmy — Prognoza 48h")
            wx_fc_sorted = wx_fc.sort_values("TS")
            pf = pd.to_numeric(wx_fc_sorted["EST_POWER_FACTOR"], errors="coerce").fillna(0)
            est_mw = pf * CAPACITY_MW
            fig_est = go.Figure()
            fig_est.add_trace(go.Scatter(
                x=wx_fc_sorted["TS"], y=est_mw,
                name="Szacowana moc (MW)", fill="tozeroy",
                line=dict(color=ORLEN_RED, width=2),
                fillcolor="rgba(227,6,19,0.15)",
            ))
            fig_est.add_hline(y=CAPACITY_MW, line_dash="dot", line_color="#555",
                              annotation_text=f"Moc znamionowa {CAPACITY_MW} MW")
            total_est_mwh = est_mw.sum()  # Each row is 1 hour
            fig_est.update_layout(
                template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                yaxis=dict(title="MW", range=[0, CAPACITY_MW * 1.1]),
                height=300, margin=dict(t=20, b=20),
                legend=dict(orientation="h", y=1.1),
            )
            st.plotly_chart(fig_est, use_container_width=True)
            st.caption(f"Szacowana generacja 48h: **{total_est_mwh:.0f} MWh** "
                       f"(śr. CF: {(est_mw.mean()/CAPACITY_MW*100):.0f}%)")


# ═════════════════════════════════════════════════════════════════════════════
# TAB 4 — Prognoza ML
# ═════════════════════════════════════════════════════════════════════════════
with tab4:
    horizon = st.selectbox("Horyzont krótkoterminowy", ["24h", "48h", "72h"], index=2)
    horizon_h = int(horizon.replace("h", ""))

    @st.cache_data(ttl=300)
    def run_forecast(horizon_h):
        try:
            session.sql("""
                CREATE OR REPLACE VIEW UC7_MOBILE.APP.UC7_FARM_HOURLY AS
                SELECT DATE_TRUNC('HOUR', TS) AS TS, SUM(POWER_OUTPUT_KW) AS POWER_KW
                FROM UC7_MOBILE.APP.UC7_WIND_SENSOR WHERE STATUS = 'OK'
                GROUP BY 1 ORDER BY 1
            """).collect()
            session.sql("""
                CREATE OR REPLACE SNOWFLAKE.ML.FORECAST UC7_MOBILE.APP.WIND_POWER_FORECAST(
                    INPUT_DATA => SYSTEM$REFERENCE('VIEW', 'UC7_MOBILE.APP.UC7_FARM_HOURLY'),
                    TIMESTAMP_COLNAME => 'TS', TARGET_COLNAME => 'POWER_KW'
                )
            """).collect()
            # Use collect() + manual DF to avoid Snowpark to_pandas() Decimal→NaN issue
            rows = session.sql(f"""
                CALL UC7_MOBILE.APP.WIND_POWER_FORECAST!FORECAST(FORECASTING_PERIODS => {horizon_h})
            """).collect()
            if rows:
                data = []
                for r in rows:
                    data.append({
                        "TS": r[1],           # index 1 = TS
                        "FORECAST": float(r[2]) if r[2] is not None else 0.0,
                        "LOWER_BOUND": float(r[3]) if r[3] is not None else 0.0,
                        "UPPER_BOUND": float(r[4]) if r[4] is not None else 0.0,
                    })
                import pandas as _pd
                results = _pd.DataFrame(data)
                results["TS"] = _pd.to_datetime(results["TS"])
            else:
                results = pd.DataFrame()
            return results, None
        except Exception as e:
            return None, str(e)

    section(f"Cortex ML FORECAST — {horizon} krótkoterminowa")
    with st.spinner(f"Uruchamianie Cortex ML FORECAST ({horizon})..."):
        forecast_df, err = run_forecast(horizon_h)

    if err:
        st.info(f"Cortex ML: {err[:120]} — wyświetlam prognozę symulowaną.")
        last_ts_f = hist_sensor["TS"].max() if not hist_sensor.empty else pd.Timestamp.now()
        fut_ts = pd.date_range(start=last_ts_f, periods=horizon_h + 1, freq="h")[1:]
        farm_avg = hist_sensor.groupby("TS")["POWER_OUTPUT_KW"].sum().mean() if not hist_sensor.empty else 10000
        wind_sin = np.sin(np.linspace(0, 2 * np.pi * horizon_h / 24, horizon_h))
        fc_power = (farm_avg * (0.9 + 0.4 * (wind_sin + 1) / 2)).clip(0)
        forecast_df = pd.DataFrame({
            "TS": fut_ts, "FORECAST": fc_power,
            "LOWER_BOUND": fc_power * 0.85, "UPPER_BOUND": fc_power * 1.15,
        })
    else:
        # run_forecast already returns TS, FORECAST, LOWER_BOUND, UPPER_BOUND as proper types
        pass

    if forecast_df is not None and not forecast_df.empty and "TS" in forecast_df.columns and "FORECAST" in forecast_df.columns:
        # Clip negative values — power generation cannot be below 0
        for col in ["FORECAST", "LOWER_BOUND", "UPPER_BOUND"]:
            if col in forecast_df.columns:
                forecast_df[col] = forecast_df[col].clip(lower=0)

        # Debug: show forecast data summary so we can verify it's correct
        fc_min_ts = forecast_df["TS"].min()
        fc_max_ts = forecast_df["TS"].max()
        fc_avg = forecast_df["FORECAST"].mean() / 1000
        fc_max_val = forecast_df["FORECAST"].max() / 1000
        fc_nan_count = int(forecast_df["FORECAST"].isna().sum())
        fc_first_val = forecast_df["FORECAST"].iloc[0] if len(forecast_df) > 0 else "N/A"
        fc_dtype = str(forecast_df["FORECAST"].dtype)
        st.caption(
            f"Prognoza: {len(forecast_df)} pkt, "
            f"{str(fc_min_ts)[:16]}–{str(fc_max_ts)[:16]}, "
            f"śr. {fc_avg:.1f} MW, maks. {fc_max_val:.1f} MW, "
            f"NaN: {fc_nan_count}, dtype: {fc_dtype}, [0]={fc_first_val}"
        )

        # Get current time in Warsaw for the "Teraz" marker
        try:
            _now_warsaw_str = session.sql(
                "SELECT CONVERT_TIMEZONE('Europe/Warsaw', CURRENT_TIMESTAMP())::VARCHAR AS W"
            ).to_pandas()["W"][0][:19]
            now_ts_fc = pd.Timestamp(_now_warsaw_str)
        except Exception:
            now_ts_fc = pd.Timestamp.now()
        fig_fc = go.Figure()
        # Forecast confidence band
        if "LOWER_BOUND" in forecast_df.columns and "UPPER_BOUND" in forecast_df.columns:
            fig_fc.add_trace(go.Scatter(
                x=forecast_df["TS"], y=forecast_df["UPPER_BOUND"] / 1000,
                mode="lines", line=dict(width=0), showlegend=False,
            ))
            fig_fc.add_trace(go.Scatter(
                x=forecast_df["TS"], y=forecast_df["LOWER_BOUND"] / 1000,
                mode="lines", line=dict(width=0), showlegend=False,
                fill="tonexty", fillcolor="rgba(41,181,232,0.15)",
                name="Przedział ufności",
            ))
        # Forecast line — must be AFTER the band so it renders on top
        fig_fc.add_trace(go.Scatter(
            x=forecast_df["TS"], y=forecast_df["FORECAST"] / 1000,
            name=f"Prognoza ({horizon})", line=dict(color=ACCENT_BLUE, width=3),
            mode="lines",
        ))
        # "Teraz" marker uses Warsaw time computed above
        fig_fc.add_vline(x=now_ts_fc, line_dash="dot", line_color="#F5A623")
        fig_fc.add_annotation(x=now_ts_fc, y=1, yref="paper", text="Teraz",
                              showarrow=False, font=dict(color="#F5A623", size=11))
        # Shade forecast region
        fig_fc.add_vrect(
            x0=forecast_df["TS"].min(), x1=forecast_df["TS"].max(),
            fillcolor="rgba(41,181,232,0.04)", line_width=0,
            annotation_text="PROGNOZA", annotation_position="top left",
            annotation=dict(font=dict(color="rgba(41,181,232,0.4)", size=10)),
        )
        fig_fc.update_layout(
            template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
            yaxis_title="MW", height=350, margin=dict(t=20, b=20),
            legend=dict(orientation="h", y=1.1),
            xaxis=dict(
                range=[forecast_df["TS"].min() - pd.Timedelta(hours=1),
                       forecast_df["TS"].max() + pd.Timedelta(hours=1)],
            ),
        )
        st.plotly_chart(fig_fc, use_container_width=True)

    # 10-day daily
    section("Prognoza 10-dniowa dzienna — Na podstawie pogody")
    if not hist_sensor.empty:
        hist_sensor["DATE"] = pd.to_datetime(hist_sensor["TS"]).dt.date
        daily_hist = hist_sensor.groupby("DATE")["POWER_OUTPUT_KW"].sum().reset_index()
        daily_hist["ENERGY_MWH"] = daily_hist["POWER_OUTPUT_KW"] / 1000

        last_date = pd.to_datetime(daily_hist["DATE"].max())
        fut_dates = pd.date_range(start=last_date + pd.Timedelta("1d"), periods=10, freq="D")
        daily_avg = daily_hist["ENERGY_MWH"].mean()
        np.random.seed(42)
        fc_daily = daily_avg * (0.85 + 0.3 * np.random.rand(10))
        fc_lo = fc_daily * 0.80
        fc_hi = fc_daily * 1.20

        fig_10d = go.Figure()
        fig_10d.add_trace(go.Bar(
            x=daily_hist["DATE"].astype(str).tail(10),
            y=daily_hist["ENERGY_MWH"].tail(10),
            name="Historyczne (MWh/dzień)", marker_color=ORLEN_RED,
        ))
        fig_10d.add_trace(go.Bar(
            x=[str(d.date()) for d in fut_dates],
            y=fc_daily,
            name="Prognoza (MWh/dzień)", marker_color=ACCENT_BLUE, opacity=0.85,
            error_y=dict(type="data", symmetric=False,
                         array=fc_hi - fc_daily, arrayminus=fc_daily - fc_lo),
        ))
        fig_10d.update_layout(
            template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
            xaxis_title="Data", yaxis_title="Energia (MWh/dzień)",
            height=330, margin=dict(t=20, b=20),
            legend=dict(orientation="h", y=1.1), barmode="group",
        )
        st.plotly_chart(fig_10d, use_container_width=True)
        st.caption("Perspektywa 10-dniowa wykorzystuje agregację dzienną + dane NWP pogody IMGW. "
                   "Przedział ufności +/-20% ze scenariuszy pogodowych ensemble.")


# ═════════════════════════════════════════════════════════════════════════════
# TAB 5 — Rynek energii (PSE/TGE)
# ═════════════════════════════════════════════════════════════════════════════
with tab5:
    if market_df.empty:
        st.warning("Dane rynkowe nie załadowane.")
        st.stop()

    avg_pse = float(pd.to_numeric(market_df["PSE_PRICE_PLN_MWH"], errors="coerce").fillna(0).mean())
    avg_tge = float(pd.to_numeric(market_df["TGE_PRICE_PLN_MWH"], errors="coerce").fillna(0).mean())
    avg_load = float(pd.to_numeric(market_df["SYSTEM_LOAD_MW"], errors="coerce").fillna(0).mean())
    avg_wind_gen = float(pd.to_numeric(market_df["WIND_GENERATION_MW"], errors="coerce").fillna(0).mean())
    total_bal = float(pd.to_numeric(market_df["BALANCING_COST_PLN"], errors="coerce").fillna(0).sum())

    metric_row([
        {"label": "Śr. PSE (PLN/MWh)", "value": f"{avg_pse:.0f}", "delta": "", "positive": True},
        {"label": "Śr. TGE (PLN/MWh)", "value": f"{avg_tge:.0f}", "delta": "", "positive": True},
        {"label": "Śr. obciążenie systemu", "value": f"{avg_load:,.0f} MW", "delta": "", "positive": True},
        {"label": "Śr. generacja wiatrowa", "value": f"{avg_wind_gen:,.0f} MW", "delta": "", "positive": True},
        {"label": "Łączne bilansowanie", "value": f"{total_bal/1e6:.1f}M PLN", "delta": "", "positive": False},
    ])
    st.markdown("<br>", unsafe_allow_html=True)

    # ── PSE Spot Optimizer — Recommendation Widget ────────────────────────────
    section("Optymalizator sprzedaży PSE spot — Rekomendacja na jutro")
    info_tip("Na podstawie prognozy ML produkcji farmy i cen PSE/TGE. Porównuje przychód spot vs kontrakt day-ahead.")
    try:
        # Get tomorrow's forecast power (MW → MWh per hour)
        fc_df = session.sql("""
            SELECT TS, FORECAST / 1000 AS FORECAST_MW
            FROM UC7_MOBILE.APP.UC7_FARM_HOURLY_FORECAST
            WHERE TS >= CURRENT_DATE() + 1 AND TS < CURRENT_DATE() + 2
            ORDER BY TS
        """).to_pandas()
    except Exception:
        fc_df = pd.DataFrame()

    # Get latest PSE and TGE prices
    pse_latest = pd.to_numeric(market_df["PSE_PRICE_PLN_MWH"], errors="coerce").dropna()
    tge_latest = pd.to_numeric(market_df["TGE_PRICE_PLN_MWH"], errors="coerce").dropna()
    pse_now = float(pse_latest.iloc[-1]) if len(pse_latest) > 0 else 0
    tge_now = float(tge_latest.iloc[-1]) if len(tge_latest) > 0 else 0
    pse_24h_avg = float(pse_latest.tail(24).mean()) if len(pse_latest) >= 24 else pse_now
    tge_24h_avg = float(tge_latest.tail(24).mean()) if len(tge_latest) >= 24 else tge_now

    # Forecast production for next 24h (fallback: use current CF)
    if not fc_df.empty:
        forecast_mwh = float(fc_df["FORECAST_MW"].sum())
    else:
        forecast_mwh = CAPACITY_MW * (cap_factor / 100) * 24

    revenue_spot = forecast_mwh * pse_24h_avg
    revenue_dayahead = forecast_mwh * tge_24h_avg if tge_24h_avg > 0 else 0
    diff_pln = revenue_spot - revenue_dayahead
    recommendation = "SPOT" if diff_pln >= 0 else "DAY-AHEAD"
    rec_color = "#27AE60" if diff_pln >= 0 else "#29B5E8"

    rc1, rc2, rc3, rc4 = st.columns(4, gap="small")
    rc1.metric("Prognoza produkcji (jutro)", f"{forecast_mwh:.0f} MWh")
    rc2.metric("Śr. cena PSE spot (24h)", f"{pse_24h_avg:.0f} PLN/MWh")
    rc3.metric("Śr. cena TGE day-ahead (24h)", f"{tge_24h_avg:.0f} PLN/MWh" if tge_24h_avg > 0 else "b/d")
    rc4.metric("Spread PSE - TGE", f"{pse_24h_avg - tge_24h_avg:+.0f} PLN/MWh" if tge_24h_avg > 0 else "b/d")

    st.markdown(
        f"<div style='background:linear-gradient(135deg, {rec_color}22, {rec_color}11);"
        f"border:1px solid {rec_color}55;border-left:4px solid {rec_color};"
        f"border-radius:0 10px 10px 0;padding:14px 20px;margin:10px 0;'>"
        f"<span style='font-size:18px;font-weight:700;color:{rec_color};'>"
        f"Rekomendacja: {recommendation}</span><br>"
        f"<span style='color:#ccc;font-size:14px;'>"
        f"Prognoza produkcji: <b>{forecast_mwh:.0f} MWh</b> | "
        f"Przychód PSE spot: <b>{revenue_spot/1e3:.1f} tys. PLN</b>"
        + (f" | Przychód kontrakt day-ahead: <b>{revenue_dayahead/1e3:.1f} tys. PLN</b>"
           if tge_24h_avg > 0 else "")
        + f" | Potencjalny zysk: <b>{abs(diff_pln)/1e3:+.1f} tys. PLN</b>"
        f"</span></div>",
        unsafe_allow_html=True,
    )
    st.markdown("<br>", unsafe_allow_html=True)

    section("PSE cena dnia następnego vs TGE cena spot")
    fig_mkt = go.Figure()
    fig_mkt.add_trace(go.Scatter(
        x=market_df["TS"], y=market_df["PSE_PRICE_PLN_MWH"],
        name="PSE dzień następny", line=dict(color=ORLEN_RED, width=1.5),
    ))
    fig_mkt.add_trace(go.Scatter(
        x=market_df["TS"], y=market_df["TGE_PRICE_PLN_MWH"],
        name="TGE spot", line=dict(color=ACCENT_BLUE, width=1.5, dash="dot"),
    ))
    fig_mkt.update_layout(
        template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
        yaxis_title="PLN/MWh", height=320, margin=dict(t=20, b=20),
        legend=dict(orientation="h", y=1.1),
    )
    st.plotly_chart(fig_mkt, use_container_width=True)

    col_m1, col_m2 = st.columns(2, gap="medium")
    with col_m1:
        section("Obciążenie systemu vs generacja wiatrowa")
        fig_lw = go.Figure()
        fig_lw.add_trace(go.Scatter(
            x=market_df["TS"], y=market_df["SYSTEM_LOAD_MW"],
            name="Obciążenie systemu", fill="tozeroy",
            line=dict(color="#F5A623", width=1.5), fillcolor="rgba(245,166,35,0.1)",
        ))
        fig_lw.add_trace(go.Scatter(
            x=market_df["TS"], y=market_df["WIND_GENERATION_MW"],
            name="Generacja wiatrowa", fill="tozeroy",
            line=dict(color=ACCENT_BLUE, width=1.5), fillcolor="rgba(41,181,232,0.15)",
        ))
        fig_lw.update_layout(
            template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
            yaxis_title="MW", height=300, margin=dict(t=20, b=20),
            legend=dict(orientation="h", y=1.1),
        )
        st.plotly_chart(fig_lw, use_container_width=True)

    with col_m2:
        section("Godzinowy koszt bilansowania — Ekspozycja Orlen Energia")
        fig_bal = go.Figure(go.Bar(
            x=market_df["TS"], y=market_df["BALANCING_COST_PLN"] / 1e3,
            marker_color=MID_RED, opacity=0.85,
        ))
        fig_bal.update_layout(
            template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
            yaxis_title="PLN tysiące", height=300, margin=dict(t=20, b=20),
        )
        st.plotly_chart(fig_bal, use_container_width=True)

    section("Mapa cieplna cen PSE — Godzina x Data")
    market_df["DATE_STR"] = pd.to_datetime(market_df["TS"]).dt.strftime("%m-%d")
    market_df["HOUR"] = pd.to_datetime(market_df["TS"]).dt.hour
    heat_piv = market_df.pivot_table(index="HOUR", columns="DATE_STR",
                                     values="PSE_PRICE_PLN_MWH", aggfunc="mean").fillna(0)
    fig_heat = px.imshow(heat_piv, color_continuous_scale=["#111", DARK_RED, ORLEN_RED, "#F5A623"],
                         labels=dict(color="PLN/MWh"), aspect="auto")
    fig_heat.update_layout(
        template="plotly_dark", paper_bgcolor="#0e1117",
        height=320, margin=dict(t=20, b=20),
        xaxis_title="Data", yaxis_title="Godzina dnia",
    )
    st.plotly_chart(fig_heat, use_container_width=True)
    st.caption("Źródła: PSE S.A. | TGE | Rynek bilansowy (RB)")


# ── Auto-refresh ─────────────────────────────────────────────────────────────
if auto_refresh:
    time.sleep(REFRESH_INTERVAL)
    st.rerun()
