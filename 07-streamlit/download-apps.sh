#!/bin/bash
# Download all Orlen Streamlit apps from Snowflake internal stage
# Prerequisites: snow CLI installed + connection configured
# Usage: ./download-apps.sh [connection_name]

CONNECTION="${1:-NESTLE_UAE}"
BASE_DIR="$(dirname "$0")"
STAGE="@ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE"

echo "=== Downloading Orlen Streamlit Apps ==="
echo "Connection: $CONNECTION"
echo "Stage: $STAGE"
echo ""

# App directories on stage → local directories
declare -A APPS=(
    ["landing"]="landing"
    ["uc0-agent"]="uc0_orlen_agent"
    ["uc1-mods"]="uc1_mods"
    ["uc2-wholesale"]="uc2_wholesale"
    ["uc3-revenue"]="uc3_revenue"
    ["uc4-fx"]="uc4_fx"
    ["uc5-costs"]="uc5_costs"
    ["uc6-upstream"]="uc6_upstream"
    ["uc7-wind-farm"]="uc7_wind_farm"
    ["uc8-retail"]="uc8_retail_hld"
    ["uc9-ev"]="uc9_ev_planning"
    ["uc10-supply"]="uc10_supply_chain"
    ["uc11-nis2"]="uc11_nis2"
    ["uc12-csire"]="uc12_csire"
    ["uc13-finops"]="uc13_finops"
    ["dq-dashboard"]="dq_dashboard"
)

for LOCAL_DIR in "${!APPS[@]}"; do
    STAGE_DIR="${APPS[$LOCAL_DIR]}"
    TARGET="$BASE_DIR/$LOCAL_DIR"
    mkdir -p "$TARGET"
    
    echo "Downloading: $STAGE_DIR → $TARGET"
    snow sql -c "$CONNECTION" -q "GET ${STAGE}/${STAGE_DIR}/ file://${TARGET}/" 2>/dev/null || \
        echo "  WARNING: Failed to download $STAGE_DIR (try manually)"
done

# Also download shared utils (orlen_theme.py, orlen_logo.py)
echo ""
echo "=== Downloading shared utils ==="
mkdir -p "$BASE_DIR/shared-utils"
snow sql -c "$CONNECTION" -q "GET ${STAGE}/landing/utils/ file://${BASE_DIR}/shared-utils/" 2>/dev/null

echo ""
echo "=== Done ==="
echo "Total apps: ${#APPS[@]}"
echo ""
echo "To deploy an app:"
echo "  snow sql -q \"PUT file://./uc1-mods/* ${STAGE}/uc1_mods/ OVERWRITE=TRUE AUTO_COMPRESS=FALSE\""
