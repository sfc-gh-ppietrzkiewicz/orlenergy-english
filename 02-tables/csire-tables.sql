-- ORLEN_ENGLISH_DEMO.CSIRE Tables


-- BILLING_READINGS

"create or replace TABLE BILLING_READINGS (
	READING_ID NUMBER(38,0) autoincrement start 1 increment 1 noorder COMMENT 'Identyfikator odczytu rozliczeniowego (Billing reading identifier)',
	PP_ID VARCHAR(20) NOT NULL COMMENT 'Identyfikator Punktu Pomiarowego (Metering Point ID)',
	BILLING_PERIOD_CODE VARCHAR(10) COMMENT 'Kod okresu rozliczeniowego CK0603-CK0609 (Billing period code)',
	PERIOD_START DATE COMMENT 'Data poczatku okresu rozliczeniowego (Billing period start date)',
	PERIOD_END DATE COMMENT 'Data konca okresu rozliczeniowego (Billing period end date)',
	READING_DATE DATE COMMENT 'Data odczytu licznika (Meter reading date)',
	ENERGY_TOTAL_KWH NUMBER(14,2) COMMENT 'Energia calkowita [kWh] (Total energy consumption kWh)',
	ENERGY_PEAK_KWH NUMBER(14,2) COMMENT 'Energia w szczycie [kWh] (Peak energy consumption kWh)',
	ENERGY_OFFPEAK_KWH NUMBER(14,2) COMMENT 'Energia poza szczytem [kWh] (Off-peak energy consumption kWh)',
	SWI_MSG_ID VARCHAR(30) COMMENT 'Identyfikator komunikatu SWI ref. 6.2.1.1 (SWI message ID)',
	SUBMISSION_TIMESTAMP TIMESTAMP_NTZ(9) COMMENT 'Czas przeslania odczytu do CSIRE (Reading submission timestamp to CSIRE)',
	DEADLINE_TIMESTAMP TIMESTAMP_NTZ(9) COMMENT 'Termin regulacyjny przeslania - 42 dni po koncu okresu (Regulatory deadline - 42 days after period end)',
	IS_ON_TIME BOOLEAN COMMENT 'Czy odczyt przeslano terminowo (Whether reading was submitted on time)',
	CSIRE_STATUS VARCHAR(20) COMMENT 'Status przetworzenia w CSIRE: SUBMITTED/ACCEPTED/REJECTED (CSIRE processing status)',
	IS_SUPPLIER_CHANGE BOOLEAN DEFAULT FALSE COMMENT 'Flaga zmiany sprzedawcy wg procesu 6.2 ZS (Supplier change flag per process 6.2 ZS)',
	SUPPLIER_CHANGE_DATE DATE COMMENT 'Data zmiany sprzedawcy energii (Supplier change effective date)',
	CREATED_AT TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP() COMMENT 'Czas utworzenia rekordu (Record creation timestamp)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='ENERGY_RENEWABLES', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='ENERGY', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='MONTHLY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC12')
COMMENT='Proces 6.2 - Odczyty rozliczeniowe. [SYNTHETIC] Gaussian walk on metered volume structure. Calibrated to URE 2024 avg consumption per PPE type.'
;"


-- DAILY_PROFILES

