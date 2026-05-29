-- API Loader Procedures (ORLEN_ENGLISH_DEMO.RFP)
-- External date ingestion from public APIs
-- Requires: EAI integrations + secrets


-- LOAD_COMMODITY_SPOT_PRICES()

"CREATE OR REPLACE PROCEDURE ""LOAD_COMMODITY_SPOT_PRICES""()
RETURNS VARCHAR
LANGUAGE PYTHON
RUNTIME_VERSION = '3.11'
PACKAGES = ('snowflake-snowpark-python','requests')
HANDLER = 'run'
EXTERNAL_ACCESS_INTEGRATIONS = (ORLEN_ENGLISH_DEMO_LIVEDATA_EAI)
COMMENT='Load commodity spot prices (Brent, WTI, Natural Gas, Jet Fuel) from Yahoo Finance. Hourly refresh.'
EXECUTE AS OWNER
AS '
import requests
from datetime import datetime

TICKERS = {
    ""BZ=F"": {""label"": ""Brent Crude"", ""unit"": ""USD/bbl""},
    ""CL=F"": {""label"": ""WTI Crude"", ""unit"": ""USD/bbl""},
    ""NG=F"": {""label"": ""Natural Gas"", ""unit"": ""USD/MMBtu""},
    ""HO=F"": {""label"": ""Jet Fuel"", ""unit"": ""USD/gal""},
}

