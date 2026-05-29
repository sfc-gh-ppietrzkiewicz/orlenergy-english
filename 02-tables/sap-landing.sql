-- ORLEN_ENGLISH_DEMO.SAP_LANDING Tables


-- SAP_FAGLFLEXA

"create or replace ICEBERG TABLE SAP_FAGLFLEXA (
	RCLNT STRING NOT NULL COMMENT 'Mandant SAP — identyfikator klienta systemowego (SAP client number)',
	RBUKRS STRING NOT NULL COMMENT 'Code jednostki gospodarczej SAP FI (SAP company code / Buchungskreis)',
	GJAHR DECIMAL(4, 0) NOT NULL COMMENT 'Year obrotowy SAP FI (fiscal year / Geschäftsjahr)',
	BELNR STRING NOT NULL COMMENT 'Numer dokumentu księgowego SAP FI (accounting document number / Belegnummer)',
	BUZEI DECIMAL(3, 0) NOT NULL COMMENT 'Numer pozycji w dokumencie księgowym (line item number / Buchungszeile)',
	BUDAT DATE NOT NULL COMMENT 'Date księgowania dokumentu (posting date / Buchungsdatum)',
	BLDAT DATE COMMENT 'Date dokumentu źródłowego, np. faktury (document date / Belegdatum)',
	MONAT DECIMAL(2, 0) NOT NULL COMMENT 'Period księgowy w yearu obrotowym 01–16 (fiscal period / Monat)',
	BLART STRING NOT NULL COMMENT 'Type dokumentu księgowego: SA, RE, KR, AB itp. (document type / Belegart)',
	HKONT STRING NOT NULL COMMENT 'Numer konta Księgi Głównej (GL account number / Hauptbuchkonto)',
	PRCTR STRING COMMENT 'Centrum profitu SAP CO (profit center / Profitcenter)',
	SEGMENT STRING COMMENT 'Segment reportowy wg MSSF 8 (IFRS 8 reporting segment)',
	KOSTL STRING COMMENT 'Cost center SAP CO (cost center / Kostenstelle)',
	DMBTR DECIMAL(15, 2) NOT NULL COMMENT 'Amount w walucie lokalnej companies, domyślnie PLN (amount in local currency / Hauswährungsbetrag)',
	WRBTR DECIMAL(15, 2) COMMENT 'Amount w walucie transakcji (amount in transaction currency / Transaktionswährungsbetrag)',
	WAERS STRING DEFAULT 'PLN' COMMENT 'Code waluty transakcji ISO 4217, domyślnie PLN (transaction currency key / Währungsschlüssel)',
	DRCRK STRING NOT NULL COMMENT 'Wskaźnik strony Wn/Ma: S=Debet, H=Kredyt (debit/credit indicator / Soll-Haben-Kennzeichen)',
	SGTXT STRING COMMENT 'Tekst opisu pozycji dokumentu (line item text / Segmenttext)',
	CDC_TIMESTAMP TIMESTAMP_NTZ(6) NOT NULL COMMENT 'Znacznik czasu ekstrakcji CDC z SAP (CDC extraction timestamp from SAP)',
	CDC_OPERATION STRING NOT NULL COMMENT 'Type operacji CDC: INSERT, UPDATE, DELETE (CDC operation type)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='DAILY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC3')
COMMENT='SAP FI FAGLFLEXA — Pozycje KG GK ORLEN (symulacja CDC multi-entity). [SYNTHETIC] G/L Actual Line Items for 6 GK ORLEN entities (1000-6000) + IC elimination entries (IC00).'

 EXTERNAL_VOLUME = 'AZURE_ICEBERG_VOL'
 ICEBERG_VERSION = 2
 CATALOG = 'SNOWFLAKE'
 BASE_LOCATION = 'sap_faglflexa/';"


-- SAP_VBRP