"create or replace TABLE DAILY_PROFILES (
	PROFILE_ID NUMBER(38,0) autoincrement start 1 increment 1 noorder COMMENT 'Identyfikator profilu dobowego (Daily profile identifier)',
	PP_ID VARCHAR(20) NOT NULL COMMENT 'Identyfikator Punktu Pomiarowego (Metering Point ID)',
	PROFILE_DATE DATE NOT NULL COMMENT 'Data profilu dobowego (Daily profile date)',
	INTERVAL_START TIMESTAMP_NTZ(9) NOT NULL COMMENT 'Poczatek interwalu pomiarowego (Measurement interval start)',
	INTERVAL_END TIMESTAMP_NTZ(9) NOT NULL COMMENT 'Koniec interwalu pomiarowego (Measurement interval end)',
	ENERGY_KWH NUMBER(12,4) COMMENT 'Energia czynna w interwale [kWh] (Active energy in interval kWh)',
	REACTIVE_KVARH NUMBER(12,4) COMMENT 'Energia bierna w interwale [kVArh] (Reactive energy in interval kVArh)',
	QUALITY_FLAG VARCHAR(5) COMMENT 'Flaga jakosci danych: M=Pomiar, E=Estymacja, N=Brak (Data quality flag: M=Measured, E=Estimated, N=Not available)',
	SWI_MSG_ID VARCHAR(30) COMMENT 'Identyfikator komunikatu SWI ref. 6.1.1.1 (SWI message ID ref. 6.1.1.1)',
	SUBMISSION_TIMESTAMP TIMESTAMP_NTZ(9) COMMENT 'Czas przeslania profilu do CSIRE (Profile submission timestamp to CSIRE)',
	DEADLINE_TIMESTAMP TIMESTAMP_NTZ(9) COMMENT 'Termin regulacyjny n+1 07:00 (Regulatory deadline n+1 07:00)',
	IS_ON_TIME BOOLEAN COMMENT 'Czy profil przeslano terminowo (Whether profile was submitted on time)',
	CSIRE_STATUS VARCHAR(20) COMMENT 'Status przetworzenia: SUBMITTED/ACCEPTED/REJECTED/CORRECTED (Processing status)',
	R1_TIMESTAMP TIMESTAMP_NTZ(9) COMMENT 'Czas odrzucenia profilu ref. 6.1.1.2 (Rejection timestamp ref. 6.1.1.2)',
	R2_TIMESTAMP TIMESTAMP_NTZ(9) COMMENT 'Czas potwierdzenia profilu ref. 6.1.1.3 (Confirmation timestamp ref. 6.1.1.3)',
	REJECTION_REASON VARCHAR(200) COMMENT 'Przyczyna odrzucenia profilu (Profile rejection reason)',
	CREATED_AT TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP() COMMENT 'Czas utworzenia rekordu (Record creation timestamp)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='ENERGY_RENEWABLES', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='ENERGY', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='DAILY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC12')
COMMENT='Proces 6.1 - Dobowe profile zuzycia energii. [SYNTHETIC] Generated from diurnal consumption model per PP type. 24h×500 PP resolution.'
;"


-- KPI_DAILY

"create or replace TABLE KPI_DAILY (
	KPI_ID NUMBER(38,0) autoincrement start 1 increment 1 noorder COMMENT 'Identyfikator rekordu KPI (KPI record identifier)',
	CALC_DATE DATE NOT NULL COMMENT 'Data obliczenia KPI (KPI calculation date)',
	PROCESS_CODE VARCHAR(10) NOT NULL COMMENT 'Kod procesu CSIRE: 6.1/6.2/6.2ZS/7.2/PROC (CSIRE process code)',
	PERIOD_TYPE VARCHAR(5) NOT NULL COMMENT 'Typ okresu KPI: 1d/5d/1m/6m (KPI period type)',
	KPI_TYPE VARCHAR(20) NOT NULL COMMENT 'Typ KPI: COMPLETENESS/TIMELINESS/CORRECTNESS (KPI type)',
	NUMERATOR NUMBER(12,0) COMMENT 'Licznik KPI - liczba spelniajacych (KPI numerator - count of passing)',
	DENOMINATOR NUMBER(12,0) COMMENT 'Mianownik KPI - liczba ogolna (KPI denominator - total count)',
	KPI_VALUE NUMBER(8,4) COMMENT 'Wartosc KPI jako procent 0-100 (KPI value as percentage 0-100)',
	TARGET_VALUE NUMBER(8,4) COMMENT 'Prog regulacyjny KPI (Regulatory target threshold)',
	IS_COMPLIANT BOOLEAN COMMENT 'Czy KPI spelnia prog regulacyjny (Whether KPI meets regulatory target)',
	OSD_CODE VARCHAR(10) COMMENT 'Kod Operatora Systemu Dystrybucyjnego, np. ENEA, PGE, TAURON (Distribution System Operator code)',
	DETAILS_JSON VARIANT WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='MULTIPLE') COMMENT 'Szczegoly rozkladu KPI w formacie JSON (KPI breakdown details in JSON format)',
	CREATED_AT TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP() COMMENT 'Czas utworzenia rekordu (Record creation timestamp)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='ENERGY_RENEWABLES', ORLEN_ENGLISH_DEMO.RFP.DATA_PRODUCT_TAG='ORLEN_CSIRE', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='ENERGY', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='HYBRID', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='DAILY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC12')
