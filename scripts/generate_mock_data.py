#!/usr/bin/env python3
"""
ORLEN RFP — Mock Data Generator v1.2
Changes vs v1.1:
  - SAP_LANDING: new SAP FAGLFLEXA CDC mock + UC3 mapping table
    (~6,700 GL line items, 24 months, feeds UC3_REVENUE_DT Dynamic Table)
Changes vs v1.0:
  - UC2: daily grain, 7 years (2019-2025), ~92k rows
  - UC4: daily grain 2y, added POSITION_TYPE (RECEIVABLE/LIABILITY)
  - UC5: added ERP_SOURCE per entity
  - UC6: added BUSINESS_LINE, FUNCTIONAL_CURRENCY, REVENUE_FC/PLN, EBITDA_FC/PLN
  - UC7: 18 turbines (Kobylnica actual spec)
  - UC7_MARKET: new table — PSE/TGE hourly electricity market prices
"""

import subprocess, random, math, os
from datetime import date, datetime, timedelta

CONN    = "SFSEEUROPE_ME_DEMO_603"
SQL_DIR = "/tmp/orlenrfp_sql"
os.makedirs(SQL_DIR, exist_ok=True)


def run_sql_file(path: str, label: str):
    print(f"  Loading {label}...", flush=True)
    r = subprocess.run(
        ["snow", "sql", "-c", CONN, "-f", path],
        capture_output=True, text=True, timeout=600
    )
    if r.returncode != 0:
        print(f"  ERROR: {r.stderr[:400]}")
        return False
    print(f"  ✓ {label} done")
    return True


def write_and_run(table: str, cols: list, rows: list, label: str):
    path = f"{SQL_DIR}/{label}.sql"
    with open(path, "w") as f:
        f.write("USE DATABASE ORLEN_ENGLISH_DEMO;\n")
        f.write("USE SCHEMA RFP;\n")
        f.write(f"TRUNCATE TABLE {table};\n")
        BATCH = 400
        for i in range(0, len(rows), BATCH):
            chunk = rows[i:i+BATCH]
            vals = ",\n".join(
                "(" + ",".join(
                    f"'{str(v).replace(chr(39), chr(39)+chr(39))}'" if isinstance(v, (str, date, datetime)) else
                    "NULL" if v is None else
                    str(v).upper() if isinstance(v, bool) else
                    str(v)
                    for v in row
                ) + ")"
                for row in chunk
            )
            f.write(f"INSERT INTO {table} ({','.join(cols)}) VALUES\n{vals};\n")
    run_sql_file(path, f"{label} ({len(rows)} rows)")


# ─────────────────────────────────────────────────────────────────
# UC1 — MODS  (unchanged)
# ─────────────────────────────────────────────────────────────────
def gen_uc1():
    print("\n[UC1] Building MODS SQL...")
    region_countries = {
        "Western Europe": ["Germany", "France", "Netherlands", "Italy", "Spain"],
        "Eastern Europe": ["Poland", "Czech Republic", "Hungary", "Romania", "Slovakia"],
        "Middle East":    ["Saudi Arabia", "UAE", "Kuwait", "Iraq"],
        "North America":  ["USA", "Canada", "Mexico"],
        "Asia Pacific":   ["China", "Japan", "India"],
    }
    products = ["Crude Oil", "Gasoline", "Diesel", "Jet Fuel", "LPG"]
    rows = []
    for m in range(24):
        y, mo = divmod(m, 12)
        report_date = date(2023 + y, mo + 1, 1)
        for region, countries in region_countries.items():
            for country in countries:
                for product in products:
                    supply  = round(random.gauss(3000, 400), 1)
                    demand  = round(random.gauss(2900, 350), 1)
                    net_imp = round(demand - supply + random.gauss(0, 50), 1)
                    stocks  = round(max(random.gauss(800, 100), 50), 1)
                    fwd     = round(stocks / (max(demand, 1) / 30), 1)
                    rows.append((report_date, country, region, product,
                                 max(supply, 100), max(demand, 100), net_imp, stocks, max(fwd, 20)))
    write_and_run("UC1_MODS",
                  ["REPORT_DATE","COUNTRY","REGION","PRODUCT_GROUP",
                   "SUPPLY_KBPD","DEMAND_KBPD","NET_IMPORTS_KBPD","STOCKS_MBBLS","DAYS_FORWARD_COVER"],
                  rows, "uc1_mods")


