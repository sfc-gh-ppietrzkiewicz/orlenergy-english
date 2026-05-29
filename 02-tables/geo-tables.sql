-- Geospatial Tables DDL (non-DROGI)
-- Total: ~180MB compressed
-- DROGI tables (7.6GB) require separate load — see docs/geo-data-instructions.md



-- ====== EV ======


-- EV_CHARGING_STATIONS

"create or replace TABLE EV_CHARGING_STATIONS (
	OSM_ID NUMBER(38,0) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='NATIONAL_IDENTIFIER') COMMENT 'OpenStreetMap node identifier for the charging station',
	LAT FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LATITUDE') COMMENT 'WGS84 latitude coordinate',
	LON FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LONGITUDE') COMMENT 'WGS84 longitude coordinate',
	OPERATOR VARCHAR(16777216) COMMENT 'Charging station operator name (e.g., GreenWay, Orlen)',
	BRAND VARCHAR(16777216) COMMENT 'Commercial brand name of the charging network',
	NETWORK VARCHAR(16777216) COMMENT 'Charging network affiliation',
	CAPACITY NUMBER(38,0) COMMENT 'Number of charging connectors/points at the station',
	FEE VARCHAR(16777216) COMMENT 'Whether charging requires payment (yes/no)',
	OPENING_HOURS VARCHAR(16777216) COMMENT 'Operating hours in OSM opening_hours format',
	SOCKET_TYPE2 NUMBER(38,0) COMMENT 'Number of Type 2 (Mennekes) AC charging sockets',
	SOCKET_CHADEMO NUMBER(38,0) COMMENT 'Number of CHAdeMO DC fast charging sockets',
	SOCKET_TYPE2_COMBO NUMBER(38,0) COMMENT 'Number of CCS/Type 2 Combo DC fast charging sockets',
	SOCKET_TYPE1 NUMBER(38,0) COMMENT 'Number of Type 1 (J1772) AC charging sockets',
	SOCKET_SCHUKO NUMBER(38,0) COMMENT 'Number of Schuko (household plug) AC sockets',
	SOCKET_TESLA_SC NUMBER(38,0) COMMENT 'Number of Tesla Supercharger DC sockets',
	MAX_POWER_KW FLOAT COMMENT 'Maximum charging power output in kilowatts',
	ADDR_CITY VARCHAR(16777216) COMMENT 'City name from OSM address tags',
	ADDR_STREET VARCHAR(16777216) COMMENT 'Street name from OSM address tags',
	ADDR_POSTCODE VARCHAR(16777216) COMMENT 'Postal code from OSM address tags',
	ACCESS VARCHAR(16777216) COMMENT 'Access type: public, private, customers, etc.',
	NAME VARCHAR(16777216) COMMENT 'Station name or designation',
	VOIVODSHIP VARCHAR(16777216) COMMENT 'Polish voivodeship assigned via spatial join with admin boundaries',
	GEOM GEOGRAPHY COMMENT 'Station point geography in WGS84 (SRID 4326)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='CONSUMERS_PRODUCTS', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='CONSUMERS_PRODUCTS', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='LIVE', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='DAILY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC9')
;"


-- EV_CHARGING_STATIONS_RAW

"create or replace TABLE EV_CHARGING_STATIONS_RAW (
	OSM_ID NUMBER(38,0) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='NATIONAL_IDENTIFIER') COMMENT 'OpenStreetMap node identifier for the charging station',
	LAT FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LATITUDE') COMMENT 'WGS84 latitude coordinate',
	LON FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LONGITUDE') COMMENT 'WGS84 longitude coordinate',
	OPERATOR VARCHAR(16777216) COMMENT 'Charging station operator name (e.g., GreenWay, Orlen)',
	BRAND VARCHAR(16777216) COMMENT 'Commercial brand name of the charging network',
	NETWORK VARCHAR(16777216) COMMENT 'Charging network affiliation',
	CAPACITY NUMBER(38,0) COMMENT 'Number of charging connectors/points at the station',
	FEE VARCHAR(16777216) COMMENT 'Whether charging requires payment (yes/no)',
	OPENING_HOURS VARCHAR(16777216) COMMENT 'Operating hours in OSM opening_hours format',
	SOCKET_TYPE2 NUMBER(38,0) COMMENT 'Number of Type 2 (Mennekes) AC charging sockets',
	SOCKET_CHADEMO NUMBER(38,0) COMMENT 'Number of CHAdeMO DC fast charging sockets',
	SOCKET_TYPE2_COMBO NUMBER(38,0) COMMENT 'Number of CCS/Type 2 Combo DC fast charging sockets',
	SOCKET_TYPE1 NUMBER(38,0) COMMENT 'Number of Type 1 (J1772) AC charging sockets',
	SOCKET_SCHUKO NUMBER(38,0) COMMENT 'Number of Schuko (household plug) AC sockets',
	SOCKET_TESLA_SC NUMBER(38,0) COMMENT 'Number of Tesla Supercharger DC sockets',
	MAX_POWER_KW FLOAT COMMENT 'Maximum charging power output in kilowatts',
	ADDR_CITY VARCHAR(16777216) COMMENT 'City name from OSM address tags',
	ADDR_STREET VARCHAR(16777216) COMMENT 'Street name from OSM address tags',
	ADDR_POSTCODE VARCHAR(16777216) COMMENT 'Postal code from OSM address tags',
	ACCESS VARCHAR(16777216) COMMENT 'Access type: public, private, customers, etc.',
	NAME VARCHAR(16777216) COMMENT 'Station name or designation',
	GEOM GEOGRAPHY COMMENT 'Station point geography in WGS84 (SRID 4326)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='CONSUMERS_PRODUCTS', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='LIVE', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC9')
;"


-- ====== EV_SITE_FINDER ======


