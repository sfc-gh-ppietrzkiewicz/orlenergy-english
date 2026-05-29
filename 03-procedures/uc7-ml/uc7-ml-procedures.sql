-- UC7 ML/Sensor Procedures (ORLEN_ENGLISH_DEMO.RFP)


-- UC7_DETECT_ANOMALIES()

"CREATE OR REPLACE PROCEDURE ""UC7_DETECT_ANOMALIES""()
RETURNS VARCHAR
LANGUAGE SQL
EXECUTE AS CALLER
AS 'BEGIN
  -- Turbine-level detection using inference view
  MERGE INTO ORLEN_ENGLISH_DEMO.RFP.UC7_ANOMALY_LOG tgt
  USING (
    SELECT
      CURRENT_TIMESTAMP()   AS DETECTED_AT,
      TS                    AS TS_HOUR,
      SERIES                AS TURBINE_ID,
      ''TURBINE''             AS MODEL_NAME,
      IS_ANOMALY,
      DISTANCE              AS ANOMALY_SCORE,
      FORECAST,
      Y                     AS ACTUAL_VALUE,
      Y - FORECAST          AS RESIDUAL
    FROM TABLE(ORLEN_ENGLISH_DEMO.RFP.UC7_AD_TURBINE_MODEL!DETECT_ANOMALIES(
      INPUT_DATA => SYSTEM$REFERENCE(''VIEW'', ''ORLEN_ENGLISH_DEMO.RFP.UC7_AD_TURBINE_DETECT_V''),
      SERIES_COLNAME => ''TURBINE_ID'',
      TIMESTAMP_COLNAME => ''TS_HOUR'',
      TARGET_COLNAME => ''POWER_WIND_RATIO'',
      CONFIG_OBJECT => {''prediction_interval'': 0.95}
    ))
  ) src
  ON tgt.TS_HOUR = src.TS_HOUR
    AND tgt.TURBINE_ID = src.TURBINE_ID
    AND tgt.MODEL_NAME = ''TURBINE''
  WHEN NOT MATCHED THEN INSERT
    (DETECTED_AT, TS_HOUR, TURBINE_ID, MODEL_NAME, IS_ANOMALY, ANOMALY_SCORE, FORECAST, ACTUAL_VALUE, RESIDUAL)
  VALUES
    (src.DETECTED_AT, src.TS_HOUR, src.TURBINE_ID, src.MODEL_NAME, src.IS_ANOMALY, src.ANOMALY_SCORE, src.FORECAST, src.ACTUAL_VALUE, src.RESIDUAL);

  -- Farm-level detection using inference view
  MERGE INTO ORLEN_ENGLISH_DEMO.RFP.UC7_ANOMALY_LOG tgt
  USING (
    SELECT
      CURRENT_TIMESTAMP()   AS DETECTED_AT,
      TS                    AS TS_HOUR,
      NULL                  AS TURBINE_ID,
      ''FARM''                AS MODEL_NAME,
      IS_ANOMALY,
      DISTANCE              AS ANOMALY_SCORE,
      FORECAST,
      Y                     AS ACTUAL_VALUE,
      Y - FORECAST          AS RESIDUAL
    FROM TABLE(ORLEN_ENGLISH_DEMO.RFP.UC7_AD_FARM_MODEL!DETECT_ANOMALIES(
      INPUT_DATA => SYSTEM$REFERENCE(''VIEW'', ''ORLEN_ENGLISH_DEMO.RFP.UC7_AD_FARM_DETECT_V''),
      TIMESTAMP_COLNAME => ''TS_HOUR'',
      TARGET_COLNAME => ''POWER_VS_EXPECTED'',
      CONFIG_OBJECT => {''prediction_interval'': 0.95}
    ))
  ) src
  ON tgt.TS_HOUR = src.TS_HOUR
    AND tgt.TURBINE_ID IS NULL
    AND tgt.MODEL_NAME = ''FARM''
  WHEN NOT MATCHED THEN INSERT
    (DETECTED_AT, TS_HOUR, TURBINE_ID, MODEL_NAME, IS_ANOMALY, ANOMALY_SCORE, FORECAST, ACTUAL_VALUE, RESIDUAL)
  VALUES
    (src.DETECTED_AT, src.TS_HOUR, src.TURBINE_ID, src.MODEL_NAME, src.IS_ANOMALY, src.ANOMALY_SCORE, src.FORECAST, src.ACTUAL_VALUE, src.RESIDUAL);

  LET turbine_anomalies INT;
  LET farm_anomalies INT;
  SELECT COUNT_IF(IS_ANOMALY AND MODEL_NAME = ''TURBINE''), COUNT_IF(IS_ANOMALY AND MODEL_NAME = ''FARM'')
    INTO :turbine_anomalies, :farm_anomalies
  FROM ORLEN_ENGLISH_DEMO.RFP.UC7_ANOMALY_LOG
  WHERE DETECTED_AT >= DATEADD(''MINUTE'', -5, CURRENT_TIMESTAMP());

  RETURN ''Detection complete. Turbine anomalies: '' || :turbine_anomalies || '', Farm anomalies: '' || :farm_anomalies;