# ─────────────────────────────────────────────────────────────────
# UC2 — Wholesale  CHANGED: daily grain, 7 years (2019-2025)
# ─────────────────────────────────────────────────────────────────
def gen_uc2():
    print("\n[UC2] Building Wholesale SQL (daily 7y)...")
    products = [("ON","Diesel Fuel"), ("PB95","Gasoline 95"), ("PB98","Gasoline 98"),
                ("JET","Jet Fuel"),   ("HFO","Heavy Fuel Oil"), ("LPG","LPG Auto")]
    all_segments = ["Industrial","Retail Network","Aviation","Marine","Export","Wholesale B2B"]
    # Realistic product→segment mapping
    product_segments = {
        "ON":   all_segments,                                         # diesel everywhere
        "PB95": ["Retail Network","Wholesale B2B","Export"],           # gasoline retail-focused
        "PB98": ["Retail Network","Wholesale B2B"],                   # premium gasoline
        "JET":  ["Aviation","Export","Wholesale B2B"],                 # jet fuel: airlines & export only
        "HFO":  ["Marine","Industrial","Export"],                      # heavy fuel oil: ships & industry
        "LPG":  ["Retail Network","Industrial","Wholesale B2B"],       # LPG autogas
    }
    rows = []
    d   = date(2019, 1, 1)
    end = date(2025, 12, 31)
    while d <= end:
        doy    = d.timetuple().tm_yday
        season = 1.0 + 0.12 * math.sin(doy * 2 * math.pi / 365)
        for code, name in products:
            for seg in product_segments[code]:
                plan_ops = round(max(random.gauss(1700, 280) * season, 0), 1)
                plan_fin = round(plan_ops * random.uniform(0.95, 1.1), 1)
                # JET fuel: lower execution in H2 2025 (crisis onset signals)
                if code == "JET" and d >= date(2025, 7, 1):
                    exec_mu = 0.75 if d >= date(2025, 10, 1) else 0.85
                    actual = round(max(plan_ops * random.gauss(exec_mu, 0.10), 0), 1)
                else:
                    actual = round(max(plan_ops * random.gauss(0.97, 0.08), 0), 1)
                price    = round(random.gauss(3200, 300), 2)
                margin   = round(random.gauss(180, 40), 2)
                revenue  = round(actual * price, 2)
                rows.append((d, code, name, seg, actual, plan_ops, plan_fin, price, margin, revenue))
        d += timedelta(days=1)
    write_and_run("UC2_WHOLESALE",
                  ["REPORT_DATE","PRODUCT_CODE","PRODUCT_NAME","CUSTOMER_SEGMENT",
                   "VOLUME_ACTUAL_T","VOLUME_PLAN_OPS_T","VOLUME_PLAN_FIN_T",
                   "PRICE_PLN_T","MARGIN_PLN_T","REVENUE_PLN"],
                  rows, "uc2_wholesale")


# ─────────────────────────────────────────────────────────────────
# UC3 — Revenue  (unchanged)
# ─────────────────────────────────────────────────────────────────
def gen_uc3():
    print("\n[UC3] Building Revenue SQL...")
    segments = {
        "Downstream": ["Retail Fuel","Wholesale Fuel","Petrochemicals"],
        "Upstream":   ["Oil Production","Gas Production"],
        "Energy":     ["Electricity Trading","Renewables"],
        "Retail":     ["Shop Sales","Car Wash","Loyalty"],
    }
    ob_types = ["Point in Time","Over Time - Fixed","Over Time - Variable","Long-term Contract"]
    rows = []
    for m in range(24):
        y, mo = divmod(m, 12)
        period = date(2023 + y, mo + 1, 1)
        for seg, subs in segments.items():
            for sub in subs:
                rev   = round(max(random.gauss(450e6, 80e6), 0), 2)
                asset = round(rev * random.uniform(0.02, 0.08), 2)
                liab  = round(rev * random.uniform(0.01, 0.05), 2)
                defer = round(rev * random.uniform(0.005, 0.02), 2)
                rows.append((period, seg, sub, random.choice(ob_types), rev, asset, liab, defer))
    write_and_run("UC3_REVENUE",
                  ["PERIOD","SEGMENT","SUBSEGMENT","OBLIGATION_TYPE",
                   "REVENUE_RECOGNIZED_PLN","CONTRACT_ASSET_PLN","CONTRACT_LIABILITY_PLN","DEFERRED_PLN"],
                  rows, "uc3_revenue")