-- LANDUSE

"create or replace TABLE LANDUSE (
	OSM_ID NUMBER(38,0) COMMENT 'OpenStreetMap feature ID for the land use polygon',
	OSM_TYPE VARCHAR(16777216) COMMENT 'OSM element type (node, way, relation)',
	LAT FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LATITUDE') COMMENT 'Centroid latitude of the land use area',
	LON FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LONGITUDE') COMMENT 'Centroid longitude of the land use area',
	LANDUSE VARCHAR(16777216) COMMENT 'Land use classification (commercial, industrial, residential, retail, etc.)',
	NAME VARCHAR(16777216) COMMENT 'Name of the land use area if available',
	TAGS VARIANT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='MULTIPLE') COMMENT 'Full set of OpenStreetMap tags as JSON for the land use feature',
	GEOM GEOGRAPHY COMMENT 'Geographic polygon geometry of the land use area'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='CONSUMERS_PRODUCTS', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='LIVE', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC9')
;"


-- POIS

"create or replace TABLE POIS (
	OSM_ID NUMBER(38,0) COMMENT 'OpenStreetMap feature ID for the Point of Interest',
	LAT FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LATITUDE') COMMENT 'Latitude of the POI location',
	LON FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LONGITUDE') COMMENT 'Longitude of the POI location',
	NAME VARCHAR(16777216) COMMENT 'Name of the Point of Interest',
	CATEGORY VARCHAR(16777216) COMMENT 'Primary POI category (shop, amenity, tourism, leisure, etc.)',
	SUBCATEGORY VARCHAR(16777216) COMMENT 'Detailed POI subcategory (supermarket, restaurant, hotel, etc.)',
	TAGS VARIANT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='MULTIPLE') COMMENT 'Full set of OpenStreetMap tags as JSON',
	GEOM GEOGRAPHY COMMENT 'Geographic point geometry of the POI'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='CONSUMERS_PRODUCTS', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='LIVE', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC9')
;"


-- PARKING

"create or replace TABLE PARKING (
	OSM_ID NUMBER(38,0) COMMENT 'OpenStreetMap feature ID for the parking facility',
	OSM_TYPE VARCHAR(16777216) COMMENT 'OSM element type (node, way, relation)',
	LAT FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LATITUDE') COMMENT 'Latitude of the parking facility centroid',
	LON FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LONGITUDE') COMMENT 'Longitude of the parking facility centroid',
	NAME VARCHAR(16777216) COMMENT 'Name of the parking facility if available',
	CAPACITY VARCHAR(16777216) COMMENT 'Parking capacity — total number of vehicle spaces',
	ACCESS VARCHAR(16777216) COMMENT 'Access restriction type (public, private, customers, etc.)',
	FEE VARCHAR(16777216) COMMENT 'Whether parking charges a fee (yes/no)',
	PARKING_TYPE VARCHAR(16777216) COMMENT 'Type of parking (surface, underground, multi-storey, etc.)',
	SURFACE VARCHAR(16777216) COMMENT 'Surface material of the parking area (asphalt, gravel, etc.)',
	TAGS VARIANT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='MULTIPLE') COMMENT 'Full set of OpenStreetMap tags as JSON for the parking facility',
	GEOM GEOGRAPHY COMMENT 'Geographic geometry of the parking area'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='CONSUMERS_PRODUCTS', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='LIVE', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC9')
;"


-- SCORE_DEMAND

"create or replace TABLE SCORE_DEMAND (
	H3_INDEX NUMBER(18,0) COMMENT 'H3 resolution-8 hexagonal grid index',
	POI_COUNT NUMBER(18,0) COMMENT 'Total count of Points of Interest within the H3 hex',
	HIGH_DWELL_POI_COUNT NUMBER(18,0) COMMENT 'Count of high-dwell-time POIs (restaurants, shops, offices) within the hex',
	PARKING_COUNT NUMBER(18,0) COMMENT 'Number of parking facilities within the hex',
	TOTAL_PARKING_CAPACITY NUMBER(38,0) COMMENT 'Aggregate parking capacity (spaces) across all parking facilities in the hex',
	POI_SCORE NUMBER(20,1) COMMENT 'Sub-component score for POI density contribution to demand',
	PARKING_SCORE NUMBER(19,0) COMMENT 'Sub-component score for parking availability contribution to demand',
	DEMAND_SCORE NUMBER(22,1) COMMENT 'Demand sub-score (0-30) — composite of POI density and parking capacity'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='CONSUMERS_PRODUCTS', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC9')
COMMENT='UC9 Demand sub-score (0-30 pts, 33% weight). Based on POI density, high-dwell POI count, and parking capacity within H3 hex. Higher POI density and parking = higher EV charging demand potential. [SYNTHETIC]'
;"


-- H3_SCORED