COMMENT='Dzienne wartosci KPI CSIRE: Kompletnosc, Terminowosc, Poprawnosc. [HYBRID] OSD compliance KPIs are SYNTHETIC (Gaussian walk on URE targets); DEMAND_GW and RCE_PLN_MWH rows are LIVE from PSE API via UC7_REFRESH_PSE_MARKET().'
;"


-- PP_MASTER

"create or replace TABLE PP_MASTER (
	PP_ID VARCHAR(20) NOT NULL COMMENT 'Identyfikator Punktu Pomiarowego (Metering Point ID)',
	PP_NAME VARCHAR(100) COMMENT 'Nazwa Punktu Pomiarowego (Metering Point name)',
	OSD_CODE VARCHAR(10) COMMENT 'Kod Operatora Systemu Dystrybucyjnego (Distribution System Operator code)',
	SE_CODE VARCHAR(10) COMMENT 'Kod Sprzedawcy Energii (Energy Seller code)',
	REGION VARCHAR(50) COMMENT 'Region geograficzny punktu pomiarowego (Metering point geographic region)',
	CITY VARCHAR(100) COMMENT 'Miasto lokalizacji punktu pomiarowego (Metering point city)',
	PL_096_TYP_UKLADU VARCHAR(10) COMMENT 'Typ ukladu pomiarowo-rozliczeniowego: CK0201-CK0205 (Metering-billing system type)',
	PL_095_STATUS_PRZYLACZENIA VARCHAR(5) COMMENT 'Status przylaczenia PP: E22=Przylaczony (Connection status: E22=Connected)',
	PL_082_STATUS_FIZYCZNY VARCHAR(10) COMMENT 'Status fizyczny dostaw: CK0069=Zalaczony (Physical delivery status: CK0069=Active)',
	PL_099_METODA_POMIARU VARCHAR(5) COMMENT 'Metoda pomiaru: E13=Pomiar profilu obciazenia (Measurement method: E13=Load profile)',
	PL_069_OKRES_ROZLICZENIOWY VARCHAR(10) COMMENT 'Okres rozliczeniowy: CK0603-CK0609 (Billing period code)',
	PL_READING_SCHEDULE VARCHAR(10) COMMENT 'Harmonogram odczytu: CK0111-CK0123 (Reading schedule code)',
	HAS_LATE_UPDATE BOOLEAN DEFAULT FALSE COMMENT 'Licznik konwencjonalny zwolniony z dziennego raportowania do 2026-07-01 (Conventional meter exempt from daily reporting)',
	INSTALLED_DATE DATE COMMENT 'Data instalacji punktu pomiarowego (Metering point installation date)',
	TARIFF_GROUP VARCHAR(10) COMMENT 'Grupa taryfowa (Tariff group)',
	CONTRACTED_POWER_KW NUMBER(10,2) COMMENT 'Moc umowna [kW] (Contracted power kW)',
	IS_ACTIVE BOOLEAN DEFAULT TRUE COMMENT 'Czy punkt pomiarowy jest aktywny (Whether metering point is active)',
	CREATED_AT TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP() COMMENT 'Czas utworzenia rekordu (Record creation timestamp)',
	UPDATED_AT TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP() COMMENT 'Czas ostatniej aktualizacji rekordu (Record last update timestamp)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='ENERGY_RENEWABLES', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='ENERGY', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC12')
COMMENT='Rejestr Punktow Pomiarowych (PP) z atrybutami CSIRE. [SYNTHETIC] 500 metering points simulating ENEA/PGE/TAURON OSD distribution.'
;"


-- DATA_REQUESTS