"create or replace ICEBERG TABLE SAP_VBRP (
	RCLNT STRING NOT NULL COMMENT 'Mandant SAP (SAP client — 100=ORLEN SA)',
	VBELN STRING NOT NULL COMMENT 'Numer dokumentu fakturowania (Billing document number)',
	POSNR STRING NOT NULL COMMENT 'Pozycja w dokumencie (Item position)',
	FKDAT DATE NOT NULL COMMENT 'Date fakturowania (Billing date)',
	MATNR STRING NOT NULL COMMENT 'Numer materialu SAP (SAP material number)',
	ARKTX STRING COMMENT 'Krotki opis materialu (Material short text/description)',
	SPART STRING COMMENT 'Dzial: 10=Paliwa, 20=Sklep, 30=Myjnia (Division: 10=Fuels, 20=Shop, 30=Wash)',
	VTWEG STRING COMMENT 'Kanal dystrybucji: 10=Hurt bezp., 20=Detal, 30=Przem., 40=Lotn., 50=Morski, 60=Country. (Distribution channel)',
	FKIMG DECIMAL(13, 3) NOT NULL COMMENT 'Ilosc zafakturowana — tony dla paliw (Billed quantity — tonnes for fuels)',
	VRKME STRING COMMENT 'Unit miary sprzedazy: T=tony (Sales unit of measure: T=tonnes)',
	NETWR DECIMAL(15, 2) NOT NULL COMMENT 'Przychod netto [PLN] (Net revenue PLN)',
	WAVWR DECIMAL(15, 2) COMMENT 'Cost wlasny sprzedazy [PLN] (Cost of goods sold PLN)',
	MWSBP DECIMAL(15, 2) COMMENT 'Amount VAT [PLN] (VAT amount PLN)',
	WAERS STRING DEFAULT 'PLN' COMMENT 'Currency dokumentu (Document currency)',
	WERKS STRING COMMENT 'Code zakladu — rafineria/magasyn (Plant code — refinery/depot)',
	KUNAG STRING COMMENT 'Nabywca/odbiorca towaru (Sold-to party/customer)',
	BUKRS STRING COMMENT 'Code spolki SAP (Company code)',
	CDC_TIMESTAMP TIMESTAMP_NTZ(6) NOT NULL COMMENT 'Znacznik czasu replikacji CDC (CDC replication timestamp)',
	CDC_OPERATION STRING NOT NULL COMMENT 'Type operacji CDC: I=insert, U=update, D=delete (CDC operation type)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='DOWNSTREAM', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='PLATFORM', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='DAILY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC2')
COMMENT='RAW: SAP SD billing items (VBRP) — wholesale fuel sales. CDC simulation via ZASP.'

 EXTERNAL_VOLUME = 'AZURE_ICEBERG_VOL'
 ICEBERG_VERSION = 2
 CATALOG = 'SNOWFLAKE'
 BASE_LOCATION = 'sap_vbrp/';"


-- SAP_ACDOCA_FX

"create or replace ICEBERG TABLE SAP_ACDOCA_FX (
	RCLNT STRING NOT NULL COMMENT 'Mandant SAP (SAP client)',
	RBUKRS STRING NOT NULL COMMENT 'Code spolki SAP (SAP company code)',
	GJAHR DECIMAL(4, 0) NOT NULL COMMENT 'Year obrotowy (Fiscal year)',
	BELNR STRING NOT NULL COMMENT 'Numer dokumentu ksiegowego (Accounting document number)',
	BUZEI DECIMAL(3, 0) NOT NULL COMMENT 'Numer pozycji dokumentu (Line item number)',
	BUDAT DATE NOT NULL COMMENT 'Date ksiegowania (Posting date)',
	BLDAT DATE COMMENT 'Date dokumentu (Document date)',
	BLART STRING NOT NULL COMMENT 'Type dokumentu: FX=wyprice walutowa, SA=KG (Document type: FX=FX valuation, SA=G/L)',
	HKONT STRING NOT NULL COMMENT 'Konto KG: 240xxx=naleznosc FX, 340xxx=zobowiazanie FX (G/L account: receivable/liability)',
	KUNNR STRING COMMENT 'Numer klienta/kontrahenta (Customer/counterparty number)',
	AUGDT DATE COMMENT 'Date rozliczenia — NULL=otwarta pozycja (Clearing date — NULL=open position)',
	WAERS STRING NOT NULL COMMENT 'Currency dokumentu: EUR/USD/GBP/CZK (Document currency)',
	DMBTR DECIMAL(15, 2) NOT NULL COMMENT 'Amount w walucie lokalnej [PLN] (Amount in local currency PLN)',
	WRBTR DECIMAL(15, 2) NOT NULL COMMENT 'Amount w walucie obcej (Amount in foreign currency)',
	KURSF DECIMAL(10, 6) COMMENT 'Rate walutowy w dniu ksiegowania (Exchange rate at posting)',
	DRCRK STRING NOT NULL COMMENT 'Wskaznik Wn/Ma: S=debet, H=kredyt (Debit/credit indicator)',
	BSCHL STRING COMMENT 'Klucz ksiegowania: 40=debet, 50=kredyt (Posting key)',
	TXJCD STRING COMMENT 'Type FX: SPOT/REALIZED/UNREALIZED (FX type)',
	CDC_TIMESTAMP TIMESTAMP_NTZ(6) NOT NULL COMMENT 'Znacznik czasu replikacji CDC (CDC replication timestamp)',
	CDC_OPERATION STRING NOT NULL COMMENT 'Type operacji CDC: I/U/D (CDC operation type)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='PLATFORM', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='DAILY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC4')