"create or replace TABLE H3_SCORED (
	H3_INDEX NUMBER(18,0) COMMENT 'H3 hexagonal grid index at resolution 8 — unique spatial identifier for each candidate EV charging site area',
	CENTER_LAT FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LATITUDE') COMMENT 'Latitude of the H3 hexagon centroid in WGS84 (EPSG:4326)',
	CENTER_LON FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LONGITUDE') COMMENT 'Longitude of the H3 hexagon centroid in WGS84 (EPSG:4326)',
	CENTER_GEOM GEOGRAPHY COMMENT 'GeoJSON Point geometry of the H3 hexagon centroid',
	DEMAND_SCORE NUMBER(22,1) COMMENT 'Demand sub-score (0-30) based on POI density, high-dwell POIs, and parking capacity within the hex',
	POI_COUNT NUMBER(18,0) COMMENT 'Total count of Points of Interest (retail, services, amenities) within the H3 hexagon',
	HIGH_DWELL_POI_COUNT NUMBER(18,0) COMMENT 'Count of high-dwell-time POIs (restaurants, shopping, offices) indicating longer parking durations ideal for EV charging',
	PARKING_COUNT NUMBER(18,0) COMMENT 'Number of parking facilities identified within the H3 hexagon',
	TOTAL_PARKING_CAPACITY NUMBER(38,0) COMMENT 'Aggregate parking capacity (number of spaces) across all parking facilities in the hex',
	GRID_SCORE NUMBER(3,0) COMMENT 'Grid infrastructure sub-score (0-25) based on proximity to electrical substations — closer substations mean lower grid connection costs',
	DIST_TO_MAJOR_SUBSTATION_M FLOAT COMMENT 'Distance in meters from hex centroid to the nearest major (high-voltage 110kV+) electrical substation',
	DIST_TO_ANY_SUBSTATION_M FLOAT COMMENT 'Distance in meters from hex centroid to the nearest electrical substation of any type',
	COMPETITION_SCORE NUMBER(2,0) COMMENT 'Competition sub-score (0-20) inversely related to nearby existing EV stations — fewer competitors means higher score',
	DIST_TO_NEAREST_EV_M FLOAT COMMENT 'Distance in meters to the nearest existing EV charging station',
	EV_STATIONS_WITHIN_2KM NUMBER(18,0) COMMENT 'Count of existing EV charging stations within 2 km radius of the hex centroid',
	ZONING_SCORE NUMBER(2,0) COMMENT 'Zoning sub-score (0-15) based on land use compatibility — commercial/industrial zones score higher',
	LANDUSE_TYPES VARCHAR(16777216) COMMENT 'Comma-separated land use types (commercial, industrial, residential, etc.) present in the hex area',
	IN_CONSERVATION_AREA BOOLEAN COMMENT 'True if the hex overlaps a nature conservation area — triggers automatic exclusion',
	IN_WATER_AREA BOOLEAN COMMENT 'True if the hex overlaps a water body — triggers automatic exclusion',
	IN_FOREST_AREA BOOLEAN COMMENT 'True if the hex overlaps a protected forest area — triggers automatic exclusion',
	EXCLUDED BOOLEAN COMMENT 'True if the hex is excluded from site consideration due to conservation, water, or forest overlap',
	TOTAL_SCORE NUMBER(33,1) COMMENT 'Composite site suitability score (0-90) summing demand + grid + competition + zoning sub-scores',
	SCORE_TIER VARCHAR(9) COMMENT 'Categorical tier (HIGH/MEDIUM/LOW) based on total_score thresholds for quick site prioritization',
	SITE_NOTE VARCHAR(16777216) COMMENT 'Post-filter flag for site verification notes (e.g. dense built-up area warning)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='CONSUMERS_PRODUCTS', ORLEN_ENGLISH_DEMO.RFP.DATA_PRODUCT_TAG='ORLEN_EV_PLANNING', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='CONSUMERS_PRODUCTS', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC9')
COMMENT='UC9 EV Charging Site Suitability Scoring — composite H3 hex-level scores. [SYNTHETIC]\nScoring model weights (max 90 pts): DEMAND_SCORE (0-30, 33%) based on POI density + parking; GRID_SCORE (0-25, 28%) based on substation proximity; COMPETITION_SCORE (0-20, 22%) inversely proportional to nearby EV stations; ZONING_SCORE (0-15, 17%) based on land-use compatibility.\nAuto-exclusion: conservation areas, water bodies, protected forests. Tier thresholds: HIGH ≥ 65, MEDIUM ≥ 40, LOW < 40.\nSources: BDOT10k (POI, land use), OpenChargeMap (EV stations), PSE grid data (substations). Grain: H3 resolution 8.'
;"


-- H3_GRID

"create or replace TABLE H3_GRID (
	H3_INDEX NUMBER(18,0) COMMENT 'H3 hexagonal grid index at resolution 8 covering the Zachodniopomorskie voivodeship',
	CENTER_GEOM GEOGRAPHY COMMENT 'GeoJSON Point geometry of the H3 hexagon centroid',
	CENTER_LAT FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LATITUDE') COMMENT 'Latitude of the H3 hexagon centroid in WGS84',
	CENTER_LON FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LONGITUDE') COMMENT 'Longitude of the H3 hexagon centroid in WGS84'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='CONSUMERS_PRODUCTS', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC9')
;"


-- SCORE_COMPETITION

"create or replace TABLE SCORE_COMPETITION (
	H3_INDEX NUMBER(18,0) COMMENT 'H3 resolution-8 hexagonal grid index',
	DIST_TO_NEAREST_EV_M FLOAT COMMENT 'Distance in meters to the nearest existing EV charging station',
	EV_STATIONS_WITHIN_2KM NUMBER(18,0) COMMENT 'Count of existing EV charging stations within 2 km radius',
	COMPETITION_SCORE NUMBER(2,0) COMMENT 'Competition sub-score (0-20) — higher values mean less competition from existing EV chargers'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='CONSUMERS_PRODUCTS', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC9')
COMMENT='UC9 Competition sub-score (0-20 pts, 22% weight). Inversely proportional to existing EV charging stations within 2km. Fewer competitors = higher opportunity. Source: OpenChargeMap. [SYNTHETIC]'
;"


-- SUBSTATIONS