END';"


-- UC7_INJECT_SENSOR_DATA()

"CREATE OR REPLACE PROCEDURE ""UC7_INJECT_SENSOR_DATA""()
RETURNS VARCHAR
LANGUAGE PYTHON
RUNTIME_VERSION = '3.11'
PACKAGES = ('snowflake-snowpark-python')
HANDLER = 'run'
EXECUTE AS CALLER
AS '
import math, random
from datetime import datetime, timezone, timedelta

def run(session):
    session.sql(""USE SCHEMA ORLEN_ENGLISH_DEMO.RFP"").collect()
    # Use Warsaw time (CET/CEST) so dashboard freshness is always correct
    # Poland is UTC+2 (CET) or UTC+1 in winter — get from Snowflake to be precise
    row = session.sql(""SELECT CONVERT_TIMEZONE(''UTC'',''Europe/Warsaw'', SYSDATE())::TIMESTAMP_NTZ AS NOW_WARSAW"").collect()
    now = row[0][""NOW_WARSAW""]
    hour = now.hour
    base_wind = 6.0 + 4.0 * math.sin(2 * math.pi * hour / 24.0) + random.uniform(-2, 2)
    base_temp = 12.0 + 5.0 * math.sin(2 * math.pi * (hour - 6) / 24.0) + random.uniform(-1, 1)
    base_dir = (180 + 30 * math.sin(2 * math.pi * hour / 12) + random.uniform(-15, 15)) % 360

    rows = []
    for i in range(1, 19):
        tid = f""T-{i:02d}""
        ws = max(0.0, base_wind + random.uniform(-1.5, 1.5))
        wd = (base_dir + random.uniform(-10, 10)) % 360
        at = base_temp + random.uniform(-0.5, 0.5)

        if ws < 3:
            pwr = 0.0
        elif ws > 25:
            pwr = 0.0
        elif ws >= 12:
            pwr = 2000.0 + random.uniform(-20, 20)
        else:
            pwr = 2000.0 * ((ws - 3.0) / 9.0) ** 3 * (0.95 + random.uniform(-0.05, 0.05))

        load = pwr / 2000.0
        rpm = 0.0 if ws < 3 else min(16.0, 6.0 + (ws - 3.0) * 1.1 + random.uniform(-0.3, 0.3))

        fault_t12 = tid == ""T-12""
        fault_t05 = tid == ""T-05""

        bearing_de = 40.0 + load * 30.0 + random.uniform(-2, 2) + (random.uniform(10, 25) if fault_t12 else 0.0)
        bearing_nde = 38.0 + load * 25.0 + random.uniform(-2, 2)
        gb_oil = 50.0 + load * 25.0 + random.uniform(-3, 3)
        gb_bear = 55.0 + load * 20.0 + random.uniform(-2, 2)
        gen_temp = 60.0 + load * 50.0 + random.uniform(-3, 3)
        vib_de = 0.8 + load * 2.0 + random.uniform(-0.3, 0.3) + (random.uniform(2, 5) if fault_t12 else 0.0)
        vib_nde = 0.6 + load * 1.5 + random.uniform(-0.2, 0.2)
        vib_gb = 0.7 + load * 1.8 + random.uniform(-0.3, 0.3) + (random.uniform(3, 6) if fault_t05 else 0.0)

        if ws < 3:
            pitch = 90.0
        elif ws >= 12:
            pitch = max(0.0, (ws - 12.0) * 3.5 + random.uniform(-1, 1))
        else:
            pitch = random.uniform(-0.5, 0.5)

        nacelle = (wd + random.uniform(-5, 5)) % 360
        yaw_err = random.uniform(-3.0, 3.0)
        oil_p = 3.5 + random.uniform(-0.5, 0.5)
        oil_prt = 15.0 + random.uniform(-5, 10) + (random.uniform(30, 60) if fault_t05 else 0.0)

        status = ""OK""
        alarm = None
        if fault_t12 and random.random() > 0.3:
            status = ""WARNING""
            alarm = ""A301-BEARING-OVERTEMP""
        elif fault_t05 and random.random() > 0.5:
            status = ""WARNING""
            alarm = ""A205-GEARBOX-VIBRATION""
        elif ws > 25:
            status = ""SHUTDOWN""
            alarm = ""A001-HIGH-WIND-CUTOUT""
        elif ws < 3:
            status = ""IDLE""

        rows.append((
            now, tid, float(ws), float(wd), float(pwr), float(rpm),
            float(at), float(bearing_de), float(bearing_nde),
            float(gb_oil), float(gb_bear), float(gen_temp),
            float(vib_de), float(vib_nde), float(vib_gb),
            float(pitch), float(nacelle), float(yaw_err),
            float(oil_p), float(oil_prt), status, alarm
        ))

    from snowflake.snowpark.types import StructType, StructField, TimestampType, StringType, FloatType
    schema = StructType([
        StructField(""TS"", TimestampType()),
        StructField(""TURBINE_ID"", StringType()),
        StructField(""WIND_SPEED_MS"", FloatType()),
        StructField(""WIND_DIR_DEG"", FloatType()),
        StructField(""POWER_OUTPUT_KW"", FloatType()),
        StructField(""ROTOR_RPM"", FloatType()),
        StructField(""AIR_TEMP_C"", FloatType()),
        StructField(""BEARING_TEMP_DE_C"", FloatType()),
        StructField(""BEARING_TEMP_NDE_C"", FloatType()),
        StructField(""GEARBOX_OIL_TEMP_C"", FloatType()),
        StructField(""GEARBOX_BEARING_TEMP_C"", FloatType()),
        StructField(""GENERATOR_TEMP_C"", FloatType()),
        StructField(""VIBRATION_DE_MM_S"", FloatType()),
        StructField(""VIBRATION_NDE_MM_S"", FloatType()),
        StructField(""VIBRATION_GEARBOX_MM_S"", FloatType()),
        StructField(""BLADE_PITCH_DEG"", FloatType()),
        StructField(""NACELLE_DIR_DEG"", FloatType()),
        StructField(""YAW_ERROR_DEG"", FloatType()),
        StructField(""OIL_PRESSURE_BAR"", FloatType()),
        StructField(""OIL_PARTICLE_COUNT"", FloatType()),
        StructField(""STATUS"", StringType()),
        StructField(""ALARM_CODE"", StringType()),
    ])
    df = session.create_dataframe(rows, schema=schema)
    df.write.mode(""append"").save_as_table(""ORLEN_ENGLISH_DEMO.RFP.UC7_REALTIME_SENSOR"")
    return f""18 readings inserted at {now.isoformat()} (Europe/Warsaw)""