# ─────────────────────────────────────────────────────────────────
# UC4 — FX  CHANGED: daily grain 2y + POSITION_TYPE
# ─────────────────────────────────────────────────────────────────
def gen_uc4():
    print("\n[UC4] Building FX SQL (daily 2y + POSITION_TYPE)...")
    clients = [
        ("CL001","PKN Orlen SA"),    ("CL002","BP Europa SE"),
        ("CL003","Shell Trading"),    ("CL004","Neste Corporation"),
        ("CL005","Total Energies"),   ("CL006","MOL Group"),
        ("CL007","Unipetrol AS"),     ("CL008","Glencore Energy"),
    ]
    client_cfg = {
        "CL001": ("EUR","RECEIVABLE"), "CL002": ("USD","RECEIVABLE"),
        "CL003": ("GBP","RECEIVABLE"), "CL004": ("EUR","LIABILITY"),
        "CL005": ("USD","LIABILITY"),  "CL006": ("CZK","RECEIVABLE"),
        "CL007": ("CZK","LIABILITY"),  "CL008": ("USD","RECEIVABLE"),
    }
    rates = {"EUR": 4.30, "USD": 3.90, "GBP": 5.10, "CZK": 0.17}
    rows = []
    d   = date(2024, 1, 1)
    end = date(2025, 12, 31)
    while d <= end:
        for ccy in rates:
            rates[ccy] = round(max(rates[ccy] * (1 + random.gauss(0, 0.003)), 0.01), 4)
        for cid, cname in clients:
            ccy, pos_type = client_cfg[cid]
            rate    = rates[ccy]
            exp_fc  = round(max(random.gauss(5_000_000, 1_500_000), 0), 2)
            exp_pln = round(exp_fc * rate, 2)
            realized   = round(exp_pln * random.gauss(0, 0.005), 2)
            unrealized = round(exp_pln * random.gauss(0, 0.003), 2)
            cid_str = f"CNT-{cid}-{d.strftime('%y%m%d')}"
            rows.append((d, cid, cname, cid_str, ccy, pos_type,
                         exp_fc, rate, exp_pln, realized, unrealized))
        d += timedelta(days=1)
    write_and_run("UC4_FX",
                  ["POSITION_DATE","CLIENT_ID","CLIENT_NAME","CONTRACT_ID","CURRENCY","POSITION_TYPE",
                   "EXPOSURE_FC","NBP_RATE","EXPOSURE_PLN","REALIZED_PLN","UNREALIZED_PLN"],
                  rows, "uc4_fx")


# ─────────────────────────────────────────────────────────────────
# UC5 — Costs  CHANGED: added ERP_SOURCE
# ─────────────────────────────────────────────────────────────────
def gen_uc5():
    print("\n[UC5] Building Cost SQL (with ERP_SOURCE)...")
    erp_map = {
        "ORLEN SA":         "SAP_PL",
        "Unipetrol":        "SAP_CZ",
        "Energa":           "SAP_PL",
        "PSG":              "SAP_PL",
        "ORLEN Upstream":   "Oracle_EBS",
        "ORLEN Deutschland":"SAP_DE",
    }
    entities   = list(erp_map.keys())
    categories = {
        "Advisory":  ["Strategy","M and A","IT Consulting","ESG Advisory"],
        "Legal":     ["Litigation","Contracts","Regulatory"],
        "Marketing": ["Digital","Traditional Media","Events"],
        "Sponsoring":["Sports","Culture","Social"],
        "PR":        ["Agency Fees","Media Relations"],
    }
    vendors = ["McKinsey and Co","Deloitte","KPMG","PwC","Linklaters","DDB Warszawa",
               "Hill and Knowlton","Publicis","BCG","Roland Berger","Accenture"]
    rows = []
    for m in range(24):
        y, mo = divmod(m, 12)
        period = date(2023 + y, mo + 1, 1)
        for entity in entities:
            erp = erp_map[entity]
            for cat, subs in categories.items():
                for sub in subs:
                    budget = round(max(random.gauss(500_000, 150_000), 0), 2)
                    actual = round(max(budget * random.gauss(0.93, 0.12), 0), 2)
                    commit = round(max(budget * random.uniform(0, 0.15), 0), 2)
                    rows.append((period, entity, cat, sub, random.choice(vendors),
                                 "OPEX", budget, actual, commit, erp))
    write_and_run("UC5_COSTS",
                  ["PERIOD","ENTITY","COST_CATEGORY","SUBCATEGORY","VENDOR_NAME","CAPEX_OPEX",
                   "BUDGET_PLN","ACTUAL_PLN","COMMITMENT_PLN","ERP_SOURCE"],
                  rows, "uc5_costs")