"create or replace TABLE SUBSTATIONS (
	OSM_ID NUMBER(38,0) COMMENT 'OpenStreetMap feature ID for the electrical substation',
	OSM_TYPE VARCHAR(16777216) COMMENT 'OSM element type (node, way, relation)',
	LAT FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LATITUDE') COMMENT 'Latitude of the substation location',
	LON FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LONGITUDE') COMMENT 'Longitude of the substation location',
	NAME VARCHAR(16777216) COMMENT 'Name of the electrical substation',
	OPERATOR VARCHAR(16777216) COMMENT 'Company operating the substation',
	VOLTAGE VARCHAR(16777216) COMMENT 'Operating voltage of the substation in volts',
	SUBSTATION_TYPE VARCHAR(16777216) COMMENT 'Type of substation (transmission, distribution, minor_distribution)',
	FREQUENCY VARCHAR(16777216) COMMENT 'Operating frequency in Hz (typically 50 for European grid)',
	TAGS VARIANT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='MULTIPLE') COMMENT 'Full set of OpenStreetMap tags as JSON',
	GEOM GEOGRAPHY COMMENT 'Geographic geometry of the substation location/area'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='CONSUMERS_PRODUCTS', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='LIVE', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC9')
;"


-- SCORE_GRID

"create or replace TABLE SCORE_GRID (
	H3_INDEX NUMBER(18,0) COMMENT 'H3 resolution-8 hexagonal grid index',
	DIST_TO_MAJOR_SUBSTATION_M FLOAT COMMENT 'Distance in meters to the nearest major (110kV+) electrical substation',
	DIST_TO_ANY_SUBSTATION_M FLOAT COMMENT 'Distance in meters to the nearest electrical substation of any type',
	MAJOR_SUBSTATION_SCORE NUMBER(2,0) COMMENT 'Sub-component score for proximity to major substations',
	ANY_SUBSTATION_SCORE NUMBER(2,0) COMMENT 'Sub-component score for proximity to any substation',
	GRID_SCORE NUMBER(3,0) COMMENT 'Grid infrastructure sub-score (0-25) — closer substations mean lower grid connection costs'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='CONSUMERS_PRODUCTS', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC9')
COMMENT='UC9 Grid infrastructure sub-score (0-25 pts, 28% weight). Based on proximity to electrical substations (110kV+). Closer substations = lower grid connection cost. [SYNTHETIC]'
;"


-- POWER_LINES

"create or replace TABLE POWER_LINES (
	OSM_ID NUMBER(38,0) COMMENT 'OpenStreetMap feature ID for the power line',
	OSM_TYPE VARCHAR(16777216) COMMENT 'OSM element type (way, relation)',
	LAT FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LATITUDE') COMMENT 'Reference latitude of the power line',
	LON FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LONGITUDE') COMMENT 'Reference longitude of the power line',
	VOLTAGE VARCHAR(16777216) COMMENT 'Operating voltage of the power line in volts',
	CABLES VARCHAR(16777216) COMMENT 'Number of physical cables on the power line',
	CIRCUITS VARCHAR(16777216) COMMENT 'Number of electrical circuits on the power line',
	OPERATOR VARCHAR(16777216) COMMENT 'Company operating the power line infrastructure',
	TAGS VARIANT COMMENT 'Full set of OpenStreetMap tags as JSON',
	GEOM GEOGRAPHY COMMENT 'Geographic line geometry of the power line route'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='CONSUMERS_PRODUCTS', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='LIVE', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC9')
;"


-- SCORE_ZONING

"create or replace TABLE SCORE_ZONING (
	H3_INDEX NUMBER(18,0) COMMENT 'H3 resolution-8 hexagonal grid index',
	LANDUSE_TYPES VARCHAR(16777216) COMMENT 'Comma-separated land use types present in the H3 hex area',
	TOTAL_LANDUSE_ZONES NUMBER(30,0) COMMENT 'Total count of distinct land use zones overlapping the hex',
	ZONING_SCORE NUMBER(2,0) COMMENT 'Zoning sub-score (0-15) — commercial/industrial zones score higher as they are more suitable for EV charging stations'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='CONSUMERS_PRODUCTS', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC9')
COMMENT='UC9 Zoning sub-score (0-15 pts, 17% weight). Based on land-use compatibility — commercial/industrial zones score higher than residential. Conservation/water/forest areas trigger exclusion. Source: BDOT10k. [SYNTHETIC]'
;"


-- ====== NATURAL_OBJECTS ======


-- FORESTS

"create or replace TABLE FORESTS (
	ID NUMBER(38,0) COMMENT 'Unique forest area identifier',
	NAME VARCHAR(16777216) COMMENT 'Forest name (if named)',
	FEATURE_ID VARCHAR(16777216) COMMENT 'Source feature identifier from geodata',
	PROPERTIES VARIANT COMMENT 'Additional feature properties as VARIANT (JSON)',
	GEOMETRY GEOMETRY COMMENT 'Forest area polygon geometry in EPSG:2180'
);"


-- WATERS

"create or replace TABLE WATERS (
	ID NUMBER(38,0) COMMENT 'Unique water body identifier',
	NAME VARCHAR(16777216) COMMENT 'Water body name (river, lake, etc.)',
	WATER_TYPE VARCHAR(16777216) COMMENT 'Type of water body (river, lake, reservoir, etc.)',
	GEOMETRY GEOMETRY COMMENT 'Water body geometry in EPSG:2180'
);"


-- NATURE_CONSERVATION

"create or replace TABLE NATURE_CONSERVATION (
	ID NUMBER(38,0) COMMENT 'Unique conservation area identifier',
	NAME VARCHAR(16777216) COMMENT 'Official name of the protected area',
	PROTECTION_TYPE VARCHAR(16777216) COMMENT 'Type of nature protection (e.g., national park, nature reserve)',
	PROTECT_CLASS VARCHAR(16777216) COMMENT 'IUCN or national protection classification level',
	GEOMETRY GEOMETRY COMMENT 'Protected area polygon geometry in EPSG:2180'
);"


-- ====== DEM ======


-- NMT_INDEX_2024

