#!/bin/bash
# ORLEN RFP — Deploy all Streamlit apps to Snowflake SiS
# Usage: bash deploy_to_snowflake.sh
set -e

CONN="SFSEEUROPE_ME_DEMO_603"
STAGE="@ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE"
BASE="/tmp/orlenrfp"

echo "============================================================"
echo "ORLEN RFP — Deploying Streamlit Apps to Snowflake SiS"
echo "============================================================"

# Helper: PUT a file to stage
put_file() {
    local local_path="$1"
    local stage_path="$2"
    snow sql -c "$CONN" -q "PUT file://$local_path $stage_path AUTO_COMPRESS=FALSE OVERWRITE=TRUE;" 2>&1
}

# Helper: create a Streamlit app
create_app() {
    local app_name="$1"
    local root_file="$2"
    local stage_dir="$3"
    local title="$4"
    echo "  Creating $app_name..."
    snow sql -c "$CONN" -q "
CREATE OR REPLACE STREAMLIT ORLEN_ENGLISH_DEMO.RFP.${app_name}
    ROOT_LOCATION = '${stage_dir}'
    MAIN_FILE = '${root_file}'
    QUERY_WAREHOUSE = 'ORLEN_DEV'
    TITLE = '${title}';
" 2>&1
}

# Deploy each app
apps=(
    "uc0_orlen_agent:UC0_ORLEN_AGENT:uc0_orlen_agent:UC0 - ORLEN Analyst AI"
    "landing:LANDING:landing:ORLEN RFP Hub"
    "uc1_mods:UC1_MODS:uc1_mods:UC1 - MODS Report"
    "uc2_wholesale:UC2_WHOLESALE:uc2_wholesale:UC2 - Wholesale Volume"
    "uc3_revenue:UC3_REVENUE:uc3_revenue:UC3 - Revenue Segmentation"
    "uc4_fx:UC4_FX:uc4_fx:UC4 - FX Differences"
    "uc5_costs:UC5_COSTS:uc5_costs:UC5 - Cost Report"
    "uc6_upstream:UC6_UPSTREAM:uc6_upstream:UC6 - Upstream Operational"
    "uc7_wind_farm:UC7_WIND_FARM:uc7_wind_farm:UC7 - Wind Farm Forecasting"
    "uc8_retail_hld:UC8_RETAIL_HLD:uc8_retail_hld:UC8 - Retail HLD"
    "uc9_ev_planning:UC9_EV_PLANNING:uc9_ev_planning:UC9 - EV Site Planning"
    "uc10_supply_chain:UC10_SUPPLY_CHAIN:uc10_supply_chain:UC10 - Supply Chain Resilience"
    "uc11_nis2:UC11_NIS2:uc11_nis2:UC11 - NIS2 Command Centre"
    "uc12_csire:UC12_CSIRE:uc12_csire:UC12 - CSIRE Monitor"
    "uc13_finops:UC13_FINOPS:uc13_finops:UC13 - FinOps Cost Intelligence"
)

for entry in "${apps[@]}"; do
    IFS=':' read -r folder app_name stage_name title <<< "$entry"
    echo ""
    echo "--- $app_name ---"
    APP_DIR="$BASE/$folder"
    STAGE_DIR="$STAGE/$stage_name"

    # PUT streamlit_app.py
    put_file "$APP_DIR/streamlit_app.py" "$STAGE_DIR/"

    # PUT environment.yml
    put_file "$APP_DIR/environment.yml" "$STAGE_DIR/"

    # PUT utils/
    put_file "$APP_DIR/utils/orlen_theme.py"  "$STAGE_DIR/utils/"
    put_file "$APP_DIR/utils/orlen_logo.py"   "$STAGE_DIR/utils/"
    put_file "$APP_DIR/utils/__init__.py"      "$STAGE_DIR/utils/"

    # CREATE STREAMLIT
    create_app "$app_name" "streamlit_app.py" "$STAGE_DIR" "$title"
    echo "  ✓ $app_name deployed"
done

echo ""
echo "============================================================"
echo "✅ All 15 apps deployed to ORLEN_ENGLISH_DEMO.RFP"
echo "============================================================"
echo ""
echo "Apps:"
snow sql -c "$CONN" -q "SHOW STREAMLITS IN SCHEMA ORLEN_ENGLISH_DEMO.RFP;" 2>&1