';"


-- UC7_INJECT_WEATHER_DATA()

"CREATE OR REPLACE PROCEDURE ""UC7_INJECT_WEATHER_DATA""()
RETURNS VARCHAR
LANGUAGE PYTHON
RUNTIME_VERSION = '3.11'
PACKAGES = ('snowflake-snowpark-python')
HANDLER = 'run'
EXECUTE AS CALLER
AS '
import math, random
from datetime import datetime, timedelta

def run(session):
    session.sql(""USE SCHEMA ORLEN_ENGLISH_DEMO.RFP"").collect()
    row = session.sql(""SELECT CONVERT_TIMEZONE(''UTC'',''Europe/Warsaw'', SYSDATE())::TIMESTAMP_NTZ AS NOW_WARSAW"").collect()
    now = row[0][""NOW_WARSAW""]
    hour = now.hour

    rows = []
    for h_offset in range(-1, 49):
        ts = now + timedelta(hours=h_offset)
        hr = ts.hour
        is_forecast = h_offset > 0

        wind_10 = max(0.0, 4.0 + 3.0 * math.sin(2 * math.pi * hr / 24) + random.uniform(-2, 2))
        wind_100 = wind_10 * (1.3 + random.uniform(-0.1, 0.1))
        gust = wind_100 * (1.2 + random.uniform(0, 0.3))
        wind_dir = (220.0 + 40.0 * math.sin(2 * math.pi * hr / 24) + random.uniform(-20, 20) + h_offset * 0.5) % 360
        temp = 10.0 + 6.0 * math.sin(2 * math.pi * (hr - 6) / 24) + random.uniform(-1, 1)
        humidity = 70.0 + 15.0 * math.sin(2 * math.pi * hr / 24) + random.uniform(-5, 5)
        pressure = 1013.0 + random.uniform(-5, 5) - h_offset * 0.02
        precip = max(0.0, random.uniform(-0.5, 0.3))
        cloud = max(0.0, min(100.0, 40.0 + 30.0 * math.sin(2 * math.pi * hr / 12) + random.uniform(-15, 15)))

        if wind_100 < 3:
            pf = 0.0
        elif wind_100 > 25:
            pf = 0.0
        elif wind_100 >= 12:
            pf = 1.0
        else:
            pf = ((wind_100 - 3.0) / 9.0) ** 3

        rows.append((
            ts, now, float(wind_10), float(wind_100), float(gust), float(wind_dir),
            float(temp), float(humidity), float(pressure), float(precip), float(cloud),
            float(pf), is_forecast, h_offset if h_offset > 0 else 0
        ))

    from snowflake.snowpark.types import StructType, StructField, TimestampType, FloatType, BooleanType, IntegerType
    schema = StructType([
        StructField(""TS"", TimestampType()),
        StructField(""FETCHED_AT"", TimestampType()),
        StructField(""WIND_SPEED_10M_MS"", FloatType()),
        StructField(""WIND_SPEED_100M_MS"", FloatType()),
        StructField(""WIND_GUST_MS"", FloatType()),
        StructField(""WIND_DIR_DEG"", FloatType()),
        StructField(""TEMPERATURE_C"", FloatType()),
        StructField(""HUMIDITY_PCT"", FloatType()),
        StructField(""PRESSURE_HPA"", FloatType()),
        StructField(""PRECIPITATION_MM"", FloatType()),
        StructField(""CLOUD_COVER_PCT"", FloatType()),
        StructField(""EST_POWER_FACTOR"", FloatType()),
        StructField(""IS_FORECAST"", BooleanType()),
        StructField(""FORECAST_HORIZON_H"", IntegerType()),
    ])

    session.sql(""DELETE FROM ORLEN_ENGLISH_DEMO.RFP.UC7_WEATHER_FORECAST WHERE IS_FORECAST = TRUE"").collect()
    df = session.create_dataframe(rows, schema=schema)
    df.write.mode(""append"").save_as_table(""ORLEN_ENGLISH_DEMO.RFP.UC7_WEATHER_FORECAST"")
    return f""50 weather records inserted/refreshed at {now.isoformat()} (Europe/Warsaw)""
';"