"create or replace TABLE NMT_INDEX_2024 (
	GML_ID VARCHAR(16777216) COMMENT 'GML feature unique identifier',
	GODLO VARCHAR(16777216) COMMENT 'Map sheet number (godlo arkusza mapy)',
	AKT_ROK NUMBER(38,0) COMMENT 'Year of data acquisition',
	ASORTYMENT VARCHAR(16777216) COMMENT 'Product type (NMT=Digital Terrain Model, NMPT=Digital Surface Model)',
	FORMAT VARCHAR(16777216) COMMENT 'Data file format (e.g., ARC/INFO ASCII GRID)',
	CHAR_PRZESTRZ VARCHAR(16777216) COMMENT 'Spatial resolution (e.g., 1m grid spacing)',
	BLAD_SR_WYS FLOAT COMMENT 'Mean height error in meters (RMSE)',
	UKLAD_XY VARCHAR(16777216) COMMENT 'Horizontal coordinate reference system (e.g., PL-1992)',
	UKLAD_H VARCHAR(16777216) COMMENT 'Vertical coordinate reference system (e.g., PL-KRON86-NH)',
	MODUL_ARCHIWIZACJI VARCHAR(16777216) COMMENT 'PZGiK archival module identifier',
	NR_ZGLOSZ VARCHAR(16777216) COMMENT 'PZGiK submission/registration number',
	AKT_DATA DATE COMMENT 'Date of last data update',
	CZY_ARK_WYPELNIONY VARCHAR(16777216) COMMENT 'Whether the map sheet is fully covered (T=Yes, N=No)',
	URL_DO_POBRANIA VARCHAR(16777216) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='URL') COMMENT 'Download URL from Geoportal for this tile',
	ZRODLO_DANYCH VARCHAR(16777216) COMMENT 'Source data type (e.g., LiDAR, photogrammetry)',
	DT_PZGIK DATE COMMENT 'PZGiK registry registration date',
	BBOX_LOWER VARCHAR(16777216) COMMENT 'Bounding box lower-left corner (lat lon)',
	BBOX_UPPER VARCHAR(16777216) COMMENT 'Bounding box upper-right corner (lat lon)',
	RAW_XML OBJECT COMMENT 'Original GML/XML feature data as parsed OBJECT'
);"


-- NMT_INDEX_2025

"create or replace TABLE NMT_INDEX_2025 (
	GML_ID VARCHAR(16777216) COMMENT 'GML feature unique identifier',
	GODLO VARCHAR(16777216) COMMENT 'Map sheet number (godlo arkusza mapy)',
	AKT_ROK NUMBER(38,0) COMMENT 'Year of data acquisition',
	ASORTYMENT VARCHAR(16777216) COMMENT 'Product type (NMT=Digital Terrain Model, NMPT=Digital Surface Model)',
	FORMAT VARCHAR(16777216) COMMENT 'Data file format',
	CHAR_PRZESTRZ VARCHAR(16777216) COMMENT 'Spatial resolution (e.g., 1m grid spacing)',
	BLAD_SR_WYS FLOAT COMMENT 'Mean height error in meters (RMSE)',
	UKLAD_XY VARCHAR(16777216) COMMENT 'Horizontal coordinate reference system',
	UKLAD_H VARCHAR(16777216) COMMENT 'Vertical coordinate reference system',
	MODUL_ARCHIWIZACJI VARCHAR(16777216) COMMENT 'PZGiK archival module identifier',
	NR_ZGLOSZ VARCHAR(16777216) COMMENT 'PZGiK submission/registration number',
	AKT_DATA DATE COMMENT 'Date of last data update',
	CZY_ARK_WYPELNIONY VARCHAR(16777216) COMMENT 'Whether the map sheet is fully covered (T=Yes, N=No)',
	URL_DO_POBRANIA VARCHAR(16777216) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='URL') COMMENT 'Download URL from Geoportal for this tile',
	ZRODLO_DANYCH VARCHAR(16777216) COMMENT 'Source data type (e.g., LiDAR, photogrammetry)',
	DT_PZGIK DATE COMMENT 'PZGiK registry registration date',
	BBOX_LOWER VARCHAR(16777216) COMMENT 'Bounding box lower-left corner (lat lon)',
	BBOX_UPPER VARCHAR(16777216) COMMENT 'Bounding box upper-right corner (lat lon)',
	RAW_XML OBJECT COMMENT 'Original GML/XML feature data as parsed OBJECT'
);"


-- DEM_WFS_CAPABILITIES

"create or replace TABLE DEM_WFS_CAPABILITIES (
	XML_CONTENT VARIANT COMMENT 'Raw WFS GetCapabilities XML response for DEM service'
);"


-- NMT_WMS_CAPABILITIES

"create or replace TABLE NMT_WMS_CAPABILITIES (
	XML_CONTENT VARIANT COMMENT 'Raw WMS GetCapabilities XML response for DEM layer'
);"


-- ====== AIRSPACE ======


-- AIRSPACE_TRA

"create or replace TABLE AIRSPACE_TRA (
	ID NUMBER(38,0) COMMENT 'Unique airspace zone identifier',
	NAME VARCHAR(16777216) COMMENT 'Official zone designation',
	AIRSPACE_TYPE VARCHAR(16777216) COMMENT 'Airspace zone type: TRA (Temporary Reserved Area)',
	ICAO_CLASS NUMBER(38,0) COMMENT 'ICAO airspace classification code',
	LOWER_LIMIT_VALUE NUMBER(38,0) COMMENT 'Lower vertical boundary altitude value',
	LOWER_LIMIT_UNIT NUMBER(38,0) COMMENT 'Unit code for lower limit',
	LOWER_LIMIT_REF NUMBER(38,0) COMMENT 'Reference datum code for lower limit',
	UPPER_LIMIT_VALUE NUMBER(38,0) COMMENT 'Upper vertical boundary altitude value',
	UPPER_LIMIT_UNIT NUMBER(38,0) COMMENT 'Unit code for upper limit',
	UPPER_LIMIT_REF NUMBER(38,0) COMMENT 'Reference datum code for upper limit',
	ACTIVITY NUMBER(38,0) COMMENT 'Zone activity status code',
	GEOMETRY GEOMETRY COMMENT 'Airspace zone boundary polygon in EPSG:2180'
);"