COMMENT='RAW: SAP Universal Journal FX entries (ACDOCA) — treasury FX positions. CDC simulation.'

 EXTERNAL_VOLUME = 'AZURE_ICEBERG_VOL'
 ICEBERG_VERSION = 2
 CATALOG = 'SNOWFLAKE'
 BASE_LOCATION = 'sap_acdoca_fx/';"


-- SAP_COEP

"create or replace ICEBERG TABLE SAP_COEP (
	RCLNT STRING NOT NULL COMMENT 'Mandant SAP (SAP client)',
	KOKRS STRING NOT NULL COMMENT 'Area controllingu (Controlling area)',
	BELNR STRING NOT NULL COMMENT 'Numer dokumentu CO (CO document number)',
	BUZEI DECIMAL(3, 0) NOT NULL COMMENT 'Numer pozycji dokumentu (Line item number)',
	GJAHR DECIMAL(4, 0) NOT NULL COMMENT 'Year obrotowy (Fiscal year)',
	BUDAT DATE NOT NULL COMMENT 'Date ksiegowania (Posting date)',
	KOSTL STRING NOT NULL COMMENT 'Centrum costow — koduje podmiot+kategorie (Cost center — encodes entity+category)',
	KSTAR STRING NOT NULL COMMENT 'Rodzaj costu — mapuje sie na podkategorie (Cost element — maps to subcategory)',
	LIFNR STRING COMMENT 'Numer dostawcy (Vendor number)',
	WRTTP STRING NOT NULL COMMENT 'Type wartosci: 01=plan/budzet, 04=realizacja, 06=zobowiazanie (Value type)',
	BEKNZ STRING NOT NULL COMMENT 'Wskaznik Wn/Ma: S=debet(cost), H=kredyt(storno) (Debit/credit indicator)',
	WKGBTR DECIMAL(15, 2) NOT NULL COMMENT 'Amount w walucie areau controllingu [PLN] (Amount in controlling area currency PLN)',
	BUKRS STRING COMMENT 'Code spolki (Company code)',
	BLART STRING COMMENT 'Type dokumentu (Document type)',
	CDC_TIMESTAMP TIMESTAMP_NTZ(6) NOT NULL COMMENT 'Znacznik czasu replikacji CDC (CDC replication timestamp)',
	CDC_OPERATION STRING NOT NULL COMMENT 'Type operacji CDC: I/U/D (CDC operation type)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='PLATFORM', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='DAILY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC5')
COMMENT='RAW: SAP CO line items (COEP) — cost center actuals/budgets/commitments. Multi-ERP CDC simulation.'

 EXTERNAL_VOLUME = 'AZURE_ICEBERG_VOL'
 ICEBERG_VERSION = 2
 CATALOG = 'SNOWFLAKE'
 BASE_LOCATION = 'sap_coep/';"
