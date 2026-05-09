#!/bin/bash
# Download all Orlen Streamlit apps from Snowflake stages
# Run with: snow sql -c ORLEN_UAE (or your connection)
# Then execute GET commands below

set -e

echo "=== Downloading Orlen Streamlit Apps ==="
echo "Note: Run these commands via snow sql or Snowsight"

# Each app's files are on internal stages
# Use GET to download to local directories

cat << 'SQL'
-- Landing / Hub
GET @ORLEN_DEMO.RFP.STREAMLIT_STAGE/LANDING/ file:///tmp/orlen-apps/landing/;
GET @ORLEN_DEMO.RFP.STREAMLIT_STAGE/ORLEN_HUB/ file:///tmp/orlen-apps/landing/;

-- UC0 Agent
GET @ORLEN_DEMO.RFP.STREAMLIT_STAGE/UC0_ORLEN_AGENT/ file:///tmp/orlen-apps/uc0-agent/;

-- UC1-UC13
GET @ORLEN_DEMO.RFP.STREAMLIT_STAGE/UC1_MODS/ file:///tmp/orlen-apps/uc1-mods/;
GET @ORLEN_DEMO.RFP.STREAMLIT_STAGE/UC2_WHOLESALE/ file:///tmp/orlen-apps/uc2-wholesale/;
GET @ORLEN_DEMO.RFP.STREAMLIT_STAGE/UC3_REVENUE/ file:///tmp/orlen-apps/uc3-revenue/;
GET @ORLEN_DEMO.RFP.STREAMLIT_STAGE/UC4_FX/ file:///tmp/orlen-apps/uc4-fx/;
GET @ORLEN_DEMO.RFP.STREAMLIT_STAGE/UC5_COSTS/ file:///tmp/orlen-apps/uc5-costs/;
GET @ORLEN_DEMO.RFP.STREAMLIT_STAGE/UC6_UPSTREAM/ file:///tmp/orlen-apps/uc6-upstream/;
GET @ORLEN_DEMO.RFP.STREAMLIT_STAGE/UC7_WIND_FARM/ file:///tmp/orlen-apps/uc7-wind-farm/;
GET @ORLEN_DEMO.RFP.STREAMLIT_STAGE/UC8_RETAIL_HLD/ file:///tmp/orlen-apps/uc8-retail/;
GET @ORLEN_DEMO.RFP.STREAMLIT_STAGE/UC9_EV_PLANNING/ file:///tmp/orlen-apps/uc9-ev/;
GET @ORLEN_DEMO.RFP.STREAMLIT_STAGE/UC10_SUPPLY_CHAIN/ file:///tmp/orlen-apps/uc10-supply/;
GET @ORLEN_DEMO.RFP.STREAMLIT_STAGE/UC11_NIS2/ file:///tmp/orlen-apps/uc11-nis2/;
GET @ORLEN_DEMO.RFP.STREAMLIT_STAGE/UC12_CSIRE/ file:///tmp/orlen-apps/uc12-csire/;
GET @ORLEN_DEMO.RFP.STREAMLIT_STAGE/UC13_FINOPS/ file:///tmp/orlen-apps/uc13-finops/;

-- DQ Dashboard
GET @ORLEN_DEMO.RFP.STREAMLIT_STAGE/DQ_DASHBOARD/ file:///tmp/orlen-apps/dq-dashboard/;
SQL

echo ""
echo "After downloading, copy files to 07-streamlit/ subdirectories"