-- AIRSPACE_MRT

"create or replace TABLE AIRSPACE_MRT (
	ID NUMBER(38,0) COMMENT 'Unique airspace zone identifier',
	NAME VARCHAR(16777216) COMMENT 'Official zone designation',
	AIRSPACE_TYPE VARCHAR(16777216) COMMENT 'Airspace zone type: MRT (Military Route)',
	ICAO_CLASS NUMBER(38,0) COMMENT 'ICAO airspace classification code',
	LOWER_LIMIT_VALUE NUMBER(38,0) COMMENT 'Lower vertical boundary altitude value',
	LOWER_LIMIT_UNIT NUMBER(38,0) COMMENT 'Unit code for lower limit',
	LOWER_LIMIT_REF NUMBER(38,0) COMMENT 'Reference datum code for lower limit',
	UPPER_LIMIT_VALUE NUMBER(38,0) COMMENT 'Upper vertical boundary altitude value',
	UPPER_LIMIT_UNIT NUMBER(38,0) COMMENT 'Unit code for upper limit',
	UPPER_LIMIT_REF NUMBER(38,0) COMMENT 'Reference datum code for upper limit',
	ACTIVITY NUMBER(38,0) COMMENT 'Zone activity status code',
	GEOMETRY GEOMETRY COMMENT 'Airspace zone boundary polygon in EPSG:2180'
);"


-- AIRSPACE_CTR

"create or replace TABLE AIRSPACE_CTR (
	ID NUMBER(38,0) COMMENT 'Unique airspace zone identifier',
	NAME VARCHAR(16777216) COMMENT 'Official zone designation (e.g., EPWW CTR)',
	AIRSPACE_TYPE VARCHAR(16777216) COMMENT 'Airspace zone type: CTR (Control Zone around airport)',
	ICAO_CLASS NUMBER(38,0) COMMENT 'ICAO airspace classification code (A-G)',
	LOWER_LIMIT_VALUE NUMBER(38,0) COMMENT 'Lower vertical boundary altitude value',
	LOWER_LIMIT_UNIT NUMBER(38,0) COMMENT 'Unit code for lower limit (e.g., feet, meters)',
	LOWER_LIMIT_REF NUMBER(38,0) COMMENT 'Reference datum code for lower limit (e.g., MSL, GND)',
	UPPER_LIMIT_VALUE NUMBER(38,0) COMMENT 'Upper vertical boundary altitude value',
	UPPER_LIMIT_UNIT NUMBER(38,0) COMMENT 'Unit code for upper limit',
	UPPER_LIMIT_REF NUMBER(38,0) COMMENT 'Reference datum code for upper limit',
	ACTIVITY NUMBER(38,0) COMMENT 'Zone activity status code',
	GEOMETRY GEOMETRY COMMENT 'Airspace zone boundary polygon in EPSG:2180'
);"


-- AIRSPACE_TSA

"create or replace TABLE AIRSPACE_TSA (
	ID NUMBER(38,0) COMMENT 'Unique airspace zone identifier',
	NAME VARCHAR(16777216) COMMENT 'Official zone designation',
	AIRSPACE_TYPE VARCHAR(16777216) COMMENT 'Airspace zone type: TSA (Temporary Segregated Area)',
	ICAO_CLASS NUMBER(38,0) COMMENT 'ICAO airspace classification code',
	LOWER_LIMIT_VALUE NUMBER(38,0) COMMENT 'Lower vertical boundary altitude value',
	LOWER_LIMIT_UNIT NUMBER(38,0) COMMENT 'Unit code for lower limit',
	LOWER_LIMIT_REF NUMBER(38,0) COMMENT 'Reference datum code for lower limit',
	UPPER_LIMIT_VALUE NUMBER(38,0) COMMENT 'Upper vertical boundary altitude value',
	UPPER_LIMIT_UNIT NUMBER(38,0) COMMENT 'Unit code for upper limit',
	UPPER_LIMIT_REF NUMBER(38,0) COMMENT 'Reference datum code for upper limit',
	ACTIVITY NUMBER(38,0) COMMENT 'Zone activity status code',
	GEOMETRY GEOMETRY COMMENT 'Airspace zone boundary polygon in EPSG:2180'
);"


-- ====== RUCH_DROGOWY ======


-- DANE_RUCH_DROGOWY