"create or replace TABLE DATA_REQUESTS (
	REQUEST_ID NUMBER(38,0) autoincrement start 1 increment 1 noorder COMMENT 'Identyfikator zapytania o dane (Data request identifier)',
	REQUEST_CODE VARCHAR(30) COMMENT 'Kod zapytania SWI ref. 7.2.1.1 REQ (SWI request code ref. 7.2.1.1)',
	REQUESTOR_TYPE VARCHAR(10) COMMENT 'Typ wnioskodawcy: SE/OSD/POB/UU (Requestor type: Seller/DSO/Aggregator/End-user)',
	REQUESTOR_CODE VARCHAR(20) COMMENT 'Kod wnioskodawcy w CSIRE (Requestor code in CSIRE)',
	PP_ID VARCHAR(20) COMMENT 'Identyfikator Punktu Pomiarowego (Metering Point ID)',
	REQUEST_TIMESTAMP TIMESTAMP_NTZ(9) COMMENT 'Czas zlozenia zapytania (Request submission timestamp)',
	REQUEST_TYPE VARCHAR(50) COMMENT 'Typ zadanych danych (Type of data requested)',
	RESPONSE_CODE VARCHAR(30) COMMENT 'Kod odpowiedzi SWI ref. 7.2.1.2 lub 7.2.1.4 (SWI response code)',
	RESPONSE_TYPE VARCHAR(20) COMMENT 'Typ odpowiedzi: NOTF_REJECT/NOTF_SHARE (Response type: reject or share notification)',
	RESPONSE_TIMESTAMP TIMESTAMP_NTZ(9) COMMENT 'Czas udzielenia odpowiedzi (Response timestamp)',
	REJECTION_REASON_CODE VARCHAR(10) COMMENT 'Kod przyczyny odrzucenia, np. CE205=brak zgody (Rejection reason code, e.g. CE205=no consent)',
	IS_ON_TIME BOOLEAN COMMENT 'Czy odpowiedz udzielona terminowo (Whether response was provided on time)',
	DEADLINE_TIMESTAMP TIMESTAMP_NTZ(9) COMMENT 'Termin regulacyjny na odpowiedz (Regulatory deadline for response)',
	CREATED_AT TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP() COMMENT 'Czas utworzenia rekordu (Record creation timestamp)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='ENERGY_RENEWABLES', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='ENERGY', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='DAILY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC12')
COMMENT='Proces 7.2 - Udostepnianie danych na wniosek. [SYNTHETIC] Simulated data request SLA compliance records.'
;"


-- PROCESS_MESSAGES

"create or replace TABLE PROCESS_MESSAGES (
	MSG_ID NUMBER(38,0) autoincrement start 1 increment 1 noorder COMMENT 'Identyfikator komunikatu procesowego (Process message identifier)',
	SWI_MSG_CODE VARCHAR(30) NOT NULL WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='IP_ADDRESS') COMMENT 'Kod komunikatu SWI, np. 2.2.1.1, 7.5.1.1, 8.1.1.1 (SWI message code)',
	PROCESS_NAME VARCHAR(100) COMMENT 'Nazwa procesu CSIRE (CSIRE process name)',
	SENDER_TYPE VARCHAR(10) COMMENT 'Typ nadawcy komunikatu: OSD/SE/OIRE (Message sender type: DSO/Seller/OIRE)',
	SENDER_CODE VARCHAR(20) COMMENT 'Kod nadawcy komunikatu (Message sender code)',
	RECEIVER_TYPE VARCHAR(10) COMMENT 'Typ odbiorcy komunikatu: OSD/SE/OIRE (Message receiver type)',
	RECEIVER_CODE VARCHAR(20) COMMENT 'Kod odbiorcy komunikatu (Message receiver code)',
	PP_ID VARCHAR(20) COMMENT 'Identyfikator Punktu Pomiarowego (Metering Point ID)',
	MSG_TIMESTAMP TIMESTAMP_NTZ(9) COMMENT 'Czas wyslania komunikatu (Message send timestamp)',
	DEADLINE_TIMESTAMP TIMESTAMP_NTZ(9) COMMENT 'Termin regulacyjny na przetworzenie komunikatu (Regulatory processing deadline)',
	WTE_STATUS VARCHAR(30) COMMENT 'Status terminowosci: Na czas/Przeterminowane (Timeliness status: On time/Overdue)',
	MSG_CONTENT_TYPE VARCHAR(50) COMMENT 'Typ zawartosci komunikatu (Message content type)',
	VALIDATION_STATUS VARCHAR(20) COMMENT 'Status walidacji: VALID/INVALID/PENDING (Validation status)',
	ERROR_CODES VARCHAR(500) COMMENT 'Kody bledow walidacji, jesli wystepuja (Validation error codes if any)',
	CREATED_AT TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP() COMMENT 'Czas utworzenia rekordu (Record creation timestamp)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='ENERGY_RENEWABLES', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='ENERGY', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='DAILY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC12')
COMMENT='Monitor komunikatow SWI - procesy skladowe. [SYNTHETIC] Simulated CSIRE SWI message flow with timestamps and status codes.'
;"