# ─────────────────────────────────────────────────────────────────
# UC6 — Upstream  CHANGED: BUSINESS_LINE, FUNCTIONAL_CURRENCY, FC/PLN financials
# ─────────────────────────────────────────────────────────────────
def gen_uc6():
    print("\n[UC6] Building Upstream SQL (with FC + PLN + business line)...")
    # (field, country, asset_type, business_line, func_ccy, fc_per_pln)
    # NOTE: no & in strings — Snow CLI template engine bug
    fields = [
        ("Bystrice",  "Czech Republic", "Oil",       "EP Czech",   "CZK", 25.0),
        ("Duchcov",   "Czech Republic", "Gas",       "EP Czech",   "CZK", 25.0),
        ("Plotki",    "Poland",         "Oil",       "EP Poland",  "PLN",  1.0),
        ("Barnowko",  "Poland",         "Oil",       "EP Poland",  "PLN",  1.0),
        ("Lubiatow",  "Poland",         "Oil",       "EP Poland",  "PLN",  1.0),
        ("Miocin",    "Poland",         "Gas",       "EP Poland",  "PLN",  1.0),
        ("Pakri",     "Estonia",        "Oil Shale", "EP Baltics", "EUR",  0.233),
    ]
    USD_PLN = 3.9
    rows = []
    for q in range(8):
        quarter_date = date(2023 + q // 4, (q % 4) * 3 + 1, 1)
        for field, country, atype, bline, fc, pln_per_fc in fields:
            prod         = round(max(random.gauss(15000, 3000), 0), 1)
            res          = round(max(random.gauss(120, 30), 0), 2)
            capex        = round(max(random.gauss(45, 12), 0), 2)
            opex         = round(max(random.gauss(18, 4), 0), 2)
            revenue_usd  = round(max(prod * 365/4 * random.uniform(60, 90) / 1e6, 0), 2)
            ebitda_usd   = round(max(revenue_usd * random.uniform(0.25, 0.45), 0), 2)
            revenue_pln  = round(revenue_usd * USD_PLN, 2)
            ebitda_pln   = round(ebitda_usd  * USD_PLN, 2)
            # Functional currency = PLN / pln_per_fc
            revenue_fc   = round(revenue_pln / pln_per_fc, 2) if pln_per_fc != 1.0 else revenue_pln
            ebitda_fc    = round(ebitda_pln  / pln_per_fc, 2) if pln_per_fc != 1.0 else ebitda_pln
            rows.append((quarter_date, field, country, atype, bline, fc,
                         prod, res, capex, opex,
                         revenue_usd, ebitda_usd,
                         revenue_fc,  ebitda_fc,
                         revenue_pln, ebitda_pln))
    write_and_run("UC6_UPSTREAM",
                  ["QUARTER_DATE","FIELD_NAME","COUNTRY","ASSET_TYPE","BUSINESS_LINE","FUNCTIONAL_CURRENCY",
                   "PRODUCTION_BOED","RESERVES_2P_MMBOE","CAPEX_MUSD","OPEX_USD_BOE",
                   "REVENUE_MUSD","EBITDA_MUSD",
                   "REVENUE_FC","EBITDA_FC",
                   "REVENUE_PLN","EBITDA_PLN"],
                  rows, "uc6_upstream")


# ─────────────────────────────────────────────────────────────────
# UC7 — Wind Sensor + Weather  CHANGED: 18 turbines
# ─────────────────────────────────────────────────────────────────
def gen_uc7():
    print("\n[UC7] Building Wind Farm SQL (18 turbines)...")

    def power_curve(wind_ms):
        if wind_ms < 3 or wind_ms > 25: return 0
        if wind_ms > 13: return 2000
        return round(2000 * ((wind_ms - 3) / 10) ** 3, 1)

    turbines = [f"T{i:02d}" for i in range(1, 19)]   # T01..T18
    base_ts  = datetime(2026, 2, 28, 0, 0, 0)
    sensor_rows, weather_rows = [], []

    for h in range(24 * 30):
        ts     = base_ts + timedelta(hours=h)
        ts_str = ts.strftime("%Y-%m-%d %H:%M:%S")
        wind_100 = max(0, 8.0 + 3 * math.sin(h * 2 * math.pi / 24) + random.gauss(0, 1.5))
        wind_10  = round(wind_100 * random.uniform(0.65, 0.75), 2)
        wind_dir = round((200 + random.gauss(0, 20)) % 360, 1)
        temp     = round(5 + 8 * math.sin((h - 6) * 2 * math.pi / 24) + random.gauss(0, 1), 1)
        is_fc    = h >= 24 * 27
        weather_rows.append((ts_str, wind_10, round(wind_100, 2), wind_dir, temp, is_fc))

        for tid in turbines:
            t_wind = wind_100 * random.uniform(0.88, 1.12)
            r      = random.random()
            status = "FAULT" if r < 0.01 else ("WARNING" if r < 0.04 else "OK")
            power  = 0 if status == "FAULT" else round(power_curve(t_wind) * random.uniform(0.92, 1.0), 1)
            sensor_rows.append((ts_str, tid, round(t_wind, 2), wind_dir, temp, power, status))

    write_and_run("UC7_WIND_SENSOR",
                  ["TS","TURBINE_ID","WIND_SPEED_MS","WIND_DIR_DEG","AIR_TEMP_C","POWER_OUTPUT_KW","STATUS"],
                  sensor_rows, "uc7_sensor")
    write_and_run("UC7_WEATHER",
                  ["TS","WIND_SPEED_10M_MS","WIND_SPEED_100M_MS","WIND_DIR_DEG","TEMPERATURE_C","IS_FORECAST"],
                  weather_rows, "uc7_weather")


# ─────────────────────────────────────────────────────────────────
# UC7_MARKET — NEW: PSE/TGE hourly electricity market data
# ─────────────────────────────────────────────────────────────────
def gen_uc7_market():
    print("\n[UC7_MARKET] Building energy market SQL (PSE/TGE hourly)...")
    base_ts = datetime(2026, 2, 28, 0, 0, 0)
    rows = []
    for h in range(24 * 30):
        ts  = base_ts + timedelta(hours=h)
        ts_str = ts.strftime("%Y-%m-%d %H:%M:%S")
        hr  = ts.hour
        # Load/price shape: morning peak 7-9, evening peak 18-20, night valley 0-5
        if 7 <= hr <= 9 or 18 <= hr <= 20:
            pf = 1.40
        elif 0 <= hr <= 5:
            pf = 0.68
        else:
            pf = 1.0
        pse_price  = round(max(350 * pf + random.gauss(0, 28), 50), 2)
        tge_price  = round(pse_price * random.uniform(0.97, 1.05) + random.gauss(0, 10), 2)
        sys_load   = round(max(18000 + 4500 * pf + random.gauss(0, 800), 5000))
        wind_gen   = round(max(3000 + 1500 * math.sin(h * 2 * math.pi / 24) + random.gauss(0, 500), 0))
        bal_cost   = round(max(random.gauss(55000, 18000), 0), 2)
        rows.append((ts_str, pse_price, tge_price, sys_load, wind_gen, bal_cost))
    write_and_run("UC7_MARKET",
                  ["TS","PSE_PRICE_PLN_MWH","TGE_PRICE_PLN_MWH",
                   "SYSTEM_LOAD_MW","WIND_GENERATION_MW","BALANCING_COST_PLN"],
                  rows, "uc7_market")


# ─────────────────────────────────────────────────────────────────
# SAP LANDING — FAGLFLEXA CDC mock + UC3 mapping table
# Feeds UC3_REVENUE_DT Dynamic Table via mapping join.
# ─────────────────────────────────────────────────────────────────
def gen_sap_faglflexa():
    """Generate SAP FI FAGLFLEXA line items + UC3 mapping table.

    Design:
    - 10 subsegments × 4 account types (revenue/asset/liability/deferred)
      = 40 (HKONT, PRCTR) combinations in the mapping table.
    - Each combo gets ~7 line-item documents per month over 24 months.
    - Revenue accounts: ~450M PLN/month per subsegment (credit side, 'H')
    - Asset accounts:   ~5% of revenue (debit side, 'S')
    - Liability accts:  ~3% of revenue (credit side, 'H')
    - Deferred accts:   ~1.2% of revenue (credit side, 'H')
    """
    print("\n[SAP] Building FAGLFLEXA + UC3 mapping SQL...")

    # ── UC3 segment/subsegment structure ──
    segments = {
        "Downstream": ["Retail Fuel", "Wholesale Fuel", "Petrochemicals"],
        "Upstream":   ["Oil Production", "Gas Production"],
        "Energy":     ["Electricity Trading", "Renewables"],
        "Retail":     ["Shop Sales", "Car Wash", "Loyalty"],
    }
    ob_types = ["Point in Time", "Over Time - Fixed",
                "Over Time - Variable", "Long-term Contract"]

    # ── Build mapping: HKONT × PRCTR → segment info ──
    # Revenue accounts: 4000xx, Asset: 1300xx, Liability: 2400xx, Deferred: 2500xx
    mapping_rows = []
    acct_map = {}  # (hkont, prctr) → dict with flags + segment info
    sub_idx = 0
    for seg, subs in segments.items():
        for sub in subs:
            sub_idx += 1
            prctr = f"PC{sub_idx:04d}"
            ob = ob_types[sub_idx % len(ob_types)]
            # Revenue account
            hk_rev = f"4000{sub_idx:02d}"
            mapping_rows.append((hk_rev, prctr, seg, sub, ob, True, False, False, False))
            acct_map[(hk_rev, prctr)] = {"seg": seg, "sub": sub, "type": "REV"}
            # Contract asset account
            hk_ast = f"1300{sub_idx:02d}"
            mapping_rows.append((hk_ast, prctr, seg, sub, ob, False, True, False, False))
            acct_map[(hk_ast, prctr)] = {"seg": seg, "sub": sub, "type": "AST"}
            # Contract liability account
            hk_lia = f"2400{sub_idx:02d}"
            mapping_rows.append((hk_lia, prctr, seg, sub, ob, False, False, True, False))
            acct_map[(hk_lia, prctr)] = {"seg": seg, "sub": sub, "type": "LIA"}
            # Deferred revenue account
            hk_def = f"2500{sub_idx:02d}"
            mapping_rows.append((hk_def, prctr, seg, sub, ob, False, False, False, True))
            acct_map[(hk_def, prctr)] = {"seg": seg, "sub": sub, "type": "DEF"}

    # ── Write mapping table ──
    map_path = f"{SQL_DIR}/sap_uc3_mapping.sql"
    with open(map_path, "w") as f:
        f.write("USE DATABASE ORLEN_ENGLISH_DEMO;\nUSE SCHEMA SAP_LANDING;\n")
        f.write("TRUNCATE TABLE SAP_UC3_MAPPING;\n")
        vals = ",\n".join(
            "(" + ",".join(
                f"'{v}'" if isinstance(v, str) else str(v).upper()
                for v in row
            ) + ")"
            for row in mapping_rows
        )
        f.write(f"INSERT INTO SAP_UC3_MAPPING "
                f"(HKONT,PRCTR,UC3_SEGMENT,UC3_SUBSEGMENT,OBLIGATION_TYPE,"
                f"REVENUE_FLAG,ASSET_FLAG,LIABILITY_FLAG,DEFERRED_FLAG) VALUES\n{vals};\n")
    run_sql_file(map_path, f"sap_uc3_mapping ({len(mapping_rows)} rows)")

    # ── Generate FAGLFLEXA line items ──
    doc_counter = 0
    rows = []
    for m in range(24):
        y, mo = divmod(m, 12)
        period_start = date(2023 + y, mo + 1, 1)
        # Days in month
        if mo + 1 == 12:
            next_month = date(2023 + y + 1, 1, 1)
        else:
            next_month = date(2023 + y, mo + 2, 1)
        days_in_month = (next_month - period_start).days

        for (hkont, prctr), info in acct_map.items():
            # ~7 documents per account per month
            n_docs = random.randint(5, 9)
            for _ in range(n_docs):
                doc_counter += 1
                day_offset = random.randint(0, days_in_month - 1)
                budat = period_start + timedelta(days=day_offset)
                belnr = f"{doc_counter:010d}"
                buzei = random.randint(1, 5)

                # Amount calibration per doc:
                # Revenue: ~450M/month / 7 docs = ~64M per doc
                # Asset:   ~5% of rev = ~22.5M/month / 7 = ~3.2M
                # Liab:    ~3% of rev = ~13.5M/month / 7 = ~1.9M
                # Deferred:~1.2% of rev = ~5.4M/month / 7 = ~0.77M
                if info["type"] == "REV":
                    amt = round(max(random.gauss(64e6, 12e6), 1e6), 2)
                    drcrk = "H"  # credit = revenue
                elif info["type"] == "AST":
                    amt = round(max(random.gauss(3.2e6, 0.8e6), 0.1e6), 2)
                    drcrk = "S"  # debit = asset
                elif info["type"] == "LIA":
                    amt = round(max(random.gauss(1.9e6, 0.5e6), 0.1e6), 2)
                    drcrk = "H"  # credit = liability
                else:  # DEF
                    amt = round(max(random.gauss(0.77e6, 0.2e6), 0.05e6), 2)
                    drcrk = "H"  # credit = deferred

                seg_code = info["seg"][:3].upper()
                blart = "SA"  # GL posting
                sgtxt = f"IFRS15 {seg_code} {info['sub'][:12]}"
                cdc_ts = datetime(budat.year, budat.month, budat.day,
                                  random.randint(6, 22), random.randint(0, 59), random.randint(0, 59))
                rows.append((
                    "100",           # RCLNT
                    "1000",          # RBUKRS (ORLEN SA)
                    budat.year,      # GJAHR
                    belnr,           # BELNR
                    buzei,           # BUZEI
                    budat,           # BUDAT
                    budat,           # BLDAT
                    budat.month,     # MONAT
                    blart,           # BLART
                    hkont,           # HKONT
                    prctr,           # PRCTR
                    seg_code,        # SEGMENT
                    f"KS{prctr}",    # KOSTL
                    amt,             # DMBTR
                    amt,             # WRBTR (same as local for PLN)
                    "PLN",           # WAERS
                    drcrk,           # DRCRK
                    sgtxt,           # SGTXT
                    cdc_ts,          # CDC_TIMESTAMP
                    "I",             # CDC_OPERATION
                ))

    # Use write_and_run but target SAP_LANDING schema
    path = f"{SQL_DIR}/sap_faglflexa.sql"
    cols = ["RCLNT","RBUKRS","GJAHR","BELNR","BUZEI","BUDAT","BLDAT","MONAT",
            "BLART","HKONT","PRCTR","SEGMENT","KOSTL","DMBTR","WRBTR","WAERS",
            "DRCRK","SGTXT","CDC_TIMESTAMP","CDC_OPERATION"]
    with open(path, "w") as f:
        f.write("USE DATABASE ORLEN_ENGLISH_DEMO;\nUSE SCHEMA SAP_LANDING;\n")
        f.write("TRUNCATE TABLE SAP_FAGLFLEXA;\n")
        BATCH = 400
        for i in range(0, len(rows), BATCH):
            chunk = rows[i:i+BATCH]
            vals = ",\n".join(
                "(" + ",".join(
                    f"'{str(v).replace(chr(39), chr(39)+chr(39))}'" if isinstance(v, (str, date, datetime)) else
                    "NULL" if v is None else
                    str(v).upper() if isinstance(v, bool) else
                    str(v)
                    for v in row
                ) + ")"
                for row in chunk
            )
            f.write(f"INSERT INTO SAP_FAGLFLEXA ({','.join(cols)}) VALUES\n{vals};\n")
    run_sql_file(path, f"sap_faglflexa ({len(rows)} rows)")


# ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 60)
    print("ORLEN RFP — Mock Data Generator v1.2 (file-based)")
    print("=" * 60)
    gen_uc1()
    gen_uc2()
    gen_uc3()
    gen_uc4()
    gen_uc5()
    gen_uc6()
    gen_uc7()
    gen_uc7_market()
    gen_sap_faglflexa()
    print("\n✅ All mock data loaded.")