"create or replace TABLE DANE_RUCH_DROGOWY (
	STACJA VARCHAR(10) COMMENT 'Traffic counting station identifier',
	ROK NUMBER(4,0) COMMENT 'Year of traffic measurement',
	DATA DATE COMMENT 'Date of traffic measurement',
	NRPOMIARU NUMBER(2,0) COMMENT 'Measurement sequence number within station',
	TYDZ NUMBER(2,0) COMMENT 'ISO week number of the year',
	NRDNIA NUMBER(2,0) COMMENT 'Day of week number (1=Monday, 7=Sunday)',
	SDRD NUMBER(10,0) COMMENT 'Average daily traffic volume (vehicles/day)',
	SDRDN NUMBER(10,0) COMMENT 'Average daily nighttime traffic volume',
	G1 NUMBER(10,0) COMMENT 'Hourly traffic count 00:00-01:00',
	G2 NUMBER(10,0) COMMENT 'Hourly traffic count 01:00-02:00',
	G3 NUMBER(10,0) COMMENT 'Hourly traffic count 02:00-03:00',
	G4 NUMBER(10,0) COMMENT 'Hourly traffic count 03:00-04:00',
	G5 NUMBER(10,0) COMMENT 'Hourly traffic count 04:00-05:00',
	G6 NUMBER(10,0) COMMENT 'Hourly traffic count 05:00-06:00',
	G7 NUMBER(10,0) COMMENT 'Hourly traffic count 06:00-07:00',
	G8 NUMBER(10,0) COMMENT 'Hourly traffic count 07:00-08:00',
	G9 NUMBER(10,0) COMMENT 'Hourly traffic count 08:00-09:00',
	G10 NUMBER(10,0) COMMENT 'Hourly traffic count 09:00-10:00',
	G11 NUMBER(10,0) COMMENT 'Hourly traffic count 10:00-11:00',
	G12 NUMBER(10,0) COMMENT 'Hourly traffic count 11:00-12:00',
	G13 NUMBER(10,0) COMMENT 'Hourly traffic count 12:00-13:00',
	G14 NUMBER(10,0) COMMENT 'Hourly traffic count 13:00-14:00',
	G15 NUMBER(10,0) COMMENT 'Hourly traffic count 14:00-15:00',
	G16 NUMBER(10,0) COMMENT 'Hourly traffic count 15:00-16:00',
	G17 NUMBER(10,0) COMMENT 'Hourly traffic count 16:00-17:00',
	G18 NUMBER(10,0) COMMENT 'Hourly traffic count 17:00-18:00',
	G19 NUMBER(10,0) COMMENT 'Hourly traffic count 18:00-19:00',
	G20 NUMBER(10,0) COMMENT 'Hourly traffic count 19:00-20:00',
	G21 NUMBER(10,0) COMMENT 'Hourly traffic count 20:00-21:00',
	G22 NUMBER(10,0) COMMENT 'Hourly traffic count 21:00-22:00',
	G23 NUMBER(10,0) COMMENT 'Hourly traffic count 22:00-23:00',
	G24 NUMBER(10,0) COMMENT 'Hourly traffic count 23:00-00:00',
	SZAC1 VARCHAR(5) COMMENT 'Estimation flag for hour 1 (T=measured, S=estimated)',
	SZAC2 VARCHAR(5) COMMENT 'Estimation flag for hour 2',
	SZAC3 VARCHAR(5) COMMENT 'Estimation flag for hour 3',
	SZAC4 VARCHAR(5) COMMENT 'Estimation flag for hour 4',
	SZAC5 VARCHAR(5) COMMENT 'Estimation flag for hour 5',
	SZAC6 VARCHAR(5) COMMENT 'Estimation flag for hour 6',
	SZAC7 VARCHAR(5) COMMENT 'Estimation flag for hour 7',
	SZAC8 VARCHAR(5) COMMENT 'Estimation flag for hour 8',
	SZAC9 VARCHAR(5) COMMENT 'Estimation flag for hour 9',
	SZAC10 VARCHAR(5) COMMENT 'Estimation flag for hour 10',
	SZAC11 VARCHAR(5) COMMENT 'Estimation flag for hour 11',
	SZAC12 VARCHAR(5) COMMENT 'Estimation flag for hour 12',
	SZAC13 VARCHAR(5) COMMENT 'Estimation flag for hour 13',
	SZAC14 VARCHAR(5) COMMENT 'Estimation flag for hour 14',
	SZAC15 VARCHAR(5) COMMENT 'Estimation flag for hour 15',
	SZAC16 VARCHAR(5) COMMENT 'Estimation flag for hour 16',
	SZAC17 VARCHAR(5) COMMENT 'Estimation flag for hour 17',
	SZAC18 VARCHAR(5) COMMENT 'Estimation flag for hour 18',
	SZAC19 VARCHAR(5) COMMENT 'Estimation flag for hour 19',
	SZAC20 VARCHAR(5) COMMENT 'Estimation flag for hour 20',
	SZAC21 VARCHAR(5) COMMENT 'Estimation flag for hour 21',
	SZAC22 VARCHAR(5) COMMENT 'Estimation flag for hour 22',
	SZAC23 VARCHAR(5) COMMENT 'Estimation flag for hour 23',
	SZAC24 VARCHAR(5) COMMENT 'Estimation flag for hour 24'
)COMMENT='The table contains records of fuel consumption data. Each record represents a single measurement and includes details about the station, year, date, and various consumption metrics.'
;"


-- STACJE_GEOLOKALIZACJA

"create or replace TABLE STACJE_GEOLOKALIZACJA (
	STACJA_ID VARCHAR(16777216) COMMENT 'Traffic counting station identifier',
	NR_STACJI VARCHAR(10) COMMENT 'Station number in GDDKiA registry',
	MIEJSCOWOSC VARCHAR(100) COMMENT 'Nearest locality/town name',
	ODDZIAL_GDDKIA VARCHAR(50) COMMENT 'GDDKiA regional branch name',
	NR_DROGI VARCHAR(20) COMMENT 'National road number',
	PIKIETAZ VARCHAR(20) COMMENT 'Road chainage/kilometrage marker',
	ODCINEK VARCHAR(200) COMMENT 'Road section description',
	GEO_TEXT VARCHAR(16777216) COMMENT 'Raw geocoding text used for coordinate lookup',
	LAT FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LATITUDE') COMMENT 'WGS84 latitude of the traffic station',
	LON FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LONGITUDE') COMMENT 'WGS84 longitude of the traffic station'
);"


-- STACJE_METADATA