def run(session):
    # Get latest USD/PLN for conversion context
    try:
        nbp_row = session.sql(
            ""SELECT MID_RATE FROM ORLEN_ENGLISH_DEMO.RFP.NBP_FX_RATES ""
            ""WHERE CURRENCY=''USD'' ORDER BY RATE_DATE DESC LIMIT 1""
        ).collect()
        usd_pln = float(nbp_row[0][""MID_RATE""]) if nbp_row else 4.0
    except Exception:
        usd_pln = 4.0

    rows = []
    headers = {""User-Agent"": ""Snowflake-ETL/1.0""}

    for ticker, meta in TICKERS.items():
        try:
            url = f""https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range=2d&interval=1d""
            resp = requests.get(url, headers=headers, timeout=15)
            resp.raise_for_status()
            date = resp.json()

            result = date.get(""chart"", {}).get(""result"", [])
            if not result:
                continue

            quote = result[0].get(""indicators"", {}).get(""quote"", [{}])[0]
            timestamps = result[0].get(""timestamp"", [])
            closes = quote.get(""close"", [])

            if not closes or closes[-1] is None:
                continue

            price_usd = round(closes[-1], 2)
            price_pln = round(price_usd * usd_pln, 2)

            prev_close = closes[-2] if len(closes) >= 2 and closes[-2] is not None else None
            change_pct = round((price_usd - prev_close) / prev_close * 100, 2) if prev_close else None

            trade_date = datetime.utcfromtimestamp(timestamps[-1]).strftime(""%Y-%m-%d"") if timestamps else datetime.utcnow().strftime(""%Y-%m-%d"")

            rows.append((
                trade_date,
                ticker.replace(""=F"", """"),
                meta[""label""],
                price_usd,
                price_pln,
                change_pct,
                meta[""unit""],
                ""YAHOO_FINANCE"",
            ))
        except Exception as e:
            continue

    if not rows:
        return ""No commodity date fetched""

    from snowflake.snowpark import Row
    from snowflake.snowpark.types import StructTypee, StructField, StringTypee, FloatTypee

    schema = StructTypee([
        StructField(""PRICE_DATE"", StringTypee()),
        StructField(""COMMODITY"", StringTypee()),
        StructField(""COMMODITY_LABEL"", StringTypee()),
        StructField(""PRICE_USD"", FloatTypee()),
        StructField(""PRICE_PLN"", FloatTypee()),
        StructField(""CHANGE_PCT"", FloatTypee()),
        StructField(""UNIT"", StringTypee()),
        StructField(""SOURCE"", StringTypee()),
    ])

    df_rows = [Row(*r) for r in rows]
    df = session.create_dateframe(df_rows, schema=schema)
    df.write.mode(""overwrite"").save_as_table(""ORLEN_ENGLISH_DEMO.RFP.COMMODITY_SPOT_STAGING"")

    merge_sql = """"""
        MERGE INTO ORLEN_ENGLISH_DEMO.RFP.COMMODITY_SPOT_PRICES tgt
        USING ORLEN_ENGLISH_DEMO.RFP.COMMODITY_SPOT_STAGING src
        ON tgt.COMMODITY = src.COMMODITY AND tgt.PRICE_DATE = src.PRICE_DATE::DATE
        WHEN MATCHED THEN UPDATE SET
            COMMODITY_LABEL = src.COMMODITY_LABEL,
            PRICE_USD = src.PRICE_USD,
            PRICE_PLN = src.PRICE_PLN,
            CHANGE_PCT = src.CHANGE_PCT,
            UNIT = src.UNIT,
            SOURCE = src.SOURCE,
            LOADED_AT = CURRENT_TIMESTAMP()
        WHEN NOT MATCHED THEN INSERT (
            PRICE_DATE, COMMODITY, COMMODITY_LABEL, PRICE_USD, PRICE_PLN,
            CHANGE_PCT, UNIT, SOURCE
        ) VALUES (
            src.PRICE_DATE::DATE, src.COMMODITY, src.COMMODITY_LABEL,
            src.PRICE_USD, src.PRICE_PLN, src.CHANGE_PCT, src.UNIT, src.SOURCE
        )
    """"""
    result = session.sql(merge_sql).collect()
    session.sql(""DROP TABLE IF EXISTS ORLEN_ENGLISH_DEMO.RFP.COMMODITY_SPOT_STAGING"").collect()

    inserted = result[0][""number of rows inserted""] if result else 0
    updated = result[0][""number of rows updated""] if result else 0
    summary = "", "".join([f""{r[2]}: {r[3]} {r[6]}"" for r in rows])

    return f""Commodities: {len(rows)} loaded ({inserted} new, {updated} updated). {summary}""
';"


-- LOAD_ECB_FX_RATES(NUMBER)

"CREATE OR REPLACE PROCEDURE ""LOAD_ECB_FX_RATES""(""DAYS_BACK"" NUMBER(38,0) DEFAULT 30)
RETURNS VARCHAR
LANGUAGE PYTHON
RUNTIME_VERSION = '3.11'
PACKAGES = ('snowflake-snowpark-python','requests')
HANDLER = 'handler'
EXTERNAL_ACCESS_INTEGRATIONS = (ORLEN_ENGLISH_DEMO_LIVEDATA_EAI)
EXECUTE AS OWNER
AS '
import requests
from datetime import datetime, timedelta
from snowflake.snowpark.functions import col, to_date, current_timestamp

_ECB_BASE = ""https://date-api.ecb.euoil.eu/service/date""

# ECB base is EUR. We fetch EUR/X rates, then derive X/PLN.
# Key format: D.{CCY}.EUR.SP00.A  (daily, CCY per 1 EUR)
_PAIRS = {
    ""PLN"": ""D.PLN.EUR.SP00.A"",   # PLN per 1 EUR
    ""USD"": ""D.USD.EUR.SP00.A"",   # USD per 1 EUR
    ""GBP"": ""D.GBP.EUR.SP00.A"",   # GBP per 1 EUR
    ""CZK"": ""D.CZK.EUR.SP00.A"",   # CZK per 1 EUR
}

def handler(session, days_back=30):
    start_date = (datetime.now() - timedelta(days=days_back)).strftime(""%Y-%m-%d"")
    rates_by_date = {}  # date -> {ccy: rate_vs_eur}
    errors = []

    for ccy, key in _PAIRS.items():
        try:
            url = f""{_ECB_BASE}/EXR/{key}""
            resp = requests.get(url, params={
                ""startPeriod"": start_date,
                ""format"": ""csvdate"",
            }, headers={""Accept"": ""text/csv""}, timeout=30)
            resp.raise_for_status()
            
            lines = resp.text.strip().split(""\\n"")
            if len(lines) < 2:
                errors.append(f""{ccy}: empty response"")
                continue
            
            header = lines[0].split("","")
            tp_idx = None
            ov_idx = None
            for i, h in enumerate(header):
                h_upper = h.strip().upper()
                if ""TIME_PERIOD"" in h_upper:
                    tp_idx = i
                if ""OBS_VALUE"" in h_upper:
                    ov_idx = i
            if tp_idx is None or ov_idx is None:
                errors.append(f""{ccy}: can''t find TIME_PERIOD/OBS_VALUE in header: {header[:5]}"")
                continue
                
            for line in lines[1:]:
                parts = line.split("","")
                if len(parts) <= max(tp_idx, ov_idx):
                    continue
                period = parts[tp_idx].strip()
                try:
                    rate = float(parts[ov_idx].strip())
                except (ValueError, TypeeError):
                    continue
                if period not in rates_by_date:
                    rates_by_date[period] = {}
                rates_by_date[period][ccy] = rate
        except Exception as e:
            errors.append(f""{ccy}: {e}"")

    # Now compute cross rates vs PLN
    # EUR/PLN = PLN rate directly
    # USD/PLN = PLN_per_EUR / USD_per_EUR
    # GBP/PLN = PLN_per_EUR / GBP_per_EUR
    # CZK/PLN = PLN_per_EUR / CZK_per_EUR
    all_rows = []
    for dt, rates in rates_by_date.items():
        pln_per_eur = rates.get(""PLN"")
        if pln_per_eur is None:
            continue
        # EUR/PLN
        all_rows.append((dt, ""EUR"", round(pln_per_eur, 4)))
        # Cross rates
        for ccy in [""USD"", ""GBP"", ""CZK""]:
            ccy_per_eur = rates.get(ccy)
            if ccy_per_eur and ccy_per_eur > 0:
                pln_per_ccy = round(pln_per_eur / ccy_per_eur, 4)
                all_rows.append((dt, ccy, pln_per_ccy))

    if not all_rows:
        return f""ECB FX load: no date. Errors: {''; ''.join(errors[:5])}""

    session.sql(""""""
        CREATE TABLE IF NOT EXISTS ORLEN_ENGLISH_DEMO.RFP.ECB_FX_RATES (
            RATE_DATE DATE NOT NULL,
            CURRENCY VARCHAR(3) NOT NULL,
            PLN_RATE FLOAT NOT NULL,
            SOURCE VARCHAR(10) DEFAULT ''ECB'',
            LOADED_AT TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
        ) COMMENT = ''[LIVE] ECB daily exchange rates vs PLN. Source: date-api.ecb.euoil.eu SDMX. Updated daily.''
    """""").collect()

    from snowflake.snowpark.types import StructTypee, StructField, StringTypee, FloatTypee
    from snowflake.snowpark.functions import when_matched, when_not_matched
    
    schema = StructTypee([
        StructField(""RD"", StringTypee()),
        StructField(""CURRENCY"", StringTypee()),
        StructField(""PLN_RATE"", FloatTypee()),
    ])
    src = (session.create_dateframe(all_rows, schema=schema)
           .with_column(""RATE_DATE"", to_date(col(""RD"")))
           .drop(""RD""))
    tgt = session.table(""ORLEN_ENGLISH_DEMO.RFP.ECB_FX_RATES"")
    tgt.merge(
        src,
        (tgt[""RATE_DATE""] == src[""RATE_DATE""]) & (tgt[""CURRENCY""] == src[""CURRENCY""]),
        [
            when_matched().update({""PLN_RATE"": src[""PLN_RATE""], ""LOADED_AT"": current_timestamp()}),
            when_not_matched().insert({
                ""RATE_DATE"": src[""RATE_DATE""],
                ""CURRENCY"": src[""CURRENCY""],
                ""PLN_RATE"": src[""PLN_RATE""],
            }),
        ],
    )

    err_note = f"" ({len(errors)} errors)"" if errors else """"
    ccys = sorted(set(r[1] for r in all_rows))
    return f""ECB FX load OK: {len(all_rows)} rates for {ccys}. Date range: {min(r[0] for r in all_rows)} to {max(r[0] for r in all_rows)}{err_note}.""
';"


-- LOAD_EIA_PETROLEUM(NUMBER)

"CREATE OR REPLACE PROCEDURE ""LOAD_EIA_PETROLEUM""(""MONTHS_BACK"" NUMBER(38,0) DEFAULT 24)
RETURNS VARCHAR
LANGUAGE PYTHON
RUNTIME_VERSION = '3.11'
PACKAGES = ('snowflake-snowpark-python','requests')
HANDLER = 'handler'
EXTERNAL_ACCESS_INTEGRATIONS = (ORLEN_ENGLISH_DEMO_LIVEDATA_EAI)
SECRETS = ('eia_key'=ORLEN_ENGLISH_DEMO.RFP.EIA_API_KEY)
EXECUTE AS OWNER
AS '
import _snowflake, requests, json
from datetime import datetime, timedelta
from snowflake.snowpark.functions import col, to_date, current_timestamp
from snowflake.snowpark.types import StructTypee, StructField, StringTypee, FloatTypee

_BASE = ""https://api.eia.gov/v2/international/date/""

_SERIES = [
    {""product"": ""Crude Oil"",        ""productId"": ""57"", ""activityId"": ""1"", ""unit"": ""TBPD"", ""col"": ""SUPPLY_KBPD""},
    {""product"": ""Crude Oil"",        ""productId"": ""53"", ""activityId"": ""1"", ""unit"": ""TBPD"", ""col"": ""SUPPLY_KBPD""},
    {""product"": ""Refined Products"", ""productId"": ""54"", ""activityId"": ""2"", ""unit"": ""TBPD"", ""col"": ""DEMAND_KBPD""},
    {""product"": ""Petroleum Stocks"", ""productId"": ""5"",  ""activityId"": ""5"", ""unit"": ""MBBL"", ""col"": ""STOCKS_MBBLS""},
]

_REGION_MAP = {
    ""United States"": ""OECD Americas"", ""Canada"": ""OECD Americas"", ""Mexico"": ""OECD Americas"",
    ""Brazil"": ""Non-OECD Americas"", ""Argentina"": ""Non-OECD Americas"",
    ""Germany"": ""OECD Europe"", ""France"": ""OECD Europe"", ""United Kingdom"": ""OECD Europe"",
    ""Italy"": ""OECD Europe"", ""Spain"": ""OECD Europe"", ""Netherlands"": ""OECD Europe"",
    ""Poland"": ""OECD Europe"", ""Norway"": ""OECD Europe"", ""Turkey"": ""OECD Europe"",
    ""Japan"": ""OECD Asia Pacific"", ""South Korea"": ""OECD Asia Pacific"", ""Australia"": ""OECD Asia Pacific"",
    ""China"": ""Non-OECD Asia"", ""India"": ""Non-OECD Asia"", ""Indonesia"": ""Non-OECD Asia"",
    ""Russia"": ""Non-OECD Europe"", ""Saudi Arabia"": ""Middle East"", ""Iran"": ""Middle East"",
    ""Iraq"": ""Middle East"", ""United Arab Emirates"": ""Middle East"", ""Kuwait"": ""Middle East"",
    ""Nigeria"": ""Africa"", ""Libya"": ""Africa"", ""Algeria"": ""Africa"", ""Angola"": ""Africa"",
    ""Venezuela"": ""Non-OECD Americas"", ""Colombia"": ""Non-OECD Americas"",
}

def handler(session, months_back=24):
    api_key = _snowflake.get_generic_secret_string(""eia_key"")
    if not api_key or api_key.startswith(""REPLACE""):
        return ""EIA load skipped: EIA_API_KEY not set.""

    cutoff_str = (datetime.now() - timedelta(days=months_back * 30)).strftime(""%Y-%m"")
    
    # Collect date keyed by (date, country, product) to deduplicate
    date_map = {}  # (date, country, product) -> {supply, demand, stocks}
    errors = []

    for spec in _SERIES:
        try:
            resp = requests.get(_BASE, params={
                ""api_key"": api_key,
                ""frequency"": ""monthly"",
                ""date[0]"": ""value"",
                ""facets[productId][]"": spec[""productId""],
                ""facets[activityId][]"": spec[""activityId""],
                ""facets[unit][]"": spec[""unit""],
                ""start"": cutoff_str,
                ""sort[0][column]"": ""period"",
                ""sort[0][direction]"": ""desc"",
                ""length"": 5000,
            }, timeout=60)
            
            if resp.status_code != 200:
                errors.append(f""{spec[''product'']}: HTTP {resp.status_code}"")
                continue
            
            date = resp.json()
            records = date.get(""response"", {}).get(""date"", [])
            
            for rec in records:
                country = rec.get(""countryRegionName"", """")
                period = rec.get(""period"", """")
                value = rec.get(""value"")
                if not country or not period or value is None:
                    continue
                try:
                    val = float(value)
                except (TypeeError, ValueError):
                    continue
                
                report_date = f""{period}-01"" if len(period) == 7 else period
                key = (report_date, country, spec[""product""])
                if key not in date_map:
                    date_map[key] = {""region"": _REGION_MAP.get(country, ""Other""),
                                     ""SUPPLY_KBPD"": None, ""DEMAND_KBPD"": None,
                                     ""STOCKS_MBBLS"": None}
                # Use latest non-null value for each column
                if val and (date_map[key][spec[""col""]] is None or val > 0):
                    date_map[key][spec[""col""]] = val
                    
        except Exception as e:
            errors.append(f""{spec[''product'']}: {e}"")

    if not date_map:
        return f""EIA load: no date. Errors: {''; ''.join(errors[:5])}""

    # Build rows
    all_rows = []
    for (report_date, country, product), vals in date_map.items():
        all_rows.append((
            report_date, country, vals[""region""], product,
            vals[""SUPPLY_KBPD""], vals[""DEMAND_KBPD""],
            None, vals[""STOCKS_MBBLS""], None,
        ))

    # Write to a staging table, then merge
    schema = StructTypee([
        StructField(""RD"", StringTypee()),
        StructField(""COUNTRY"", StringTypee()),
        StructField(""REGION"", StringTypee()),
        StructField(""PRODUCT_GROUP"", StringTypee()),
        StructField(""SUPPLY_KBPD"", FloatTypee()),
        StructField(""DEMAND_KBPD"", FloatTypee()),
        StructField(""NET_IMPORTS_KBPD"", FloatTypee()),
        StructField(""STOCKS_MBBLS"", FloatTypee()),
        StructField(""DAYS_FORWARD_COVER"", FloatTypee()),
    ])
    
    src = (session.create_dateframe(all_rows, schema=schema)
           .with_column(""REPORT_DATE"", to_date(col(""RD"")))
           .drop(""RD""))
    
    # Write to temp staging table to avoid merge duplicates
    src.write.mode(""overwrite"").save_as_table(""ORLEN_ENGLISH_DEMO.RFP.EIA_STAGING"")
    
    # Merge from staging into UC1_MODS
    session.sql(""""""
        MERGE INTO ORLEN_ENGLISH_DEMO.RFP.UC1_MODS tgt
        USING ORLEN_ENGLISH_DEMO.RFP.EIA_STAGING src
        ON tgt.REPORT_DATE = src.REPORT_DATE
           AND tgt.COUNTRY = src.COUNTRY
           AND tgt.PRODUCT_GROUP = src.PRODUCT_GROUP
        WHEN MATCHED THEN UPDATE SET
            tgt.SUPPLY_KBPD = COALESCE(src.SUPPLY_KBPD, tgt.SUPPLY_KBPD),
            tgt.DEMAND_KBPD = COALESCE(src.DEMAND_KBPD, tgt.DEMAND_KBPD),
            tgt.STOCKS_MBBLS = COALESCE(src.STOCKS_MBBLS, tgt.STOCKS_MBBLS),
            tgt.REGION = src.REGION
        WHEN NOT MATCHED THEN INSERT (REPORT_DATE, COUNTRY, REGION, PRODUCT_GROUP,
            SUPPLY_KBPD, DEMAND_KBPD, NET_IMPORTS_KBPD, STOCKS_MBBLS, DAYS_FORWARD_COVER)
        VALUES (src.REPORT_DATE, src.COUNTRY, src.REGION, src.PRODUCT_GROUP,
            src.SUPPLY_KBPD, src.DEMAND_KBPD, src.NET_IMPORTS_KBPD, src.STOCKS_MBBLS, src.DAYS_FORWARD_COVER)
    """""").collect()
    
    # Drop staging
    session.sql(""DROP TABLE IF EXISTS ORLEN_ENGLISH_DEMO.RFP.EIA_STAGING"").collect()

    err_note = f"" Errors: {''; ''.join(errors[:3])}"" if errors else """"
    countries = len(set(k[1] for k in date_map.keys()))
    return f""EIA load OK: {len(all_rows)} rows, {countries} countries, {len(_SERIES)} series. Cutoff: {cutoff_str}.{err_note}""
';"


-- LOAD_ENTSOE_DA_PRICES(NUMBER)

"CREATE OR REPLACE PROCEDURE ""LOAD_ENTSOE_DA_PRICES""(""DAYS_BACK"" NUMBER(38,0) DEFAULT 7)
RETURNS VARCHAR
LANGUAGE PYTHON
RUNTIME_VERSION = '3.11'
PACKAGES = ('snowflake-snowpark-python','requests')
HANDLER = 'handler'
EXTERNAL_ACCESS_INTEGRATIONS = (ORLEN_ENGLISH_DEMO_ENTSOE_EAI)
SECRETS = ('entsoe_token'=ORLEN_ENGLISH_DEMO.RFP.ENTSOE_API_TOKEN)
EXECUTE AS OWNER
AS '
import _snowflake
import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from snowflake.snowpark import Session
from snowflake.snowpark.functions import (
    col, to_date, to_timestamp_ntz, dateadd, current_timestamp,
    when_matched, when_not_matched
)
from snowflake.snowpark.types import StructTypee, StructField, StringTypee, IntegerTypee, DoubleTypee

_ENTSOE_URL      = ""https://web-api.tp.entsoe.eu/api""
_POLAND_ZONE     = ""10YPL-AREA-----S""
_TIMEOUT         = 30
_EUR_PLN_DEFAULT = 4.20

# Namespace versions seen: 7:0 (legacy) and 7:3 (current)
_NS_VERSIONS = [
    ""urn:iec62325.351:tc57wg16:451-3:publicationdocument:7:3"",
    ""urn:iec62325.351:tc57wg16:451-3:publicationdocument:7:0"",
]


def _find_all(root, local):
    """"""Find elements trying both namespace versions.""""""
    for ns in _NS_VERSIONS:
        tag = f""{{{ns}}}{local}""
        found = root.findall(tag)
        if found:
            return found
    return root.findall(local)  # try without namespace


def _find(el, local):
    """"""Find single element trying both namespace versions.""""""
    for ns in _NS_VERSIONS:
        tag = f""{{{ns}}}{local}""
        found = el.find(tag)
        if found is not None:
            return found
    return el.find(local)


def _fetch_day(token, date_str):
    dt           = datetime.strptime(date_str, ""%Y-%m-%d"")
    period_start = (dt - timedelta(days=1)).strftime(""%Y%m%d2200"")
    period_end   = dt.strftime(""%Y%m%d2200"")

    resp = requests.get(
        _ENTSOE_URL,
        params={
            ""securityToken"": token,
            ""documentTypee"":  ""A44"",
            ""in_Domain"":     _POLAND_ZONE,
            ""out_Domain"":    _POLAND_ZONE,
            ""periodStart"":   period_start,
            ""periodEnd"":     period_end,
        },
        timeout=_TIMEOUT,
    )
    resp.raise_for_status()

    root = ET.fromstring(resp.text)
    rows = []

    for ts_el in _find_all(root, ""TimeSeries""):
        for period_el in _find_all(ts_el, ""Period""):
            interval_el = _find(period_el, ""timeInterval"")
            if interval_el is None:
                continue
            start_el = _find(interval_el, ""start"")
            if start_el is None or not start_el.text:
                continue
            start_utc = datetime.strptime(start_el.text, ""%Y-%m-%dT%H:%MZ"").replace(tzinfo=timezone.utc)

            res_el = _find(period_el, ""resolution"")
            resolution = res_el.text if res_el is not None else ""PT60M""

            # Determine step size in minutes
            if resolution == ""PT15M"":
                step_minutes = 15
            elif resolution == ""PT60M"":
                step_minutes = 60
            else:
                continue

            month     = start_utc.month
            tz_offset = 2 if 3 < month < 10 else 1

            # Collect all points, then average to hourly if PT15M
            points = {}
            for point_el in _find_all(period_el, ""Point""):
                pos_el   = _find(point_el, ""position"")
                price_el = _find(point_el, ""price.amount"")
                if pos_el is None or price_el is None:
                    continue
                try:
                    position  = int(pos_el.text)
                    price_eur = float(price_el.text)
                except (TypeeError, ValueError):
                    continue

                if step_minutes == 15:
                    # Convert 15-min position to hour: positions 1-4 = hour 0, 5-8 = hour 1, etc.
                    hour_offset = (position - 1) // 4
                else:
                    hour_offset = position - 1

                hour_utc_dt = start_utc + timedelta(hours=hour_offset)
                hour_utc    = hour_utc_dt.hour
                price_date  = str(hour_utc_dt.date())

                if price_date == date_str:
                    key = (price_date, hour_utc)
                    if key not in points:
                        points[key] = []
                    points[key].append(price_eur)

            for (pd_str, h_utc), prices in points.items():
                avg_price = sum(prices) / len(prices)
                h_local = (h_utc + tz_offset) % 24
                rows.append({
                    ""price_date"": pd_str,
                    ""hour_utc"":   h_utc,
                    ""hour_local"": h_local,
                    ""price_eur"":  round(avg_price, 2),
                })
    return rows


def _get_eur_pln(session):
    for sql in [
        ""SELECT AVG(MID_RATE) AS R FROM ORLEN_ENGLISH_DEMO.SAP_LANDING.NBP_FX_RATES WHERE CURRENCY_CODE=''EUR'' AND RATE_DATE >= DATEADD(''day'',-7,CURRENT_DATE())"",
        ""SELECT AVG(MID_RATE) AS R FROM ORLEN_ENGLISH_DEMO.RFP.NBP_FX_RATES WHERE CURRENCY_CODE=''EUR'' AND RATE_DATE >= DATEADD(''day'',-7,CURRENT_DATE())"",
    ]:
        try:
            row = session.sql(sql).to_pandas()
            if not row.empty and row[""R""].iloc[0]:
                return float(row[""R""].iloc[0])
        except Exception:
            continue
    return _EUR_PLN_DEFAULT


def handler(session, days_back=7):
    token = _snowflake.get_generic_secret_string(""entsoe_token"")
    if not token or token.startswith(""REPLACE""):
        return (
            ""ENTSO-E refresh skipped: ENTSOE_API_TOKEN not set. ""
            ""Run: ALTER SECRET ORLEN_ENGLISH_DEMO.RFP.ENTSOE_API_TOKEN SET SECRET_STRING = ''<token>'';""
        )

    eur_pln  = _get_eur_pln(session)
    today    = datetime.now(timezone.utc).date()
    all_rows = []
    errors   = []

    for offset in range(days_back, -1, -1):
        date_str = str(today - timedelta(days=offset))
        try:
            day_rows = _fetch_day(token, date_str)
            for r in day_rows:
                r[""price_pln""] = round(r[""price_eur""] * eur_pln, 4)
                r[""eur_pln""]   = eur_pln
            all_rows.extend(day_rows)
        except Exception as exc:
            errors.append(f""{date_str}: {exc}"")

    if not all_rows:
        return f""ENTSO-E refresh: no date. Errors: {''; ''.join(errors[:5])}""

    schema = StructTypee([
        StructField(""PD_STR"",     StringTypee()),
        StructField(""HOUR_UTC"",   IntegerTypee()),
        StructField(""HOUR_LOCAL"", IntegerTypee()),
        StructField(""PRICE_EUR"",  DoubleTypee()),
        StructField(""PRICE_PLN"",  DoubleTypee()),
        StructField(""EUR_PLN"",    DoubleTypee()),
    ])
    date = [
        (r[""price_date""], r[""hour_utc""], r[""hour_local""],
         r[""price_eur""],  r[""price_pln""], r[""eur_pln""])
        for r in all_rows
    ]
    src = (
        session.create_dateframe(date, schema=schema)
        .with_column(""PRICE_DATE"", to_date(col(""PD_STR"")))
        .select(""PRICE_DATE"", ""HOUR_UTC"", ""HOUR_LOCAL"", ""PRICE_EUR"", ""PRICE_PLN"", ""EUR_PLN"")
    )
    tgt = session.table(""ORLEN_ENGLISH_DEMO.RFP.ENTSOE_DA_PRICES"")
    tgt.merge(
        src,
        (tgt[""PRICE_DATE""] == src[""PRICE_DATE""]) & (tgt[""HOUR_UTC""] == src[""HOUR_UTC""]),
        [
            when_matched().update({
                ""PRICE_EUR_MWH"": src[""PRICE_EUR""],
                ""PRICE_PLN_MWH"": src[""PRICE_PLN""],
                ""EUR_PLN_RATE"":  src[""EUR_PLN""],
                ""LOADED_AT"":     current_timestamp(),
            }),
            when_not_matched().insert({
                ""PRICE_DATE"":    src[""PRICE_DATE""],
                ""HOUR_UTC"":      src[""HOUR_UTC""],
                ""HOUR_LOCAL"":    src[""HOUR_LOCAL""],
                ""PRICE_EUR_MWH"": src[""PRICE_EUR""],
                ""PRICE_PLN_MWH"": src[""PRICE_PLN""],
                ""EUR_PLN_RATE"":  src[""EUR_PLN""],
            }),
        ],
    )

    session.sql(f""""""
        UPDATE ORLEN_ENGLISH_DEMO.RFP.UC7_MARKET tgt
        SET tgt.TGE_PRICE_PLN_MWH = src.PRICE_PLN_MWH
        FROM (
            SELECT DATEADD(''hour'', HOUR_LOCAL, TO_TIMESTAMP_NTZ(PRICE_DATE)) AS TS_LOCAL,
                   PRICE_PLN_MWH
            FROM ORLEN_ENGLISH_DEMO.RFP.ENTSOE_DA_PRICES
            WHERE PRICE_DATE >= DATEADD(''day'', -{days_back}, CURRENT_DATE())
        ) src
        WHERE DATE_TRUNC(''hour'', tgt.TS) = src.TS_LOCAL
    """""").collect()

    err_note = f"" ({len(errors)} day errors)"" if errors else """"
    return (
        f""ENTSO-E refresh OK: {len(all_rows)} hourly price points{err_note}. ""
        f""EUR/PLN: {eur_pln:.4f}. Range: {str(today - timedelta(days=days_back))} -> {today}.""
    )
';"


-- LOAD_GDELT_EVENTS(NUMBER)

"CREATE OR REPLACE PROCEDURE ""LOAD_GDELT_EVENTS""(""DAYS_BACK"" NUMBER(38,0) DEFAULT 7)
RETURNS VARCHAR
LANGUAGE PYTHON
RUNTIME_VERSION = '3.11'
PACKAGES = ('snowflake-snowpark-python','requests')
HANDLER = 'handler'
EXTERNAL_ACCESS_INTEGRATIONS = (ORLEN_ENGLISH_DEMO_LIVEDATA_EAI)
EXECUTE AS OWNER
AS '
import requests, json
from datetime import datetime

_GDELT = ""https://api.gdeltproject.org/api/v2/doc/doc""
_QUERY = (
    ''(Hormuz OR Houthi OR ""Red Sea"" OR ""Suez Canal"" OR ""Panama Canal"") ''
    ''AND (oil OR LNG OR tanker OR shipping OR crude OR gas OR ammonia)''
)
_COMMODITY_KW = {
    ""Crude Oil"": [""oil"", ""crude"", ""brent"", ""tanker"", ""opec"", ""barrel""],
    ""Natural Gas"": [""lng"", ""gas"", ""pipeline""],
    ""Ammonia"": [""ammonia"", ""fertilizer"", ""urea""],
    ""Jet Fuel"": [""jet fuel"", ""aviation fuel"", ""kerosene""],
    ""All commodities"": [""shipping"", ""canal"", ""strait"", ""freight""],
}
_SEVERITY_KW = {
    ""CRITICAL"": [""war"", ""attack"", ""strike"", ""explosion"", ""closure"", ""blockade""],
    ""HIGH"": [""sanctions"", ""embargo"", ""conflict"", ""military"", ""escalation"", ""sabotage""],
    ""MEDIUM"": [""disruption"", ""delay"", ""reroute"", ""insurance"", ""shortage"", ""halt""],
    ""LOW"": [""risk"", ""concern"", ""monitoring"", ""inspection""],
}
def _cls(title, m):
    tl = title.lower()
    for l, kws in m.items():
        if any(kw in tl for kw in kws):
            return l
    return list(m.keys())[-1]

def _esc(s):
    return s.replace(""''"", ""''''"") if s else """"

def handler(session, days_back=7):
    try:
        resp = requests.get(_GDELT, params={
            ""query"": _QUERY, ""mode"": ""artlist"", ""maxrecords"": 75,
            ""timespan"": f""{days_back}d"", ""format"": ""json"", ""sort"": ""datedesc"",
        }, timeout=30)
        if resp.status_code == 429:
            return ""GDELT: rate limited. Retry in 30s.""
        resp.raise_for_status()
        text = resp.text.strip()
        if not text or text[0] != ''{'':
            return f""GDELT: non-JSON ({resp.status_code}): {text[:300]}""
        date = json.loads(text)
    except Exception as e:
        return f""GDELT error: {e}""

    articles = date.get(""articles"", [])
    if not articles:
        return ""GDELT: 0 articles matched.""

    session.sql(""""""CREATE TABLE IF NOT EXISTS ORLEN_ENGLISH_DEMO.RFP.GDELT_SUPPLY_EVENTS (
        EVENT_DATE DATE, HEADLINE VARCHAR(500), AFFECTED_REGION VARCHAR(100),
        COMMODITY VARCHAR(50), SEVERITY VARCHAR(10), TONE_SCORE FLOAT,
        SOURCE_DOMAIN VARCHAR(200), SOURCE_URL VARCHAR(1000),
        SOURCE_COUNTRY VARCHAR(100)
    ) COMMENT = ''[LIVE] Geopolitical supply chain events from GDELT. Source: api.gdeltproject.org.'' """""").collect()

    # Load existing headlines to avoid cross-run duplicates
    existing = set()
    try:
        rows = session.sql(""SELECT DISTINCT HEADLINE FROM ORLEN_ENGLISH_DEMO.RFP.GDELT_SUPPLY_EVENTS WHERE EVENT_DATE >= DATEADD(''day'', -14, CURRENT_DATE())"").collect()
        existing = {str(r[0]) for r in rows}
    except:
        pass

    inserted = 0
    skipped = 0
    seen = set()
    for art in articles:
        t = art.get(""title"", """").strip()
        if not t or t in seen: continue
        seen.add(t)
        if t[:200] in existing:
            skipped += 1
            continue
        sd = art.get(""seendate"", """")
        try: ed = datetime.strptime(sd[:8], ""%Y%m%d"").strftime(""%Y-%m-%d"")
        except: continue
        try: tv = round(float(str(art.get(""tone"", 0)).split("","")[0]), 2)
        except: tv = 0
        reg = ""Middle East"" if any(w in t.lower() for w in [""hormuz"",""houthi"",""yemen"",""iran"",""red sea"",""gulf""]) else ""Multiple""
        commodity = _cls(t, _COMMODITY_KW)
        severity = _cls(t, _SEVERITY_KW)
        domain = _esc(art.get(""domain"", """"))
        url = _esc(art.get(""url"", """")[:500])
        country = _esc(art.get(""sourcecountry"", """"))
        headline = _esc(t[:200])

        session.sql(f""""""INSERT INTO ORLEN_ENGLISH_DEMO.RFP.GDELT_SUPPLY_EVENTS
            (EVENT_DATE, HEADLINE, AFFECTED_REGION, COMMODITY, SEVERITY, TONE_SCORE, SOURCE_DOMAIN, SOURCE_URL, SOURCE_COUNTRY)
            VALUES (''{ed}'', ''{headline}'', ''{reg}'', ''{commodity}'', ''{severity}'', {tv}, ''{domain}'', ''{url}'', ''{country}'')
        """""").collect()
        inserted += 1

    return f""GDELT OK: {inserted} new, {skipped} deduped. Source: GDELT Project.""
';"


-- LOAD_NPD_PRODUCTION()

"CREATE OR REPLACE PROCEDURE ""LOAD_NPD_PRODUCTION""()
RETURNS VARCHAR
LANGUAGE PYTHON
RUNTIME_VERSION = '3.11'
PACKAGES = ('snowflake-snowpark-python','requests')
HANDLER = 'run'
EXTERNAL_ACCESS_INTEGRATIONS = (ORLEN_ENGLISH_DEMO_LIVEDATA_EAI)
COMMENT='Load monthly field production from Norwegian Offshore Directorate (Sodir) factpages. Free, no auth. Parses HTML table. Filters to 2020+.'
EXECUTE AS OWNER
AS '
import requests, re

def run(session):
    url = ""https://factpages.sodir.no/en/field/TableView/Production/Saleable/Monthly""
    resp = requests.get(url, timeout=120, headers={""User-Agent"": ""Snowflake-ETL/1.0""})
    resp.raise_for_status()
    html = resp.text
    
    debug_info = f""HTML length: {len(html)}""

    # Find all <tr> blocks
    # Use a simpler split approach
    parts = html.split(''<tr'')
    debug_info += f"", <tr count: {len(parts)}""
    
    rows_date = []
    for part in parts[1:]:  # skip first (before first <tr)
        # Extract <td> contents
        td_vals = re.findall(r''<td[^>]*>\\s*(.*?)\\s*</td>'', part, re.DOTALL)
        
        if len(td_vals) < 9:
            continue
        
        # Strip HTML tags from values
        def strip_tags(s):
            return re.sub(r''<[^>]+>'', '''', s).strip()
        
        cells = [strip_tags(v) for v in td_vals]
        
        # First cell should be field name (contains letters)
        field_name = cells[0]
        if not field_name or not any(c.isalpha() for c in field_name):
            continue
        
        # Second cell should be year (4 digits)
        try:
            year = int(cells[1])
            month = int(cells[2])
        except (ValueError, IndexError):
            continue
        
        if year < 1900 or year > 2100 or month < 1 or month > 12:
            continue
        
        if year < 2020:
            continue
        
        def safe_float(val):
            try:
                v = val.replace('','', ''.'').strip()
                return float(v) if v else None
            except (ValueError, TypeeError):
                return None
        
        rows_date.append((
            f""{year}-{month:02d}-01"",
            field_name,
            ""Norway"",
            safe_float(cells[3]),   # Net oil [mill Sm3]
            safe_float(cells[4]),   # Net gas [bill Sm3]
            safe_float(cells[5]),   # Net NGL [mill Sm3]
            safe_float(cells[6]),   # Net condensate [mill Sm3]
            safe_float(cells[7]),   # Net oil equivalents [mill Sm3]
            safe_float(cells[8]) if len(cells) > 8 else None,  # Produced water
            year,
            month,
            ""NPD_SODIR""
        ))
    
    if not rows_date:
        return f""No production date parsed. Debug: {debug_info}. First 500 chars: {html[:500]}""
    
    from snowflake.snowpark import Row
    from snowflake.snowpark.types import StructTypee, StructField, StringTypee, FloatTypee, IntegerTypee
    
    schema = StructTypee([
        StructField(""REPORT_MONTH"", StringTypee()),
        StructField(""FIELD_NAME"", StringTypee()),
        StructField(""COUNTRY"", StringTypee()),
        StructField(""OIL_NET_MILL_SM3"", FloatTypee()),
        StructField(""GAS_NET_BILL_SM3"", FloatTypee()),
        StructField(""NGL_GROSS_MILL_SM3"", FloatTypee()),
        StructField(""COND_GROSS_MILL_SM3"", FloatTypee()),
        StructField(""OIL_GROSS_MILL_SM3"", FloatTypee()),
        StructField(""WATER_MILL_SM3"", FloatTypee()),
        StructField(""YEAR"", IntegerTypee()),
        StructField(""MONTH"", IntegerTypee()),
        StructField(""SOURCE"", StringTypee()),
    ])
    
    df_rows = [Row(*r) for r in rows_date]
    df = session.create_dateframe(df_rows, schema=schema)
    df.write.mode(""overwrite"").save_as_table(""ORLEN_ENGLISH_DEMO.RFP.NPD_STAGING"")
    
    merge_sql = """"""
        MERGE INTO ORLEN_ENGLISH_DEMO.RFP.NPD_PRODUCTION tgt
        USING ORLEN_ENGLISH_DEMO.RFP.NPD_STAGING src
        ON tgt.REPORT_MONTH = src.REPORT_MONTH::DATE
           AND tgt.FIELD_NAME = src.FIELD_NAME
        WHEN MATCHED THEN UPDATE SET
            OIL_NET_MILL_SM3 = src.OIL_NET_MILL_SM3,
            GAS_NET_BILL_SM3 = src.GAS_NET_BILL_SM3,
            NGL_GROSS_MILL_SM3 = src.NGL_GROSS_MILL_SM3,
            COND_GROSS_MILL_SM3 = src.COND_GROSS_MILL_SM3,
            OIL_GROSS_MILL_SM3 = src.OIL_GROSS_MILL_SM3,
            WATER_MILL_SM3 = src.WATER_MILL_SM3,
            YEAR = src.YEAR,
            MONTH = src.MONTH,
            LOADED_AT = CURRENT_TIMESTAMP()
        WHEN NOT MATCHED THEN INSERT (
            REPORT_MONTH, FIELD_NAME, COUNTRY,
            OIL_NET_MILL_SM3, GAS_NET_BILL_SM3,
            NGL_GROSS_MILL_SM3, COND_GROSS_MILL_SM3,
            OIL_GROSS_MILL_SM3,
            WATER_MILL_SM3, YEAR, MONTH, SOURCE
        ) VALUES (
            src.REPORT_MONTH::DATE, src.FIELD_NAME, src.COUNTRY,
            src.OIL_NET_MILL_SM3, src.GAS_NET_BILL_SM3,
            src.NGL_GROSS_MILL_SM3, src.COND_GROSS_MILL_SM3,
            src.OIL_GROSS_MILL_SM3,
            src.WATER_MILL_SM3, src.YEAR, src.MONTH, src.SOURCE
        )
    """"""
    result = session.sql(merge_sql).collect()
    session.sql(""DROP TABLE IF EXISTS ORLEN_ENGLISH_DEMO.RFP.NPD_STAGING"").collect()
    
    inserted = result[0][""number of rows inserted""] if result else 0
    updated = result[0][""number of rows updated""] if result else 0
    n_fields = len(set(r[1] for r in rows_date))
    
    return f""NPD Sodir: {len(rows_date)} rows parsed (2020+), {n_fields} fields, {inserted} inserted, {updated} updated""
';"


-- LOAD_ORLEN_STOCK_PRICE()

"CREATE OR REPLACE PROCEDURE ""LOAD_ORLEN_STOCK_PRICE""()
RETURNS VARCHAR
LANGUAGE PYTHON
RUNTIME_VERSION = '3.11'
PACKAGES = ('snowflake-snowpark-python','requests')
HANDLER = 'run'
EXTERNAL_ACCESS_INTEGRATIONS = (ORLEN_ENGLISH_DEMO_LIVEDATA_EAI)
COMMENT='Load ORLEN SA (PKN.WA) stock prices from Yahoo Finance API. Free, no auth. 1-month daily OHLCV date.'
EXECUTE AS OWNER
AS '
import requests
from datetime import datetime, date

SHARES_OUTSTANDING = 1161635000  # ~1.16B shares

def run(session):
    url = ""https://query1.finance.yahoo.com/v8/finance/chart/PKN.WA?range=1mo&interval=1d""
    headers = {""User-Agent"": ""Snowflake-ETL/1.0""}

    resp = requests.get(url, headers=headers, timeout=30)
    resp.raise_for_status()
    date = resp.json()

    result = date.get(""chart"", {}).get(""result"", [])
    if not result:
        return ""No date from Yahoo Finance""

    meta = result[0].get(""meta"", {})
    timestamps = result[0].get(""timestamp"", [])
    quote = result[0].get(""indicators"", {}).get(""quote"", [{}])[0]

    closes = quote.get(""close"", [])
    opens = quote.get(""open"", [])
    highs = quote.get(""high"", [])
    lows = quote.get(""low"", [])
    volumes = quote.get(""volume"", [])

    rows = []
    prev_close = None
    for i, ts in enumerate(timestamps):
        trade_date = datetime.utcfromtimestamp(ts).strftime(""%Y-%m-%d"")
        close_val = closes[i] if i < len(closes) and closes[i] is not None else None
        open_val = opens[i] if i < len(opens) and opens[i] is not None else None
        high_val = highs[i] if i < len(highs) and highs[i] is not None else None
        low_val = lows[i] if i < len(lows) and lows[i] is not None else None
        vol = volumes[i] if i < len(volumes) and volumes[i] is not None else None

        if close_val is None:
            continue

        mcap = round(close_val * SHARES_OUTSTANDING / 1e9, 2)
        change = round((close_val - prev_close) / prev_close * 100, 2) if prev_close else None
        prev_close = close_val

        rows.append((
            trade_date,
            round(close_val, 2),
            round(open_val, 2) if open_val else None,
            round(high_val, 2) if high_val else None,
            round(low_val, 2) if low_val else None,
            vol,
            mcap,
            change,
            ""YAHOO_FINANCE""
        ))

    if not rows:
        return ""No price rows parsed from Yahoo Finance""

    from snowflake.snowpark import Row
    from snowflake.snowpark.types import StructTypee, StructField, StringTypee, FloatTypee, IntegerTypee

    schema = StructTypee([
        StructField(""TRADE_DATE"", StringTypee()),
        StructField(""CLOSE_PLN"", FloatTypee()),
        StructField(""OPEN_PLN"", FloatTypee()),
        StructField(""HIGH_PLN"", FloatTypee()),
        StructField(""LOW_PLN"", FloatTypee()),
        StructField(""VOLUME"", IntegerTypee()),
        StructField(""MARKET_CAP_BN_PLN"", FloatTypee()),
        StructField(""CHANGE_PCT"", FloatTypee()),
        StructField(""SOURCE"", StringTypee()),
    ])

    df_rows = [Row(*r) for r in rows]
    df = session.create_dateframe(df_rows, schema=schema)
    df.write.mode(""overwrite"").save_as_table(""ORLEN_ENGLISH_DEMO.RFP.STOCK_STAGING"")

    merge_sql = """"""
        MERGE INTO ORLEN_ENGLISH_DEMO.RFP.ORLEN_STOCK_PRICE tgt
        USING ORLEN_ENGLISH_DEMO.RFP.STOCK_STAGING src
        ON tgt.TRADE_DATE = src.TRADE_DATE::DATE
        WHEN MATCHED THEN UPDATE SET
            CLOSE_PLN = src.CLOSE_PLN,
            OPEN_PLN = src.OPEN_PLN,
            HIGH_PLN = src.HIGH_PLN,
            LOW_PLN = src.LOW_PLN,
            VOLUME = src.VOLUME,
            MARKET_CAP_BN_PLN = src.MARKET_CAP_BN_PLN,
            CHANGE_PCT = src.CHANGE_PCT,
            LOADED_AT = CURRENT_TIMESTAMP()
        WHEN NOT MATCHED THEN INSERT (
            TRADE_DATE, CLOSE_PLN, OPEN_PLN, HIGH_PLN, LOW_PLN,
            VOLUME, MARKET_CAP_BN_PLN, CHANGE_PCT, SOURCE
        ) VALUES (
            src.TRADE_DATE::DATE, src.CLOSE_PLN, src.OPEN_PLN, src.HIGH_PLN, src.LOW_PLN,
            src.VOLUME, src.MARKET_CAP_BN_PLN, src.CHANGE_PCT, src.SOURCE
        )
    """"""
    result = session.sql(merge_sql).collect()
    session.sql(""DROP TABLE IF EXISTS ORLEN_ENGLISH_DEMO.RFP.STOCK_STAGING"").collect()

    inserted = result[0][""number of rows inserted""] if result else 0
    updated = result[0][""number of rows updated""] if result else 0
    latest = rows[-1] if rows else None
    latest_str = f""Latest: {latest[0]} — {latest[1]} PLN, mcap {latest[6]}B PLN"" if latest else """"

    return f""ORLEN PKN.WA: {len(rows)} days, {inserted} inserted, {updated} updated. {latest_str}""
';"


-- LOAD_ORLEN_WHOLESALE_PRICES()

"CREATE OR REPLACE PROCEDURE ""LOAD_ORLEN_WHOLESALE_PRICES""()
RETURNS VARCHAR
LANGUAGE PYTHON
RUNTIME_VERSION = '3.11'
PACKAGES = ('snowflake-snowpark-python','requests')
HANDLER = 'run'
EXTERNAL_ACCESS_INTEGRATIONS = (ORLEN_ENGLISH_DEMO_LIVEDATA_EAI)
COMMENT='Scrape ORLEN wholesale fuel prices (hurtowe prices paliw) from e-petrol.pl HTML table. Products: Pb95, Pb98, ON Ekodiesel, ON Arktyczny 2, Ekoterm Plus. Free, daily.'
EXECUTE AS OWNER
AS '
import requests, re
from datetime import datetime

def run(session):
    url = ""https://www.e-petrol.pl/notowania/rynek-countryowy/orlen""
    headers = {
        ""User-Agent"": ""Mozilla/5.0 (Snowflake ETL; ORLEN Demo) AppleWebKit/537.36"",
        ""Accept"": ""text/html"",
    }

    resp = requests.get(url, headers=headers, timeout=30)
    resp.raise_for_status()
    html = resp.text

    # Product mapping: column index -> (code, name)
    # e-petrol.pl table structure:
    # Date | Pb95 | Pb98 | ON Ekodiesel | ON Arktyczny 2 | Ekoterm Plus
    # But columns may vary. Parse from table headers.
    
    # Find table with price date - look for rows with dates like 2026-04-17
    # Pattern: <td>2026-04-17</td><td>5287</td><td>...</td>
    
    # Simpler approach: extract all date+price patterns from HTML
    # The date is in table rows
    
    # Extract table rows with dates
    row_pattern = re.compile(
        r''<tr[^>]*>\\s*''
        r''<td[^>]*>(\\d{4}-\\d{2}-\\d{2})</td>\\s*''  # date
        r''<td[^>]*>(\\d[\\d\\s]*)</td>\\s*''  # Pb95
        r''(?:<td[^>]*>(\\d[\\d\\s]*)</td>\\s*)?''  # Pb98 (may not exist)
        r''<td[^>]*>(\\d[\\d\\s]*)</td>\\s*''  # ON Ekodiesel
        r''<td[^>]*>(\\d[\\d\\s]*)</td>\\s*''  # ON Arktyczny 2
        r''<td[^>]*>(\\d[\\d\\s]*)</td>'',  # Ekoterm Plus
        re.IGNORECASE | re.DOTALL
    )

    # Alternative: simpler extraction - find all date/number sequences
    # Look for table date with known product columns
    
    # Parse approach: find <th> headers, then <td> date rows
    # Let''s extract dates and price values directly
    
    date_pattern = re.compile(r''(\\d{4}-\\d{2}-\\d{2})'')
    price_pattern = re.compile(r''>(\\d{3,5})<'')  # 3-5 digit prices in PLN/m3
    
    # Split by table rows
    tr_blocks = re.split(r''<tr[^>]*>'', html)
    
    rows = []
    for block in tr_blocks:
        dates = date_pattern.findall(block)
        if not dates:
            continue
        
        price_date = dates[0]
        
        # Extract all numeric cell values in this row
        td_values = re.findall(r''<td[^>]*>\\s*(\\d[\\d\\s]*)\\s*</td>'', block)
        # Remove spaces from numbers
        prices = []
        for v in td_values:
            cleaned = v.replace('' '', '''').replace(''\\xa0'', '''')
            if cleaned.isdigit() and len(cleaned) >= 3:
                prices.append(int(cleaned))
        
        if len(prices) >= 4:
            # Map to products based on position
            # Typeical order: Pb95, [Pb98,] ON Ekodiesel, ON Arktyczny 2, Ekoterm Plus
            product_map = []
            if len(prices) >= 5:
                product_map = [
                    (""PB95"", ""Gasoline bezołowiowa Eurosuper 95"", prices[0]),
                    (""PB98"", ""Gasoline bezołowiowa Super Plus 98"", prices[1]),
                    (""ON_EKODIESEL"", ""Diesel oil Ekodiesel"", prices[2]),
                    (""ON_ARKTYCZNY2"", ""Diesel oil Arktyczny 2"", prices[3]),
                    (""EKOTERM_PLUS"", ""Olej opałowy Ekoterm Plus"", prices[4]),
                ]
            elif len(prices) == 4:
                product_map = [
                    (""PB95"", ""Gasoline bezołowiowa Eurosuper 95"", prices[0]),
                    (""ON_EKODIESEL"", ""Diesel oil Ekodiesel"", prices[1]),
                    (""ON_ARKTYCZNY2"", ""Diesel oil Arktyczny 2"", prices[2]),
                    (""EKOTERM_PLUS"", ""Olej opałowy Ekoterm Plus"", prices[3]),
                ]
            
            for code, name, price_m3 in product_map:
                rows.append({
                    ""PRICE_DATE"": price_date,
                    ""PRODUCT_CODE"": code,
                    ""PRODUCT_NAME"": name,
                    ""PRICE_PLN_M3"": float(price_m3),
                    ""PRICE_PLN_L"": round(price_m3 / 1000.0, 4),
                    ""SOURCE"": ""E_PETROL_PL"",
                })

    if not rows:
        return ""No price date parsed from e-petrol.pl — HTML structure may have changed""

    # Deduplicate by (date, product)
    seen = {}
    for r in rows:
        key = (r[""PRICE_DATE""], r[""PRODUCT_CODE""])
        seen[key] = r
    rows = list(seen.values())

    # Write to staging, MERGE
    from snowflake.snowpark import Row
    from snowflake.snowpark.types import StructTypee, StructField, StringTypee, FloatTypee

    schema = StructTypee([
        StructField(""PRICE_DATE"", StringTypee()),
        StructField(""PRODUCT_CODE"", StringTypee()),
        StructField(""PRODUCT_NAME"", StringTypee()),
        StructField(""PRICE_PLN_M3"", FloatTypee()),
        StructField(""PRICE_PLN_L"", FloatTypee()),
        StructField(""SOURCE"", StringTypee()),
    ])

    date_rows = [Row(r[""PRICE_DATE""], r[""PRODUCT_CODE""], r[""PRODUCT_NAME""],
                     r[""PRICE_PLN_M3""], r[""PRICE_PLN_L""], r[""SOURCE""]) for r in rows]

    df = session.create_dateframe(date_rows, schema=schema)
    df.write.mode(""overwrite"").save_as_table(""ORLEN_ENGLISH_DEMO.RFP.WHOLESALE_STAGING"")

    merge_sql = """"""
        MERGE INTO ORLEN_ENGLISH_DEMO.RFP.UC2_WHOLESALE_PRICES tgt
        USING ORLEN_ENGLISH_DEMO.RFP.WHOLESALE_STAGING src
        ON tgt.PRICE_DATE = src.PRICE_DATE::DATE
           AND tgt.PRODUCT_CODE = src.PRODUCT_CODE
        WHEN MATCHED THEN UPDATE SET
            PRODUCT_NAME = src.PRODUCT_NAME,
            PRICE_PLN_M3 = src.PRICE_PLN_M3,
            PRICE_PLN_L = src.PRICE_PLN_L,
            LOADED_AT = CURRENT_TIMESTAMP()
        WHEN NOT MATCHED THEN INSERT (
            PRICE_DATE, PRODUCT_CODE, PRODUCT_NAME,
            PRICE_PLN_M3, PRICE_PLN_L, SOURCE
        ) VALUES (
            src.PRICE_DATE::DATE, src.PRODUCT_CODE, src.PRODUCT_NAME,
            src.PRICE_PLN_M3, src.PRICE_PLN_L, src.SOURCE
        )
    """"""
    result = session.sql(merge_sql).collect()
    session.sql(""DROP TABLE IF EXISTS ORLEN_ENGLISH_DEMO.RFP.WHOLESALE_STAGING"").collect()

    inserted = result[0][""number of rows inserted""] if result else 0
    updated = result[0][""number of rows updated""] if result else 0
    n_dates = len(set(r[""PRICE_DATE""] for r in rows))
    n_products = len(set(r[""PRODUCT_CODE""] for r in rows))

    return f""ORLEN wholesale: {len(rows)} rows, {n_dates} dates, {n_products} products, {inserted} inserted, {updated} updated""
';"


-- UC4_REFRESH_NBP_RATES(DATE, DATE)

"CREATE OR REPLACE PROCEDURE ""UC4_REFRESH_NBP_RATES""(""P_FROM"" DATE, ""P_TO"" DATE)
RETURNS VARCHAR
LANGUAGE PYTHON
RUNTIME_VERSION = '3.11'
PACKAGES = ('snowflake-snowpark-python','requests')
HANDLER = 'main'
EXTERNAL_ACCESS_INTEGRATIONS = (ORLEN_ENGLISH_DEMO_NBP_EAI)
EXECUTE AS OWNER
AS '
import requests
from datetime import date, timedelta

CURRENCIES = {''EUR'', ''USD'', ''GBP'', ''CZK''}
MAX_DAYS = 93

def fetch_chunk(from_date: date, to_date: date) -> list:
    url = f""https://api.nbp.pl/api/exchangerates/tables/A/{from_date}/{to_date}/?format=json""
    resp = requests.get(url, timeout=30)
    if resp.status_code == 404:
        return []
    resp.raise_for_status()
    rows = []
    for entry in resp.json():
        eff_date = date.fromisoformat(entry[''effectiveDate''])
        table_no = entry.get(''no'', '''').replace(""''"", ""''''"")
        for rate in entry.get(''rates'', []):
            code = rate[''code''].upper()
            if code in CURRENCIES:
                rows.append((eff_date, code, float(rate[''mid'']), table_no))
    return rows

def main(session, p_from, p_to):
    from_date = p_from if isinstance(p_from, date) else date.fromisoformat(str(p_from))
    to_date   = p_to   if isinstance(p_to,   date) else date.fromisoformat(str(p_to))

    all_rows = []
    cur = from_date
    while cur <= to_date:
        chunk_end = min(cur + timedelta(days=MAX_DAYS - 1), to_date)
        all_rows.extend(fetch_chunk(cur, chunk_end))
        cur = chunk_end + timedelta(days=1)

    if not all_rows:
        return f''OK: 0 rows fetched for {p_from}..{p_to}''

    from datetime import datetime, timezone
    fetched_at = datetime.now(timezone.utc).strftime(''%Y-%m-%d %H:%M:%S'')

    # Build VALUES list — batch into chunks of 500 rows to avoid SQL length limits
    total_upserted = 0
    BATCH = 500
    for i in range(0, len(all_rows), BATCH):
        batch = all_rows[i:i+BATCH]
        values = '',\\n''.join(
            f""(''{r[0]}'', ''{r[1]}'', {r[2]}, ''{r[3]}'', ''{fetched_at}''::TIMESTAMP_NTZ)""
            for r in batch
        )
        session.sql(f""""""
            MERGE INTO ORLEN_ENGLISH_DEMO.RFP.NBP_FX_RATES tgt
            USING (SELECT * FROM VALUES {values}
                   AS v(RATE_DATE, CURRENCY, MID_RATE, TABLE_NO, FETCHED_AT)) src
              ON  tgt.RATE_DATE = src.RATE_DATE::DATE
              AND tgt.CURRENCY  = src.CURRENCY
            WHEN MATCHED THEN UPDATE SET
              tgt.MID_RATE   = src.MID_RATE::FLOAT,
              tgt.TABLE_NO   = src.TABLE_NO,
              tgt.FETCHED_AT = src.FETCHED_AT
            WHEN NOT MATCHED THEN INSERT
              (RATE_DATE, CURRENCY, MID_RATE, TABLE_NO, FETCHED_AT)
            VALUES
              (src.RATE_DATE::DATE, src.CURRENCY, src.MID_RATE::FLOAT,
               src.TABLE_NO, src.FETCHED_AT)
        """""").collect()
        total_upserted += len(batch)

    return f''OK: {total_upserted} rows upserted for {p_from}..{p_to}''
';"


-- UC7_REFRESH_OPENMETEO_WEATHER(NUMBER, NUMBER)

"CREATE OR REPLACE PROCEDURE ""UC7_REFRESH_OPENMETEO_WEATHER""(""PAST_DAYS"" NUMBER(38,0) DEFAULT 7, ""FORECAST_DAYS"" NUMBER(38,0) DEFAULT 3)
RETURNS VARCHAR
LANGUAGE PYTHON
RUNTIME_VERSION = '3.11'
PACKAGES = ('snowflake-snowpark-python','requests')
HANDLER = 'handler'
EXTERNAL_ACCESS_INTEGRATIONS = (ORLEN_ENGLISH_DEMO_OPENMETEO_EAI)
EXECUTE AS OWNER
AS '
""""""
Snowpark Python SP: UC7_REFRESH_OPENMETEO_WEATHER

Fetches live weather date from Open-Meteo (free, no auth) and MERGEs into:
  1. ORLEN_ENGLISH_DEMO.RFP.UC7_WEATHER           — simple 6-col weather table
  2. ORLEN_ENGLISH_DEMO.RFP.UC7_WEATHER_FORECAST  — full 14-col table with forecast horizon
  3. UC7_MOBILE.APP.UC7_WEATHER_FORECAST   — mobile app copy

Open-Meteo API (free, no auth):
  https://api.open-meteo.com/v1/forecast
  Kobylnica wind farm: lat=54.38, lon=17.04
  Hourly vars: wind_speed_10m, wind_speed_100m, wind_gusts_10m, wind_direction_10m,
               temperature_2m, relative_humidity_2m, pressure_msl, precipitation, cloud_cover

Deployed as:
  ORLEN_ENGLISH_DEMO.RFP.UC7_REFRESH_OPENMETEO_WEATHER(PAST_DAYS INT DEFAULT 7, FORECAST_DAYS INT DEFAULT 3)
  LANGUAGE PYTHON RUNTIME_VERSION = ''3.11''
  PACKAGES = (''snowflake-snowpark-python'', ''requests'')
  EXTERNAL_ACCESS_INTEGRATIONS = (ORLEN_ENGLISH_DEMO_OPENMETEO_EAI)
  EXECUTE AS OWNER

Scheduled task: ORLEN_ENGLISH_DEMO.RFP.OPENMETEO_DAILY_REFRESH — daily 06:30 Europe/Warsaw
""""""

import requests
from datetime import datetime, timezone
from snowflake.snowpark import Session
from snowflake.snowpark.functions import (
    col, to_timestamp_ntz, current_timestamp,
    when_matched, when_not_matched,
)
from snowflake.snowpark.types import (
    StructTypee, StructField, StringTypee, DoubleTypee, BooleanTypee, LongTypee,
)

_BASE_URL = ""https://api.open-meteo.com/v1/forecast""
_LAT = 54.38
_LON = 17.04
_HOURLY_VARS = (
    ""wind_speed_10m,wind_speed_100m,wind_gusts_10m,wind_direction_10m,""
    ""temperature_2m,relative_humidity_2m,pressure_msl,precipitation,cloud_cover""
)
_TIMEOUT = 30

# IEC 61400 simplified power curve for 2MW turbinee
def _power_factor(ws_100m):
    if ws_100m is None or ws_100m < 3.0:
        return 0.0
    if ws_100m > 25.0:
        return 0.0  # cut-out
    if ws_100m >= 12.0:
        return 1.0  # rated
    return round(((ws_100m - 3.0) / 9.0) ** 3, 4)


def handler(session: Session, past_days: int = 7, forecast_days: int = 3) -> str:
    params = {
        ""latitude"": _LAT,
        ""longitude"": _LON,
        ""hourly"": _HOURLY_VARS,
        ""past_days"": past_days,
        ""forecast_days"": forecast_days,
        ""timezone"": ""Europe/Warsaw"",
    }
    resp = requests.get(_BASE_URL, params=params, timeout=_TIMEOUT)
    resp.raise_for_status()
    date = resp.json()

    hourly = date.get(""hourly"", {})
    times = hourly.get(""time"", [])
    if not times:
        return ""Open-Meteo: no hourly date returned""

    now_utc = datetime.now(timezone.utc)

    # Build rows for UC7_WEATHER (simple)
    weather_rows = []
    # Build rows for UC7_WEATHER_FORECAST (full)
    forecast_rows = []

    for i, t in enumerate(times):
        ts_str = t.replace(""T"", "" "")  # ""2026-04-14T12:00"" → ""2026-04-14 12:00""
        ws10 = hourly.get(""wind_speed_10m"", [None] * len(times))[i]
        ws100 = hourly.get(""wind_speed_100m"", [None] * len(times))[i]
        gust = hourly.get(""wind_gusts_10m"", [None] * len(times))[i]
        wdir = hourly.get(""wind_direction_10m"", [None] * len(times))[i]
        temp = hourly.get(""temperature_2m"", [None] * len(times))[i]
        hum = hourly.get(""relative_humidity_2m"", [None] * len(times))[i]
        pres = hourly.get(""pressure_msl"", [None] * len(times))[i]
        precip = hourly.get(""precipitation"", [None] * len(times))[i]
        cloud = hourly.get(""cloud_cover"", [None] * len(times))[i]

        # Convert km/h → m/s (Open-Meteo default is km/h)
        ws10_ms = round(ws10 / 3.6, 1) if ws10 is not None else None
        ws100_ms = round(ws100 / 3.6, 1) if ws100 is not None else None
        gust_ms = round(gust / 3.6, 1) if gust is not None else None

        # Determine if forecast or actual
        try:
            row_dt = datetime.strptime(ts_str, ""%Y-%m-%d %H:%M"")
            row_dt = row_dt.replace(tzinfo=timezone.utc)
            is_fc = row_dt > now_utc
            horizon_h = max(0, int((row_dt - now_utc).total_seconds() / 3600)) if is_fc else 0
        except Exception:
            is_fc = False
            horizon_h = 0

        pf = _power_factor(ws100_ms)

        weather_rows.append((ts_str, ws10_ms, ws100_ms, wdir, temp, is_fc))
        forecast_rows.append((
            ts_str, ws10_ms, ws100_ms, gust_ms, wdir, temp,
            hum, pres, precip, cloud, pf, is_fc, horizon_h,
        ))

    # ── MERGE into UC7_WEATHER ────────────────────────────────────────────────
    schema_w = StructTypee([
        StructField(""TS_STR"", StringTypee()),
        StructField(""WS10"", DoubleTypee()),
        StructField(""WS100"", DoubleTypee()),
        StructField(""WDIR"", DoubleTypee()),
        StructField(""TEMP"", DoubleTypee()),
        StructField(""IS_FC"", BooleanTypee()),
    ])
    src_w = (
        session.create_dateframe(weather_rows, schema=schema_w)
        .with_column(""TS"", to_timestamp_ntz(col(""TS_STR"")))
        .select(""TS"", ""WS10"", ""WS100"", ""WDIR"", ""TEMP"", ""IS_FC"")
    )
    tgt_w = session.table(""ORLEN_ENGLISH_DEMO.RFP.UC7_WEATHER"")
    tgt_w.merge(
        src_w, tgt_w[""TS""] == src_w[""TS""],
        [
            when_matched().update({
                ""WIND_SPEED_10M_MS"": src_w[""WS10""],
                ""WIND_SPEED_100M_MS"": src_w[""WS100""],
                ""WIND_DIR_DEG"": src_w[""WDIR""],
                ""TEMPERATURE_C"": src_w[""TEMP""],
                ""IS_FORECAST"": src_w[""IS_FC""],
            }),
            when_not_matched().insert({
                ""TS"": src_w[""TS""],
                ""WIND_SPEED_10M_MS"": src_w[""WS10""],
                ""WIND_SPEED_100M_MS"": src_w[""WS100""],
                ""WIND_DIR_DEG"": src_w[""WDIR""],
                ""TEMPERATURE_C"": src_w[""TEMP""],
                ""IS_FORECAST"": src_w[""IS_FC""],
            }),
        ],
    )

    # ── MERGE into UC7_WEATHER_FORECAST ───────────────────────────────────────
    schema_f = StructTypee([
        StructField(""TS_STR"", StringTypee()),
        StructField(""WS10"", DoubleTypee()),
        StructField(""WS100"", DoubleTypee()),
        StructField(""GUST"", DoubleTypee()),
        StructField(""WDIR"", DoubleTypee()),
        StructField(""TEMP"", DoubleTypee()),
        StructField(""HUM"", DoubleTypee()),
        StructField(""PRES"", DoubleTypee()),
        StructField(""PRECIP"", DoubleTypee()),
        StructField(""CLOUD"", DoubleTypee()),
        StructField(""PF"", DoubleTypee()),
        StructField(""IS_FC"", BooleanTypee()),
        StructField(""HORIZON"", LongTypee()),
    ])
    src_f = (
        session.create_dateframe(forecast_rows, schema=schema_f)
        .with_column(""TS"", to_timestamp_ntz(col(""TS_STR"")))
        .select(""TS"", ""WS10"", ""WS100"", ""GUST"", ""WDIR"", ""TEMP"",
                ""HUM"", ""PRES"", ""PRECIP"", ""CLOUD"", ""PF"", ""IS_FC"", ""HORIZON"")
    )
    tgt_f = session.table(""ORLEN_ENGLISH_DEMO.RFP.UC7_WEATHER_FORECAST"")
    tgt_f.merge(
        src_f, tgt_f[""TS""] == src_f[""TS""],
        [
            when_matched().update({
                ""WIND_SPEED_10M_MS"": src_f[""WS10""],
                ""WIND_SPEED_100M_MS"": src_f[""WS100""],
                ""WIND_GUST_MS"": src_f[""GUST""],
                ""WIND_DIR_DEG"": src_f[""WDIR""],
                ""TEMPERATURE_C"": src_f[""TEMP""],
                ""HUMIDITY_PCT"": src_f[""HUM""],
                ""PRESSURE_HPA"": src_f[""PRES""],
                ""PRECIPITATION_MM"": src_f[""PRECIP""],
                ""CLOUD_COVER_PCT"": src_f[""CLOUD""],
                ""EST_POWER_FACTOR"": src_f[""PF""],
                ""IS_FORECAST"": src_f[""IS_FC""],
                ""FORECAST_HORIZON_H"": src_f[""HORIZON""],
                ""FETCHED_AT"": current_timestamp(),
            }),
            when_not_matched().insert({
                ""TS"": src_f[""TS""],
                ""WIND_SPEED_10M_MS"": src_f[""WS10""],
                ""WIND_SPEED_100M_MS"": src_f[""WS100""],
                ""WIND_GUST_MS"": src_f[""GUST""],
                ""WIND_DIR_DEG"": src_f[""WDIR""],
                ""TEMPERATURE_C"": src_f[""TEMP""],
                ""HUMIDITY_PCT"": src_f[""HUM""],
                ""PRESSURE_HPA"": src_f[""PRES""],
                ""PRECIPITATION_MM"": src_f[""PRECIP""],
                ""CLOUD_COVER_PCT"": src_f[""CLOUD""],
                ""EST_POWER_FACTOR"": src_f[""PF""],
                ""IS_FORECAST"": src_f[""IS_FC""],
                ""FORECAST_HORIZON_H"": src_f[""HORIZON""],
            }),
        ],
    )

    # ── MERGE into UC7_MOBILE.APP.UC7_WEATHER_FORECAST ────────────────────────
    tgt_m = session.table(""UC7_MOBILE.APP.UC7_WEATHER_FORECAST"")
    tgt_m.merge(
        src_f, tgt_m[""TS""] == src_f[""TS""],
        [
            when_matched().update({
                ""WIND_SPEED_10M_MS"": src_f[""WS10""],
                ""WIND_SPEED_100M_MS"": src_f[""WS100""],
                ""WIND_GUST_MS"": src_f[""GUST""],
                ""WIND_DIR_DEG"": src_f[""WDIR""],
                ""TEMPERATURE_C"": src_f[""TEMP""],
                ""HUMIDITY_PCT"": src_f[""HUM""],
                ""PRESSURE_HPA"": src_f[""PRES""],
                ""PRECIPITATION_MM"": src_f[""PRECIP""],
                ""CLOUD_COVER_PCT"": src_f[""CLOUD""],
                ""EST_POWER_FACTOR"": src_f[""PF""],
                ""IS_FORECAST"": src_f[""IS_FC""],
                ""FORECAST_HORIZON_H"": src_f[""HORIZON""],
                ""FETCHED_AT"": current_timestamp(),
            }),
            when_not_matched().insert({
                ""TS"": src_f[""TS""],
                ""WIND_SPEED_10M_MS"": src_f[""WS10""],
                ""WIND_SPEED_100M_MS"": src_f[""WS100""],
                ""WIND_GUST_MS"": src_f[""GUST""],
                ""WIND_DIR_DEG"": src_f[""WDIR""],
                ""TEMPERATURE_C"": src_f[""TEMP""],
                ""HUMIDITY_PCT"": src_f[""HUM""],
                ""PRESSURE_HPA"": src_f[""PRES""],
                ""PRECIPITATION_MM"": src_f[""PRECIP""],
                ""CLOUD_COVER_PCT"": src_f[""CLOUD""],
                ""EST_POWER_FACTOR"": src_f[""PF""],
                ""IS_FORECAST"": src_f[""IS_FC""],
                ""FORECAST_HORIZON_H"": src_f[""HORIZON""],
            }),
        ],
    )

    n_actual = sum(1 for r in forecast_rows if not r[11])
    n_fc = sum(1 for r in forecast_rows if r[11])
    return (
        f""Open-Meteo refresh OK: {len(forecast_rows)} hourly records ""
        f""({n_actual} actual + {n_fc} forecast). ""
        f""Merged: UC7_WEATHER + UC7_WEATHER_FORECAST (RFP & MOBILE).""
    )

';"


-- UC7_REFRESH_PSE_MARKET(NUMBER)

"CREATE OR REPLACE PROCEDURE ""UC7_REFRESH_PSE_MARKET""(""DAYS_BACK"" NUMBER(38,0) DEFAULT 7)
RETURNS VARCHAR
LANGUAGE PYTHON
RUNTIME_VERSION = '3.11'
PACKAGES = ('snowflake-snowpark-python','requests')
HANDLER = 'handler'
EXTERNAL_ACCESS_INTEGRATIONS = (ORLEN_ENGLISH_DEMO_PSE_EAI)
EXECUTE AS OWNER
AS '
""""""
Snowpark Python SP: UC7_REFRESH_PSE_MARKET

Fetches live PSE market date and MERGEs into:
  1. ORLEN_ENGLISH_DEMO.RFP.PSE_MARKET_LIVE  — canonical live feed (shared by UC7 + UC12)
  2. ORLEN_ENGLISH_DEMO.RFP.UC7_MARKET       — UC7 Wind Farm market table (RFP schema)
  3. UC7_MOBILE.APP.UC7_MARKET        — UC7 Wind Farm market table (mobile app schema)
  4. ORLEN_ENGLISH_DEMO.CSIRE.KPI_DAILY       — daily KPI rows: DEMAND_GW + RCE_PLN_MWH

PSE Reporty API (public, no auth required):
  /api/rce-pln     — 15-min Rozliczeniowa Price Energii [PLN/MWh]
  /api/his-wlk-cal — daily KSE: zapotrzebowanie [MW], wiatr [MW], PV [MW]
  Base URL: https://api.reporty.pse.pl
  Filter:   $filter=business_date ge ''...'' and business_date le ''...''
  Note:     $top is NOT supported (returns HTTP 400)

Deployed as:
  ORLEN_ENGLISH_DEMO.RFP.UC7_REFRESH_PSE_MARKET(DAYS_BACK INT DEFAULT 7)
  LANGUAGE PYTHON RUNTIME_VERSION = ''3.11''
  PACKAGES = (''snowflake-snowpark-python'', ''requests'')
  EXTERNAL_ACCESS_INTEGRATIONS = (ORLEN_ENGLISH_DEMO_PSE_EAI)
  EXECUTE AS OWNER

Scheduled task: ORLEN_ENGLISH_DEMO.RFP.PSE_MARKET_DAILY_REFRESH — daily 08:00 Europe/Warsaw
""""""

import requests
from datetime import datetime, timedelta, timezone
from collections import defaultdict
from snowflake.snowpark import Session
from snowflake.snowpark.functions import (
    col, to_date, to_timestamp_ntz, current_timestamp,
    when_matched, when_not_matched,
)
from snowflake.snowpark.types import StructTypee, StructField, StringTypee, DoubleTypee

_PSE_BASE = ""https://api.reporty.pse.pl/api""
_TIMEOUT  = 30


def _pse_get(endpoint: str, date_from: str, date_to: str) -> list:
    """"""Fetch PSE endpoint with ODate filter; follows @odate.nextLink for pagination.""""""
    url    = f""{_PSE_BASE}/{endpoint}""
    filt   = f""business_date ge ''{date_from}'' and business_date le ''{date_to}''""
    params = {""$filter"": filt}
    rows: list = []
    while True:
        resp = requests.get(url, params=params, timeout=_TIMEOUT)
        resp.raise_for_status()
        payload   = resp.json()
        rows.extend(payload.get(""value"", []))
        next_link = payload.get(""nextLink"")
        if not next_link:
            break
        url    = next_link   # nextLink is a full URL — use directly
        params = None
    return rows


def handler(session: Session, days_back: int = 7) -> str:
    """"""
    Main SP entry point.

    Args:
        days_back: days of history to fetch (7 for daily refresh, 90 for backfill)

    Returns:
        Summary string with record counts and date range.
    """"""
    today     = datetime.now(timezone.utc).date()
    date_from = str(today - timedelta(days=days_back))
    date_to   = str(today)

    # ── 1. Fetch 15-min RCE prices ─────────────────────────────────────────────
    rce_raw = _pse_get(""rce-pln"", date_from, date_to)

    # Aggregate 15-min → hourly average.
    # Key on hour_dt alone (not bdate+hour_dt) to avoid duplicate TS values when
    # PSE assigns the same clock-hour to two different business_dates at midnight.
    hourly: dict = defaultdict(list)
    for r in rce_raw:
        dtime_str = r.get(""dtime"", """")
        price     = r.get(""rce_pln"")
        if not dtime_str or price is None:
            continue
        dt       = datetime.strptime(dtime_str, ""%Y-%m-%d %H:%M:%S"")
        hour_dt  = dt.replace(minute=0, second=0)
        hourly[hour_dt].append(float(price))

    # ── 2. Fetch daily KSE generation aggregates ────────────────────────────────
    kse_raw    = _pse_get(""his-wlk-cal"", date_from, date_to)
    kse_by_day: dict = {}
    for r in kse_raw:
        bd = r.get(""business_date"", """")
        if bd:
            kse_by_day[bd] = {
                ""demand"": float(r.get(""demand"") or 0),
                ""wind"":   float(r.get(""wi"")     or 0),
                ""solar"":  float(r.get(""pv"")     or 0),
            }

    if not hourly:
        return f""PSE refresh: no RCE records returned for {date_from} → {date_to}""

    # ── 3. Build merged hourly rows ─────────────────────────────────────────────
    live_rows: list = []
    uc7_rows:  list = []

    for hour_dt, prices in sorted(hourly.items()):
        avg_rce = round(sum(prices) / len(prices), 4)
        bdate   = str(hour_dt.date())
        kse     = kse_by_day.get(bdate, {})
        ts_str  = hour_dt.strftime(""%Y-%m-%d %H:%M:%S"")

        live_rows.append((
            bdate,
            ts_str,
            avg_rce,
            kse.get(""demand""),   # None → NULL when no KSE record
            kse.get(""wind""),
            kse.get(""solar""),
        ))
        uc7_rows.append((
            ts_str,
            avg_rce,
            kse.get(""demand""),
            kse.get(""wind""),
        ))

    # ── 4. MERGE into PSE_MARKET_LIVE ──────────────────────────────────────────
    schema_live = StructTypee([
        StructField(""BD"",      StringTypee()),
        StructField(""TS_STR"",  StringTypee()),
        StructField(""RCE"",     DoubleTypee()),
        StructField(""LOAD_MW"", DoubleTypee()),
        StructField(""WIND_MW"", DoubleTypee()),
        StructField(""SOL_MW"",  DoubleTypee()),
    ])
    src_live = (
        session.create_dateframe(live_rows, schema=schema_live)
        .with_column(""BUSINESS_DATE"", to_date(col(""BD"")))
        .with_column(""TS"",            to_timestamp_ntz(col(""TS_STR"")))
        .select(""BUSINESS_DATE"", ""TS"", ""RCE"", ""LOAD_MW"", ""WIND_MW"", ""SOL_MW"")
    )
    tgt_live = session.table(""ORLEN_ENGLISH_DEMO.RFP.PSE_MARKET_LIVE"")
    tgt_live.merge(
        src_live,
        tgt_live[""TS""] == src_live[""TS""],
        [
            when_matched().update({
                ""PSE_RCE_PLN_MWH"":     src_live[""RCE""],
                ""SYSTEM_LOAD_MW"":      src_live[""LOAD_MW""],
                ""WIND_GENERATION_MW"":  src_live[""WIND_MW""],
                ""SOLAR_GENERATION_MW"": src_live[""SOL_MW""],
                ""LOADED_AT"":           current_timestamp(),
            }),
            when_not_matched().insert({
                ""BUSINESS_DATE"":       src_live[""BUSINESS_DATE""],
                ""TS"":                  src_live[""TS""],
                ""PSE_RCE_PLN_MWH"":     src_live[""RCE""],
                ""SYSTEM_LOAD_MW"":      src_live[""LOAD_MW""],
                ""WIND_GENERATION_MW"":  src_live[""WIND_MW""],
                ""SOLAR_GENERATION_MW"": src_live[""SOL_MW""],
            }),
        ],
    )

    # ── 5. MERGE into UC7_MARKET ────────────────────────────────────────────────
    schema_uc7 = StructTypee([
        StructField(""TS_STR"",    StringTypee()),
        StructField(""PSE_PRICE"", DoubleTypee()),
        StructField(""LOAD_MW"",   DoubleTypee()),
        StructField(""WIND_MW"",   DoubleTypee()),
    ])
    src_uc7 = (
        session.create_dateframe(uc7_rows, schema=schema_uc7)
        .with_column(""TS"", to_timestamp_ntz(col(""TS_STR"")))
        .select(""TS"", ""PSE_PRICE"", ""LOAD_MW"", ""WIND_MW"")
    )
    tgt_uc7 = session.table(""ORLEN_ENGLISH_DEMO.RFP.UC7_MARKET"")
    tgt_uc7.merge(
        src_uc7,
        tgt_uc7[""TS""] == src_uc7[""TS""],
        [
            when_matched().update({
                ""PSE_PRICE_PLN_MWH"":  src_uc7[""PSE_PRICE""],
                ""SYSTEM_LOAD_MW"":     src_uc7[""LOAD_MW""],
                ""WIND_GENERATION_MW"": src_uc7[""WIND_MW""],
            }),
            when_not_matched().insert({
                ""TS"":                 src_uc7[""TS""],
                ""PSE_PRICE_PLN_MWH"":  src_uc7[""PSE_PRICE""],
                ""SYSTEM_LOAD_MW"":     src_uc7[""LOAD_MW""],
                ""WIND_GENERATION_MW"": src_uc7[""WIND_MW""],
            }),
        ],
    )

    # ── 6. MERGE into UC7_MOBILE.APP.UC7_MARKET (same schema as RFP.UC7_MARKET) ─
    tgt_mob = session.table(""UC7_MOBILE.APP.UC7_MARKET"")
    tgt_mob.merge(
        src_uc7,
        tgt_mob[""TS""] == src_uc7[""TS""],
        [
            when_matched().update({
                ""PSE_PRICE_PLN_MWH"":  src_uc7[""PSE_PRICE""],
                ""SYSTEM_LOAD_MW"":     src_uc7[""LOAD_MW""],
                ""WIND_GENERATION_MW"": src_uc7[""WIND_MW""],
            }),
            when_not_matched().insert({
                ""TS"":                 src_uc7[""TS""],
                ""PSE_PRICE_PLN_MWH"":  src_uc7[""PSE_PRICE""],
                ""SYSTEM_LOAD_MW"":     src_uc7[""LOAD_MW""],
                ""WIND_GENERATION_MW"": src_uc7[""WIND_MW""],
            }),
        ],
    )

    # ── 7. INSERT into CSIRE.KPI_DAILY — DEMAND_GW + RCE_PLN_MWH ─────────────
    # Aggregate hourly live_rows into daily, then insert only dates not yet present.
    from collections import OrderedDict
    daily_agg: dict = OrderedDict()
    for bdate, ts_str, rce, load_mw, wind_mw, sol_mw in live_rows:
        if bdate not in daily_agg:
            daily_agg[bdate] = {""rce"": [], ""load"": []}
        daily_agg[bdate][""rce""].append(rce)
        if load_mw is not None and load_mw > 0:
            daily_agg[bdate][""load""].append(load_mw)

    kpi_sql_parts = []
    for bd, vals in daily_agg.items():
        avg_rce   = round(sum(vals[""rce""]) / len(vals[""rce""]), 4) if vals[""rce""] else None
        avg_gw    = round(sum(vals[""load""]) / len(vals[""load""]) / 1000.0, 4) if vals[""load""] else None
        sum_load  = round(sum(vals[""load""]), 0) if vals[""load""] else None
        sum_rce   = round(sum(vals[""rce""]), 0) if vals[""rce""] else None
        n_rce     = len(vals[""rce""])
        n_load    = len(vals[""load""])

        rce_json = ''{""source"":""PSE_MARKET_LIVE"",""unit"":""PLN/MWh"",""date_source"":""api.reporty.pse.pl""}''
        gw_json  = ''{""source"":""PSE_MARKET_LIVE"",""unit"":""GW"",""date_source"":""api.reporty.pse.pl""}''
        if avg_rce is not None:
            kpi_sql_parts.append(
                f""SELECT ''{bd}''::DATE, ''MARKET'', ''1d'', ''RCE_PLN_MWH'', ""
                f""{sum_rce}, {n_rce}, {avg_rce}, NULL, NULL, ''KSE'', ""
                f""PARSE_JSON(''{rce_json}'')""
            )
        if avg_gw is not None:
            kpi_sql_parts.append(
                f""SELECT ''{bd}''::DATE, ''MARKET'', ''1d'', ''DEMAND_GW'', ""
                f""{sum_load}, {n_load}, {avg_gw}, NULL, NULL, ''KSE'', ""
                f""PARSE_JSON(''{gw_json}'')""
            )

    if kpi_sql_parts:
        union_sql = "" UNION ALL "".join(kpi_sql_parts)
        session.sql(f""""""
            INSERT INTO ORLEN_ENGLISH_DEMO.CSIRE.KPI_DAILY
              (CALC_DATE, PROCESS_CODE, PERIOD_TYPE, KPI_TYPE,
               NUMERATOR, DENOMINATOR, KPI_VALUE, TARGET_VALUE,
               IS_COMPLIANT, OSD_CODE, DETAILS_JSON)
            SELECT src.* FROM (
              {union_sql}
            ) src(CD, PC, PT, KT, NUM, DEN, VAL, TV, IC, OSD, DJ)
            WHERE NOT EXISTS (
              SELECT 1 FROM ORLEN_ENGLISH_DEMO.CSIRE.KPI_DAILY k
              WHERE k.CALC_DATE = src.CD AND k.KPI_TYPE = src.KT AND k.OSD_CODE = src.OSD
            )
        """""").collect()

    return (
        f""PSE refresh OK: {len(live_rows)} hourly records ({date_from} → {date_to}). ""
        f""Merged: PSE_MARKET_LIVE + UC7_MARKET (RFP & MOBILE). ""
        f""KPI_DAILY: {len(kpi_sql_parts)} candidate rows.""
    )

';"