"create or replace TABLE STACJE_METADATA (
	ODDZIAL_GDDKIA VARCHAR(50) COMMENT 'GDDKiA regional branch name',
	NR_STACJI VARCHAR(10) COMMENT 'Station number in GDDKiA registry',
	NR_DROGI VARCHAR(20) COMMENT 'National road number',
	PIKIETAZ VARCHAR(20) COMMENT 'Road chainage/kilometrage marker',
	MIEJSCOWOSC VARCHAR(100) COMMENT 'Nearest locality/town name',
	ODCINEK VARCHAR(200) COMMENT 'Road section description'
)COMMENT='The table contains records of road traffic station metadata. Each record includes details about the station''s location and its connection to a specific road.'
;"


-- ====== GPR_TRAFFIC ======


-- GPR_SEGMENTS

"create or replace TABLE GPR_SEGMENTS (
	NR2020 VARCHAR(10) COMMENT 'GPR 2020/21 segment number',
	NRDROGI VARCHAR(30) COMMENT 'National road number (e.g., A1, S7, 12)',
	NR_E VARCHAR(30) COMMENT 'European route number (e.g., E75)',
	PIK_START FLOAT COMMENT 'Chainage start (km)',
	PIK_END FLOAT COMMENT 'Chainage end (km)',
	LENGTH_KM FLOAT COMMENT 'Segment length in km',
	SECTION_NAME VARCHAR(500) COMMENT 'Section description (start - end)',
	POINT_TYPE VARCHAR(10) COMMENT 'Measurement point type (FV=Full Video, etc.)',
	LOCALITY VARCHAR(200) COMMENT 'Nearest town/locality of measurement point',
	POINT_LON FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LONGITUDE') COMMENT 'Measurement point longitude (WGS84, ~6 dec places)',
	POINT_LAT FLOAT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LATITUDE') COMMENT 'Measurement point latitude (WGS84, ~6 dec places)',
	BRANCH_NAME VARCHAR(100) COMMENT 'GDDKiA regional branch name',
	NR_WOJ VARCHAR(2) COMMENT 'Voivodship number',
	SDRR NUMBER(38,0) COMMENT 'SDRR - Average Annual Daily Traffic (vehicles/day)',
	GEOJSON_COORDS VARCHAR(16777216) COMMENT 'Line geometry as GeoJSON coordinate array',
	GEOMETRY GEOGRAPHY COMMENT 'Snowflake GEOGRAPHY object for spatial queries'
);"


-- ====== CARTO_VIEWS ======


-- A02_GRANICE_POWIATOW_OPTIMIZED

"create or replace TABLE A02_GRANICE_POWIATOW_OPTIMIZED (
	JPT_KOD_JE VARCHAR(16777216) COMMENT 'TERYT administrative unit code (powiat level)',
	JPT_SJR_KO VARCHAR(16777216) COMMENT 'Administrative unit type code from PRG registry',
	JPT_NAZWA_ VARCHAR(16777216) COMMENT 'Official powiat (county) name in Polish',
	JPT_POWIER NUMBER(38,0) COMMENT 'Area in square meters',
	JPT_ORGAN_ VARCHAR(16777216) COMMENT 'Governing authority name',
	JPT_WAZNA_ VARCHAR(16777216) COMMENT 'Boundary validity start date',
	IIP_PRZEST VARCHAR(16777216) COMMENT 'Spatial infrastructure namespace (IIP)',
	IIP_IDENTY VARCHAR(16777216) COMMENT 'Spatial infrastructure unique identifier',
	GEOMETRY GEOGRAPHY COMMENT 'Boundary polygon geography in WGS84'
);"


-- ORLEN_STATIONS

"create or replace TABLE ORLEN_STATIONS (
	NAME VARCHAR(16777216) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='NAME') COMMENT 'Fuel station name or designation',
	BRAND VARCHAR(16777216) COMMENT 'Commercial brand (e.g., Orlen, Star, Bliska)',
	OPERATOR VARCHAR(16777216) COMMENT 'Station operating company name',
	COUNTRY VARCHAR(16777216) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='COUNTRY') COMMENT 'ISO country code (PL, CZ, DE, LT)',
	LATITUDE NUMBER(38,7) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LATITUDE') COMMENT 'WGS84 latitude coordinate',
	LONGITUDE NUMBER(38,7) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='LONGITUDE') COMMENT 'WGS84 longitude coordinate',
	ADDR_CITY VARCHAR(16777216) COMMENT 'City name from OSM address tags',
	ADDR_STREET VARCHAR(16777216) COMMENT 'Street name from OSM address tags',
	ADDR_HOUSENUMBER VARCHAR(16777216) COMMENT 'Building/house number from OSM address tags',
	ADDR_POSTCODE VARCHAR(16777216) COMMENT 'Postal code from OSM address tags',
	PHONE VARCHAR(16777216) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='PHONE_NUMBER') COMMENT 'Contact phone number',
	WEBSITE VARCHAR(16777216) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='URL') COMMENT 'Station website URL',
	OPENING_HOURS VARCHAR(16777216) COMMENT 'Operating hours in OSM opening_hours format',
	FUEL_DIESEL BOOLEAN COMMENT 'Whether diesel fuel is available',
	FUEL_OCTANE_95 BOOLEAN COMMENT 'Whether 95-octane petrol is available',
	FUEL_OCTANE_98 BOOLEAN COMMENT 'Whether 98-octane petrol is available',
	FUEL_LPG BOOLEAN COMMENT 'Whether LPG autogas is available',
	OSM_ID NUMBER(38,0) COMMENT 'OpenStreetMap element identifier',
	OSM_TYPE VARCHAR(16777216) COMMENT 'OSM element type: node, way, or relation',
	REF VARCHAR(16777216) COMMENT 'Station reference/internal code',
	GEOMETRY GEOGRAPHY COMMENT 'Station point geography in WGS84'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='GEO', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='LIVE', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC')
;"
