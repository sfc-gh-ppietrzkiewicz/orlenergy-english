-- ORLEN Semantic Views (Cortex Analyst)
-- These define the natural language interface for each UC
-- Deploy AFTER tables are created



-- ====== SV_UC1_MODS (ORLEN_ENGLISH_DEMO.RFP) ======

"create or replace semantic view SV_UC1_MODS
	tables (
		MODS as ORLEN_ENGLISH_DEMO.RFP.UC1_MODS primary key (REPORT_DATE,COUNTRY,PRODUCT_GROUP) with synonyms=('MODS report','IEA petroleum','petroleum date') comment='IEA MODS – global supply and demand date for petroleum products'
	)
	facts (
		MODS.SUPPLY_KBPD as SUPPLY_KBPD comment='Supply [thousands barrels/day]',
		MODS.DEMAND_KBPD as DEMAND_KBPD comment='Demand [thousands barrels/day]',
		MODS.NET_IMPORTS_KBPD as NET_IMPORTS_KBPD comment='Net import [thousands] barrels/day]',
		MODS.STOCKS_MBBLS as STOCKS_MBBLS comment='Inventories [million barrels]',
		MODS.DAYS_FORWARD_COVER as DAYS_FORWARD_COVER comment='Inventory coverage [days] – OECD minimum: 90 days'
	)
	dimensions (
		MODS.REPORT_DATE as REPORT_DATE with synonyms=('date','month','period') comment='Report date (monthly)',
		MODS.COUNTRY as COUNTRY with synonyms=('country','country','country') comment='Country',
		MODS.REGION as REGION with synonyms=('region','geographic area') comment='IEA Geographic Region',
		MODS.PRODUCT_GROUP as PRODUCT_GROUP with synonyms=('product','fuel','oil','gasoline','diesel','product') comment='Product group of liquid fuels'
	)
	metrics (
		MODS.TOTAL_SUPPLY as SUM(mods.supply_kbpd) with synonyms=('total supply','sum of supply','total supply') comment='Total supply of petroleum products [thousands barrels/day]',
		MODS.TOTAL_DEMAND as SUM(mods.demand_kbpd) with synonyms=('total demand','total demandu','total demand') comment='Total demand for petroleum products [thousands barrels/day]',
		MODS.BALANCE as SUM(mods.supply_kbpd) - SUM(mods.demand_kbpd) with synonyms=('balance','supply balance','surplus','deficyt') comment='Balance of supply and demand (>0 = surplus, <0 = deficit)',
		MODS.AVG_FORWARD_COVER as AVG(mods.days_forward_cover) with synonyms=('inventory coverage','days of supplies','OECD compliance') comment='Average stock coverage [days]',
		MODS.TOTAL_NET_IMPORTS as SUM(mods.net_imports_kbpd) with synonyms=('net imports','balance importu') comment='Łączny net imports'
	)
	comment='UC1 – IEA MODS: global supply/demand date for petroleum products. Owner: Marek Sitarski, VP Downstream. Source: IEA MODS files (monthly).';"


-- ====== SV_UC2_WHOLESALE (ORLEN_ENGLISH_DEMO.RFP) ======

"create or replace semantic view SV_UC2_WHOLESALE
	tables (
		SALES as ORLEN_ENGLISH_DEMO.RFP.UC2_WHOLESALE_DT primary key (REPORT_DATE,PRODUCT_CODE,CUSTOMER_SEGMENT) with synonyms=('wholesale sales','volume','wholesale sales','report volumeu') comment='Dzienna wholesale sales paliw vs plan 2019-2025 (Dynamic Table z SAP VBRP)',
		MACRO as ORLEN_ENGLISH_DEMO.RFP.V_MARKETPLACE_ECONOMIC_INDICATORS primary key (VARIABLE_NAME,INDICATOR_DATE) with synonyms=('makroekonomia','CPI','PPI','industrial production','wskazniki makro','FRED','kontekst makro') comment='Wskazniki makroekonomiczne FRED (Snowflake Marketplace) — CPI fuel oil, petroleum refinery shipments, industrial production'
	)
	facts (
		SALES.VOLUME_ACTUAL_T as VOLUME_ACTUAL_T comment='Volume rzeczywisty [tony]',
		SALES.VOLUME_PLAN_OPS_T as VOLUME_PLAN_OPS_T comment='Operational plan [tony]',
		SALES.VOLUME_PLAN_FIN_T as VOLUME_PLAN_FIN_T comment='Financial plan [tony]',
		SALES.PRICE_PLN_T as PRICE_PLN_T comment='Price [PLN/ton] - MASKED for roles without ORLEN_ENGLISH_TRADING_CONSUMER',
		SALES.MARGIN_PLN_T as MARGIN_PLN_T comment='Marza [PLN/ton] - MASKED for roles without ORLEN_ENGLISH_TRADING_CONSUMER',
		SALES.REVENUE_PLN as REVENUE_PLN comment='Revenue [PLN] - MASKED for roles without ORLEN_ENGLISH_TRADING_CONSUMER',
		SALES.DEVIATION_OPS as SALES.VOLUME_ACTUAL_T - SALES.VOLUME_PLAN_OPS_T comment='Deviation from plan operacyjnego [tony]',
		SALES.DEVIATION_PCT_OPS as (SALES.VOLUME_ACTUAL_T - SALES.VOLUME_PLAN_OPS_T) / NULLIF(SALES.VOLUME_PLAN_OPS_T, 0) * 100 comment='Deviation from plan operacyjnego [%]'
	)
	dimensions (
		SALES.REPORT_DATE as REPORT_DATE with synonyms=('date','day','tyday','month','kwartal','year') comment='Date sprzedazy (dayna)',
		SALES.PRODUCT_CODE as PRODUCT_CODE with synonyms=('product code','product') comment='Product code fuelwego',
		SALES.PRODUCT_NAME as PRODUCT_NAME with synonyms=('product name','fuel','diesel','gasoline','ON','PB95','JET','LPG') comment='Product name fuelwego',
		SALES.CUSTOMER_SEGMENT as CUSTOMER_SEGMENT with synonyms=('customer segment','segment','wholesale','retail','industrial') comment='Customer segment',
		MACRO.VARIABLE_NAME as VARIABLE_NAME with synonyms=('wskaznik makro','variable','CPI fuel','petroleum refinery','industrial production','nazwa wskaznika') comment='Name zmiennej makroekonomicznej FRED',
		MACRO.INDICATOR_DATE as INDICATOR_DATE with synonyms=('date wskaznika','date makro') comment='Date odczytu wskaznika makroekonomicznego',
		MACRO.UNIT as UNIT with synonyms=('unit wskaznika') comment='Unit wskaznika makroekonomicznego',
		MACRO.FREQUENCY as FREQUENCY with synonyms=('czestotliwosc','monthly','quarterly') comment='Czestotliwosc publikacji wskaznika',
		MACRO.SEASONALLY_ADJUSTED as SEASONALLY_ADJUSTED with synonyms=('sezonowosc','wyrownany sezonowo','SA','NSA') comment='Czy wskaznik jest wyrownany sezonowo'
	)
	metrics (
		SALES.TOTAL_VOLUME_ACTUAL as SUM(SALES.VOLUME_ACTUAL_T) with synonyms=('laczny volume','volume sprzedazy','total volumeu','total volume') comment='Laczny volume sprzedazy [tony]',
		SALES.TOTAL_VOLUME_PLAN_OPS as SUM(SALES.VOLUME_PLAN_OPS_T) with synonyms=('operational plan','volume planowany') comment='Laczny operational plan [tony]',
		SALES.TOTAL_VOLUME_PLAN_FIN as SUM(SALES.VOLUME_PLAN_FIN_T) with synonyms=('financial plan','budzet volumeu') comment='Laczny financial plan [tony]',
		SALES.TOTAL_REVENUE_PLN as SUM(SALES.REVENUE_PLN) with synonyms=('przychod','przychody','revenue','wartosc sprzedazy') comment='Laczny przychod ze sprzedazy [PLN]',
		SALES.EXECUTION_RATE_OPS as SUM(SALES.VOLUME_ACTUAL_T) / NULLIF(SUM(SALES.VOLUME_PLAN_OPS_T), 0) * 100 with synonyms=('realizacja planu','wykonanie planu','plan execution') comment='Plan execution operacyjnego [%]',
		SALES.AVG_MARGIN as AVG(SALES.MARGIN_PLN_T) with synonyms=('srednia marza','marza jednostkowa') comment='Srednia marza [PLN/tona]',
		SALES.TOTAL_DEVIATION_OPS as SUM(SALES.VOLUME_ACTUAL_T) - SUM(SALES.VOLUME_PLAN_OPS_T) with synonyms=('deviation','delta volumeu','niedobor','nadwyzka') comment='Laczne deviation from plan operacyjnego [tony]'
	)
	comment='UC2 — Volume sprzedazy hurtowej ORLEN vs plan, 2019-2025 + kontekst makroekonomiczny (FRED via Snowflake Marketplace). Masking: PRICE_PLN_T, MARGIN_PLN_T, REVENUE_PLN (MASK_TRADING_AMOUNT). Wlasciciel: Marek Sitarski, VP Downstream.';"


-- ====== SV_UC3_REVENUE (ORLEN_ENGLISH_DEMO.RFP) ======

"create or replace semantic view SV_UC3_REVENUE
	tables (
		REV as ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT primary key (PERIOD,SEGMENT,SUBSEGMENT,OBLIGATION_TYPE) with synonyms=('przychody','segmentacja','MSSF 15','IFRS 15','kontrakty') comment='Segmentacja przychodow MSSF 15 — aktywa i zobowiazania contractual (Dynamic Table z SAP FAGLFLEXA)'
	)
	facts (
		REV.REVENUE_RECOGNIZED_PLN as REVENUE_RECOGNIZED_PLN comment='Przychod ujety [PLN]',
		REV.CONTRACT_ASSET_PLN as CONTRACT_ASSET_PLN comment='Aktywa contractual [PLN]',
		REV.CONTRACT_LIABILITY_PLN as CONTRACT_LIABILITY_PLN comment='Zobowiazania contractual [PLN]',
		REV.DEFERRED_PLN as DEFERRED_PLN comment='Przychod odroczony [PLN]',
		REV.NET_CONTRACT_BALANCE as REV.CONTRACT_ASSET_PLN - REV.CONTRACT_LIABILITY_PLN comment='Balance netto kontraktow [PLN] = aktywa - zobowiazania'
	)
	dimensions (
		REV.PERIOD as PERIOD with synonyms=('period','month','kwartal','year') comment='Period reportowania (miesieczny)',
		REV.SEGMENT as SEGMENT with synonyms=('segment','dzial','area biznesowy','Downstream','Upstream','Energy','C&P') comment='Segment biznesowy ORLEN',
		REV.SUBSEGMENT as SUBSEGMENT with synonyms=('podsegment','pod-segment','subsegment') comment='Pod-segment biznesowy',
		REV.OBLIGATION_TYPE as OBLIGATION_TYPE with synonyms=('zobowiazanie do wykonania','typ kontraktu','Short-term','Long-term') comment='Type zobowiazania MSSF 15 (krotko/dlugoterminowe)'
	)
	metrics (
		REV.TOTAL_REVENUE_RECOGNIZED as SUM(REV.REVENUE_RECOGNIZED_PLN) with synonyms=('przychod laczny','total przychodow','revenue recognized','przychod ujety') comment='Laczne przychody ujete wg MSSF 15 [PLN]',
		REV.TOTAL_CONTRACT_ASSETS as SUM(REV.CONTRACT_ASSET_PLN) with synonyms=('aktywa contractual','contract assets','naleznosci contractual') comment='Laczne aktywa contractual [PLN]',
		REV.TOTAL_CONTRACT_LIABILITIES as SUM(REV.CONTRACT_LIABILITY_PLN) with synonyms=('zobowiazania contractual','contract liabilities','zaliczki od klientow') comment='Laczne zobowiazania contractual [PLN]',
		REV.TOTAL_DEFERRED as SUM(REV.DEFERRED_PLN) with synonyms=('przychod odroczony','deferred revenue') comment='Laczny przychod odroczony [PLN]',
		REV.NET_CONTRACT_BALANCE_TOTAL as SUM(REV.CONTRACT_ASSET_PLN) - SUM(REV.CONTRACT_LIABILITY_PLN) with synonyms=('balance kontraktow','net contract position','pozycja kontraktowa netto') comment='Balance netto kontraktow [PLN] (>0 = aktywa > zobowiazania)'
	)
	comment='UC3 — Segmentacja przychodow MSSF 15/IFRS 15 ORLEN. Zrodlo: SAP FI FAGLFLEXA → Dynamic Table UC3_REVENUE_DT. Wlasciciel: Robert Jedrzejczyk, VP Finance.';"


-- ====== SV_UC4_FX (ORLEN_ENGLISH_DEMO.RFP) ======

"create or replace semantic view SV_UC4_FX
	tables (
		FX as ORLEN_ENGLISH_DEMO.RFP.UC4_FX_DT primary key (POSITION_DATE,CLIENT_ID,CONTRACT_ID) with synonyms=('roznice rateowe','currency risk','treasury','rate walutowy','FX position') comment='Dzienna FX position ORLEN - RECEIVABLE/LIABILITY wg klientow (Dynamic Table z SAP ACDOCA FX)',
		ECB as ORLEN_ENGLISH_DEMO.RFP.ECB_FX_RATES primary key (RATE_DATE,CURRENCY) with synonyms=('rate ECB','European Central Bank','rate europejski','walidacja ECB') comment='Ratey walutowe ECB przeliczone na PLN — walidacja krzyzowa z NBP',
		MKT_FX as ORLEN_ENGLISH_DEMO.RFP.V_MARKETPLACE_FX_RATES primary key (RATE_DATE,VARIABLE_NAME) with synonyms=('Marketplace FX','rate Marketplace','rate rynkowy','Snowflake FX') comment='Ratey walutowe ze Snowflake Marketplace — 7 par PLN (EUR,USD,GBP,NOK,CZK,SEK,CHF)'
	)
	facts (
		FX.EXPOSURE_FC as EXPOSURE_FC comment='Ekspozycja [currency obca]',
		FX.NBP_RATE as NBP_RATE comment='Rate NBP',
		FX.EXPOSURE_PLN as EXPOSURE_PLN comment='Ekspozycja [PLN]',
		FX.REALIZED_PLN as REALIZED_PLN comment='Roznica rateowa zrealizowana [PLN]',
		FX.UNREALIZED_PLN as UNREALIZED_PLN comment='Roznica rateowa niezrealizowana [PLN]',
		FX.TOTAL_PNL as FX.REALIZED_PLN + FX.UNREALIZED_PLN comment='Laczny result FX [PLN] = zrealizowany + niezrealizowany',
		ECB.PLN_RATE as PLN_RATE comment='Rate ECB przeliczony na PLN — do walidacji krzyzowej z NBP',
		MKT_FX.RATE as RATE comment='Rate Marketplace FX — trzecie zrodlo walidacji'
	)
	dimensions (
		FX.POSITION_DATE as POSITION_DATE with synonyms=('date pozycji','day','date') comment='Date pozycji walutowej (dayna)',
		FX.CLIENT_ID as CLIENT_ID with synonyms=('klient','kontrahent ID') comment='ID kontrahenta',
		FX.CLIENT_NAME as CLIENT_NAME with synonyms=('nazwa klienta','kontrahent','firma') comment='Contractor name - MASKED for roles without ORLEN_FINANCE_CONSUMER',
		FX.CURRENCY as CURRENCY with synonyms=('currency','EUR','USD','GBP','CZK') comment='Currency pozycji FX',
		FX.POSITION_TYPE as POSITION_TYPE with synonyms=('typ pozycji','RECEIVABLE','LIABILITY','naleznosc','zobowiazanie') comment='Type pozycji: RECEIVABLE lub LIABILITY',
		ECB.RATE_DATE as RATE_DATE with synonyms=('date rateu ECB','date rateu walidacji') comment='Date rateu walidacji (ECB)',
		MKT_FX.BASE_CURRENCY_ID as BASE_CURRENCY_ID with synonyms=('currency bazowa Marketplace') comment='Currency bazowa pary Marketplace',
		MKT_FX.QUOTE_CURRENCY_ID as QUOTE_CURRENCY_ID with synonyms=('currency kwotowana Marketplace') comment='Currency kwotowana pary Marketplace',
		MKT_FX.VARIABLE_NAME as VARIABLE_NAME with synonyms=('nazwa pary Marketplace','NOK PLN','SEK PLN','CHF PLN') comment='Name zmiennej FX Marketplace'
	)
	metrics (
		FX.TOTAL_EXPOSURE_PLN as SUM(FX.EXPOSURE_PLN) with synonyms=('eksFX position','laczna ekspozycja','FX exposure') comment='Laczna eksFX position [PLN]',
		FX.TOTAL_REALIZED_PLN as SUM(FX.REALIZED_PLN) with synonyms=('roznice rateowe zrealizowane','result walutowy zrealizowany') comment='Laczne roznice rateowe zrealizowane [PLN]',
		FX.TOTAL_UNREALIZED_PLN as SUM(FX.UNREALIZED_PLN) with synonyms=('roznice rateowe niezrealizowane','result walutowy niezrealizowany') comment='Laczne roznice rateowe niezrealizowane [PLN]',
		FX.NET_PNL as SUM(FX.REALIZED_PLN) + SUM(FX.UNREALIZED_PLN) with synonyms=('result FX','result walutowy','PnL walutowy','roznice rateowe lacznie') comment='Laczny result roznic rateowych [PLN]',
		FX.AVG_NBP_RATE as AVG(FX.NBP_RATE) with synonyms=('rate NBP','sredni rate NBP','rate sredni') comment='Sredni rate NBP dla periodu',
		ECB.AVG_ECB_RATE as AVG(ECB.PLN_RATE) with synonyms=('sredni rate ECB','ECB average rate') comment='Sredni rate ECB PLN dla periodu',
		MKT_FX.AVG_MKT_RATE as AVG(MKT_FX.RATE) with synonyms=('sredni rate Marketplace','Marketplace average rate') comment='Sredni rate Marketplace FX dla periodu'
	)
	comment='UC4 — Daily report roznic rateowych FX + walidacja wielozrodlowa: NBP vs ECB vs Snowflake Marketplace. Masking: CLIENT_NAME (MASK_CLIENT_NAME), kolumny finansowe (MASK_FINANCIAL_AMOUNT). Wlasciciel: Robert Jedrzejczyk, VP Finance/Treasury.';"


-- ====== SV_UC5_COSTS (ORLEN_ENGLISH_DEMO.RFP) ======

"create or replace semantic view SV_UC5_COSTS
	tables (
		COSTS as ORLEN_ENGLISH_DEMO.RFP.UC5_COSTS primary key (PERIOD,ENTITY,COST_CATEGORY,VENDOR_NAME,ERP_SOURCE) with synonyms=('costs','report costow','cost report','costs operacyjne','costs rafinerii') comment='Report costow GK ORLEN — multi-ERP konsolidacja (SAP CO/MM/FI)'
	)
	facts (
		COSTS.BUDGET_PLN as BUDGET_PLN comment='Budzet [PLN]',
		COSTS.ACTUAL_PLN as ACTUAL_PLN comment='Costs zrealizowane [PLN]',
		COSTS.COMMITMENT_PLN as COMMITMENT_PLN comment='Zobowiazania (zamowienia otwarte) [PLN]',
		COSTS.VARIANCE_PLN as COSTS.BUDGET_PLN - COSTS.ACTUAL_PLN comment='Deviation budzetu [PLN] = budzet - realizacja',
		COSTS.TOTAL_COMMITTED as COSTS.ACTUAL_PLN + COSTS.COMMITMENT_PLN comment='Lacznie zaangasowane [PLN] = realizacja + zobowiazania'
	)
	dimensions (
		COSTS.PERIOD as PERIOD with synonyms=('period','month','kwartal','year') comment='Period costowy',
		COSTS.ENTITY as ENTITY with synonyms=('spolka','podmiot','entity','ORLEN','Unipetrol','Deutschland') comment='Spolka ORLEN Group',
		COSTS.COST_CATEGORY as COST_CATEGORY with synonyms=('kategoria','utrzymanie','energy','katalizatory','logistyka','srodowisko','IT','CAPEX','infrastruktura') comment='Kategoria costowa',
		COSTS.SUBCATEGORY as SUBCATEGORY with synonyms=('pod-kategoria','subkategoria','serwis mechaniczny','remonty','DCS','SCADA','gas ziemny','transport') comment='Pod-kategoria costowa',
		COSTS.VENDOR_NAME as VENDOR_NAME with synonyms=('supplier','firma','kontrahent','vendor','Siemens','Honeywell','ABB','BASF','PERN','Technip') comment='Name dostawcy',
		COSTS.CAPEX_OPEX as CAPEX_OPEX with synonyms=('CAPEX','OPEX','inwestycje','costs operacyjne') comment='CAPEX lub OPEX',
		COSTS.ERP_SOURCE as ERP_SOURCE with synonyms=('zrodlo ERP','SAP','system','SAP_CO','SAP_MM','SAP_FI','controlling','materialy','finanse') comment='Modul SAP zrodlowy: CO (controlling), MM (materialy), FI (finanse)'
	)
	metrics (
		COSTS.TOTAL_BUDGET as SUM(COSTS.BUDGET_PLN) with synonyms=('budzet laczny','total budzetu','total budget') comment='Laczny budzet [PLN]',
		COSTS.TOTAL_ACTUAL as SUM(COSTS.ACTUAL_PLN) with synonyms=('costs laczne','realizacja','costs rzeczywiste','actual costs') comment='Laczne costs zrealizowane [PLN]',
		COSTS.TOTAL_COMMITMENT as SUM(COSTS.COMMITMENT_PLN) with synonyms=('zobowiazania','zamowienia otwarte','commitments') comment='Laczne zobowiazania [PLN]',
		COSTS.BUDGET_VARIANCE as SUM(COSTS.BUDGET_PLN) - SUM(COSTS.ACTUAL_PLN) with synonyms=('deviation od budzetu','oszczednosci','przekroczenie budzetu','variance') comment='Deviation od budzetu [PLN] (>0 = ponizej budzetu)',
		COSTS.BUDGET_UTILIZATION as SUM(COSTS.ACTUAL_PLN) / NULLIF(SUM(COSTS.BUDGET_PLN), 0) * 100 with synonyms=('realizacja budzetu','wykonanie budzetu','budget utilization') comment='Realizacja budzetu [%]'
	)
	comment='UC5 — Report costow GK ORLEN, multi-ERP: SAP_CO, SAP_MM, SAP_FI. Kategorie: utrzymanie i remonty, katalizatory, energy, logistyka, ochrona srodowiska, IT, infrastruktura CAPEX. Wlasciciel: Robert Jedrzejczyk, VP Finance.';"


-- ====== SV_UC6_UPSTREAM (ORLEN_ENGLISH_DEMO.RFP) ======

"create or replace semantic view SV_UC6_UPSTREAM
	tables (
		EP as ORLEN_ENGLISH_DEMO.RFP.UC6_UPSTREAM primary key (QUARTER_DATE,FIELD_NAME) with synonyms=('upstream','zloze','wydobycie','oil','gas','resulti upstream') comment='Quarterne resulti finansowe EP – production, rezerwy, EBITDA',
		SODIR as ORLEN_ENGLISH_DEMO.RFP.NPD_PRODUCTION primary key (REPORT_MONTH,FIELD_NAME) with synonyms=('NPD','Norwegia','Norwegian Petroleum Directorate','norweska production','sokkeldirektoratet','Gina Krog','benchmark norweski') comment='Miesieczna production norweskich pol naftowych — data SODIR/NPD. Pole: Gina Krog (ORLEN 41.3%)'
	)
	facts (
		EP.PRODUCTION_BOED as PRODUCTION_BOED comment='Production [boe/dobe]',
		EP.RESERVES_2P_MMBOE as RESERVES_2P_MMBOE comment='Rezerwy 2P [mln boe]',
		EP.CAPEX_MUSD as CAPEX_MUSD comment='CAPEX [mln USD]',
		EP.OPEX_USD_BOE as OPEX_USD_BOE comment='OPEX [USD/boe]',
		EP.REVENUE_MUSD as REVENUE_MUSD comment='Przychody [mln USD] — MASKED',
		EP.EBITDA_MUSD as EBITDA_MUSD comment='EBITDA [mln USD] — MASKED',
		EP.REVENUE_PLN as REVENUE_PLN comment='Przychody [PLN] — MASKED',
		EP.EBITDA_PLN as EBITDA_PLN comment='EBITDA [PLN] — MASKED',
		EP.REVENUE_FC as REVENUE_FC comment='Przychody [currency funkcjonalna]',
		EP.EBITDA_FC as EBITDA_FC comment='EBITDA [currency funkcjonalna]',
		EP.EBITDA_MARGIN as ep.ebitda_musd / NULLIF(ep.revenue_musd, 0) * 100 comment='Marza EBITDA [%]',
		SODIR.OIL_GROSS_MILL_SM3 as OIL_GROSS_MILL_SM3 comment='Production ropy brutto Norwegia [mln Sm3]',
		SODIR.OIL_NET_MILL_SM3 as OIL_NET_MILL_SM3 comment='Production ropy netto Norwegia [mln Sm3]',
		SODIR.GAS_GROSS_BILL_SM3 as GAS_GROSS_BILL_SM3 comment='Production gasu brutto Norwegia [mld Sm3]',
		SODIR.NGL_GROSS_MILL_SM3 as NGL_GROSS_MILL_SM3 comment='Production NGL brutto Norwegia [mln Sm3]',
		SODIR.COND_GROSS_MILL_SM3 as COND_GROSS_MILL_SM3 comment='Production kondensatu brutto Norwegia [mln Sm3]',
		SODIR.WATER_MILL_SM3 as WATER_MILL_SM3 comment='Production wody Norwegia [mln Sm3]'
	)
	dimensions (
		EP.QUARTER_DATE as QUARTER_DATE with synonyms=('kwartal','period','Q1','Q2','Q3','Q4') comment='Quarter (1. day kwartalu)',
		EP.FIELD_NAME as FIELD_NAME with synonyms=('zloze','pole','Bystrice','Duchcov','Plotki','Barnowko','Lubiatow','Miocin','Pakri','Gina Krog') comment='Name zloza EP lub pola norweskiego',
		EP.COUNTRY as COUNTRY with synonyms=('country','Polska','Czechy','Estonia','Czech Republic','Norway') comment='Country lokalizacji zloza',
		EP.ASSET_TYPE as ASSET_TYPE with synonyms=('typ zasobu','oil','gas','lupki bitumiczne','Oil Shale') comment='Type zasobu weglowodorowego',
		EP.BUSINESS_LINE as BUSINESS_LINE with synonyms=('linia biznesowa','EP Poland','EP Czech','EP Baltics') comment='Linia biznesowa EP',
		EP.FUNCTIONAL_CURRENCY as FUNCTIONAL_CURRENCY with synonyms=('currency funkcjonalna','PLN','CZK','EUR') comment='Currency funkcjonalna zloza',
		SODIR.REPORT_MONTH as REPORT_MONTH with synonyms=('month reportu','month produkcji') comment='Month reportu produkcji SODIR'
	)
	metrics (
		EP.TOTAL_PRODUCTION as SUM(ep.production_boed) with synonyms=('production laczna','wydobycie','volume produkcji','total production') comment='Laczna production [boe/dobe]',
		EP.TOTAL_RESERVES as SUM(ep.reserves_2p_mmboe) with synonyms=('rezerwy','rezerwy 2P','zasoby','reserves') comment='Laczne rezerwy 2P [mln boe]',
		EP.TOTAL_REVENUE_USD as SUM(ep.revenue_musd) with synonyms=('przychody USD','revenue USD','przychody upstream') comment='Laczne przychody EP [mln USD]',
		EP.TOTAL_EBITDA_USD as SUM(ep.ebitda_musd) with synonyms=('EBITDA total','profit operacyjny','result operacyjny') comment='Laczna EBITDA [mln USD]',
		EP.TOTAL_CAPEX as SUM(ep.capex_musd) with synonyms=('CAPEX total','naklady inwestycyjne','inwestycje EP') comment='Laczne naklady inwestycyjne [mln USD]',
		EP.AVG_OPEX_PER_BOE as AVG(ep.opex_usd_boe) with synonyms=('OPEX jednostkowy','cost wydobycia','lifting cost') comment='Sredni cost operacyjny [USD/boe]',
		EP.AVG_EBITDA_MARGIN as AVG(ep.ebitda_musd / NULLIF(ep.revenue_musd, 0) * 100) with synonyms=('marza EBITDA','rentownosc EBITDA','EBITDA margin') comment='Srednia marza EBITDA [%]',
		EP.TOTAL_REVENUE_PLN as SUM(ep.revenue_pln) with synonyms=('przychody PLN','revenue PLN') comment='Laczne przychody EP [PLN]',
		EP.TOTAL_EBITDA_PLN as SUM(ep.ebitda_pln) with synonyms=('EBITDA PLN','result w zlotych') comment='Laczna EBITDA [PLN]',
		SODIR.TOTAL_OIL_GROSS as SUM(SODIR.OIL_GROSS_MILL_SM3) with synonyms=('laczna oil brutto Norwegia','Norwegian oil gross') comment='Laczna production ropy brutto Norwegia [mln Sm3]',
		SODIR.TOTAL_OIL_NET as SUM(SODIR.OIL_NET_MILL_SM3) with synonyms=('laczna oil netto Norwegia','Norwegian oil net') comment='Laczna production ropy netto Norwegia [mln Sm3]',
		SODIR.TOTAL_GAS as SUM(SODIR.GAS_GROSS_BILL_SM3) with synonyms=('laczny gas Norwegia','Norwegian gas') comment='Laczna production gasu Norwegia [mld Sm3]'
	)
	comment='UC6 – Resulti finansowe EP Upstream ORLEN + benchmark SODIR (Norwegian Petroleum Directorate). Pole benchmarkowe: Gina Krog (ORLEN Upstream Norway 41.3%). Masking: REVENUE/EBITDA PLN i MUSD. Wlasciciel: Ireneusz Prugar, VP Upstream.';"


-- ====== SV_UC7_WIND (ORLEN_ENGLISH_DEMO.RFP) ======

"create or replace semantic view SV_UC7_WIND
	tables (
		SENSOR as ORLEN_ENGLISH_DEMO.RFP.UC7_WIND_SENSOR primary key (TS,TURBINE_ID) with synonyms=('turbinee','data sensorowe','AVEVA PI','odczyty sensora') comment='Odczyty sensorow turbine wiatrowych 15-minutowe',
		WEATHER as ORLEN_ENGLISH_DEMO.RFP.UC7_WEATHER primary key (TS) with synonyms=('pogoda','meteorologia','IMGW','forecast pogody') comment='Data meteorologiczne stacji Kobylnica godzinowe',
		MARKET as ORLEN_ENGLISH_DEMO.RFP.UC7_MARKET primary key (TS) with synonyms=('rynek energii','PSE','TGE','price energii','balanceowanie') comment='Data rynku energii PSE/TGE godzinowe',
		CLIMATE as ORLEN_ENGLISH_DEMO.RFP.V_MARKETPLACE_CLIMATE_WATCH primary key (COUNTRY,VARIABLE_NAME,YEAR) with synonyms=('Climate Watch','emisje CO2','GHG','ESG','dekarbonizacja','slad weglowy') comment='Emisje GHG wg countryow z Climate Watch (WRI) — Polska, Czechy, Norwegia, Niemcy, EU-27'
	)
	relationships (
		SENSOR_TO_MARKET as SENSOR(TS_HOUR) references MARKET(TS),
		SENSOR_TO_WEATHER as SENSOR(TS_HOUR) references WEATHER(TS)
	)
	dimensions (
		SENSOR.TS as TS with synonyms=('czas','timestamp','godzina','day','month') comment='Znacznik czasu 15-minutowy',
		SENSOR.TURBINE_ID as TURBINE_ID with synonyms=('turbinee','T01','T02','T03','numer turbiney') comment='ID turbiney T01-T18',
		SENSOR.STATUS as STATUS with synonyms=('status','failure','FAULT','OK','WARNING','stan turbiney') comment='Status operacyjny turbiney',
		WEATHER.IS_FORECAST as IS_FORECAST with synonyms=('forecast','forecast','data historyczne') comment='Czy data meteorologiczne sa forecast',
		CLIMATE.COUNTRY as COUNTRY with synonyms=('country emisji','Polska emisje','Norwegia emisje') comment='Country w danych Climate Watch (PL/CZ/NO/DE/EU27)',
		CLIMATE.VARIABLE_NAME as VARIABLE_NAME with synonyms=('variable emisji','typ GHG','emisja CO2') comment='Name zmiennej emisji GHG Climate Watch',
		CLIMATE.YEAR as YEAR with synonyms=('year emisji','year Climate Watch') comment='Year danych emisji GHG',
		CLIMATE.UNIT as UNIT with synonyms=('unit emisji','MtCO2e') comment='Unit emisji GHG'
	)
	metrics (
		SENSOR.TOTAL_FARM_POWER as SUM(sensor.power_output_kw) with synonyms=('power farmy','laczna generacja','production energii','farm power') comment='Laczna power wszystkich turbine farmy kW',
		SENSOR.AVG_TURBINE_POWER as AVG(sensor.power_output_kw) with synonyms=('srednia power turbiney','srednia generacja') comment='Srednia power jednej turbiney kW',
		SENSOR.COUNT_FAULTS as COUNT_IF(sensor.status = 'FAULT') with synonyms=('liczba awarii','awarie','faults') comment='Count turbineogodzin z failure',
		SENSOR.AVAILABILITY as (COUNT_IF(sensor.status = 'OK') / NULLIF(COUNT(sensor.status), 0)) * 100 with synonyms=('dostepnosc','dyspozycyjnosc farmy','availability') comment='Dyspozycyjnosc farmy procent',
		MARKET.AVG_PSE_PRICE as AVG(market.pse_price_pln_mwh) with synonyms=('price energii PSE','price hurtowa','average PSE price') comment='Srednia price PSE PLN/MWh',
		MARKET.AVG_TGE_PRICE as AVG(market.tge_price_pln_mwh) with synonyms=('price TGE','price spot','average TGE price') comment='Srednia price TGE spot PLN/MWh',
		CLIMATE.AVG_EMISSIONS as AVG(CLIMATE.VALUE) with synonyms=('emisje srednie','GHG srednie','sredni slad weglowy') comment='Srednia wartosc emisji GHG [MtCO2e]'
	)
	comment='UC7 Farm wiatrowa Kobylnica 18 turbine 36 MW + ESG emisje CO2 (Climate Watch/WRI via Snowflake Marketplace). Wlasciciel: Tomasz Staszak VP Energy ORLEN Energy.';"


-- ====== SV_UC9_EV (ORLEN_ENGLISH_DEMO.RFP) ======

"create or replace semantic view SV_UC9_EV
	tables (
		SITES as ORLEN_ENGLISH_DEMO.EV_SITE_FINDER.H3_SCORED primary key (H3_INDEX) with synonyms=('stacje EV','planowanie lokalizacji','ladowanie EV','EV charging','site selection') comment='Scoring lokalizacji stacji EV na siatce H3 (Geoportal/GUGiK)'
	)
	facts (
		SITES.TOTAL_SCORE as TOTAL_SCORE comment='Laczny result lokalizacji (0-90)',
		SITES.DEMAND_SCORE as DEMAND_SCORE comment='Sub-score demandu (0-30)',
		SITES.GRID_SCORE as GRID_SCORE comment='Sub-score sieci (0-25)',
		SITES.COMPETITION_SCORE as COMPETITION_SCORE comment='Sub-score konkurencji (0-20)',
		SITES.ZONING_SCORE as ZONING_SCORE comment='Sub-score strefowania (0-15)',
		SITES.POI_COUNT as POI_COUNT comment='Count POI w heksagonie',
		SITES.TOTAL_PARKING_CAPACITY as TOTAL_PARKING_CAPACITY comment='Pojemnosc parkingowa',
		SITES.DIST_TO_MAJOR_SUBSTATION_M as DIST_TO_MAJOR_SUBSTATION_M comment='Odleglosc do GPZ 110kV+ [m]',
		SITES.EV_STATIONS_WITHIN_2KM as EV_STATIONS_WITHIN_2KM comment='Stacje EV w promieniu 2km'
	)
	dimensions (
		SITES.H3_INDEX as H3_INDEX with synonyms=('heksagon','lokalizacja','hex') comment='Indeks siatki H3 rez. 8',
		SITES.CENTER_LAT as CENTER_LAT comment='Szeyearosc geograficzna centroidu',
		SITES.CENTER_LON as CENTER_LON comment='Dlugosc geograficzna centroidu',
		SITES.SCORE_TIER as SCORE_TIER with synonyms=('priorytet','klasa','tier','ranking') comment='Tier lokalizacji HIGH/MEDIUM/LOW',
		SITES.LANDUSE_TYPES as LANDUSE_TYPES with synonyms=('przeznaczenie terenu','zagospodarowanie') comment='Typey zagospodarowania terenu',
		SITES.EXCLUDED as EXCLUDED comment='Czy lokalizacja wykluczona (ochrona przyrody)'
	)
	metrics (
		SITES.AVG_TOTAL_SCORE as AVG(SITES.TOTAL_SCORE) with synonyms=('sredni result','srednia oprice') comment='Sredni result lokalizacji',
		SITES.TOP_TIER_COUNT as SUM(CASE WHEN SITES.SCORE_TIER = 'HIGH' THEN 1 ELSE 0 END) with synonyms=('najlepsze lokalizacje','top lokalizacje') comment='Count lokalizacji HIGH',
		SITES.AVAILABLE_SITES as SUM(CASE WHEN SITES.EXCLUDED = FALSE THEN 1 ELSE 0 END) comment='Lokalizacje niewykluczone'
	)
	comment='UC9 — Planowanie lokalizacji stacji EV, scoring H3, Geoportal/GUGiK. Wlasciciel: VP C&P/eMobility.';"


-- ====== SV_UC10_SUPPLY (ORLEN_ENGLISH_DEMO.RFP) ======

"create or replace semantic view SV_UC10_SUPPLY
	tables (
		DISRUPTIONS as ORLEN_ENGLISH_DEMO.RFP.UC10_SUPPLY_DISRUPTIONS primary key (EVENT_NAME,EVENT_DATE) with synonyms=('zaklocenia','disruptions','ryzyko dostaw','supply risk') comment='Zdarzenia zaklocen lancucha dostaw ORLEN',
		ROUTES as ORLEN_ENGLISH_DEMO.RFP.UC10_SHIPPING_ROUTES primary key (ROUTE_NAME) with synonyms=('trasy','shipping','transport morski','routes') comment='Trasy transportu morskiego z oprice ryzyka'
	)
	facts (
		DISRUPTIONS.SUPPLY_IMPACT_KBPD as SUPPLY_IMPACT_KBPD comment='Dostawy zagrozone [kb/d]',
		DISRUPTIONS.DURATION_DAYS as DURATION_DAYS comment='Czas trwania zaklocenia [dni]',
		ROUTES.TRANSIT_DAYS as TRANSIT_DAYS comment='Czas tranzytu [dni]',
		ROUTES.ANNUAL_VOLUME_KBPD as ANNUAL_VOLUME_KBPD comment='Annual volume trasy [kb/d]'
	)
	dimensions (
		DISRUPTIONS.EVENT_DATE as EVENT_DATE with synonyms=('date','kiedy','date zdarzenia') comment='Date zaklocenia',
		DISRUPTIONS.EVENT_NAME as EVENT_NAME with synonyms=('zdarzenie','nazwa zdarzenia') comment='Name zdarzenia',
		DISRUPTIONS.AFFECTED_REGION as AFFECTED_REGION with synonyms=('region','area','lokalizacja') comment='Region dotkniety',
		DISRUPTIONS.COMMODITY as COMMODITY with synonyms=('surowiec','oil','gas') comment='Raw material',
		DISRUPTIONS.SEVERITY as SEVERITY with synonyms=('waznosc','priorytet') comment='Waznosc (CRITICAL/HIGH/MEDIUM/LOW)',
		DISRUPTIONS.STATUS as STATUS comment='Status zdarzenia',
		ROUTES.ROUTE_NAME as ROUTE_NAME with synonyms=('trasa','szlak') comment='Name trasy transportowej',
		ROUTES.ORIGIN_COUNTRY as ORIGIN_COUNTRY comment='Country poczatkowy',
		ROUTES.DESTINATION_PORT as DESTINATION_PORT comment='Port docelowy',
		ROUTES.RISK_LEVEL as RISK_LEVEL comment='Poziom ryzyka trasy',
		ROUTES.CHOKEPOINT as CHOKEPOINT with synonyms=('waskie gardlo','ciesnina ormuz','suez') comment='Punkt krytyczny trasy'
	)
	metrics (
		DISRUPTIONS.TOTAL_SUPPLY_RISK as SUM(DISRUPTIONS.SUPPLY_IMPACT_KBPD) with synonyms=('laczne ryzyko dostaw') comment='Laczne dostawy zagrozone [kb/d]',
		DISRUPTIONS.CRITICAL_EVENTS as SUM(CASE WHEN DISRUPTIONS.SEVERITY = 'CRITICAL' THEN 1 ELSE 0 END) comment='Count zdarzen krytycznych',
		ROUTES.TOTAL_ROUTE_VOLUME as SUM(ROUTES.ANNUAL_VOLUME_KBPD) comment='Laczny volume tras [kb/d]'
	)
	comment='UC10 — Odpornosc lancucha dostaw ORLEN. Zaklocenia i trasy transportowe.';"


-- ====== SV_UC11_NIS2 (ORLEN_ENGLISH_DEMO.RFP) ======

"create or replace semantic view SV_UC11_NIS2
	tables (
		LOGINS as SNOWFLAKE.ACCOUNT_USAGE.LOGIN_HISTORY primary key (EVENT_ID) with synonyms=('logowania','historia logowania','login history','authentication') comment='Login History - NIS2 Authentication Events'
	)
	facts (
		LOGINS.ERROR_CODE as ERROR_CODE comment='Login error code (null if successful)'
	)
	dimensions (
		LOGINS.EVENT_ID as EVENT_ID comment='Unikalny identyfikator zdarzenia logowania',
		LOGINS.EVENT_TIMESTAMP as EVENT_TIMESTAMP with synonyms=('date','czas','kiedy','timestamp') comment='Czas zdarzenia logowania',
		LOGINS.EVENT_TYPE as EVENT_TYPE comment='Type zdarzenia (LOGIN)',
		LOGINS.USER_NAME as USER_NAME with synonyms=('user','kto','user','login') comment='Snowflake username',
		LOGINS.CLIENT_IP as CLIENT_IP with synonyms=('IP','adres IP') comment='Adres IP klienta',
		LOGINS.REPORTED_CLIENT_TYPE as REPORTED_CLIENT_TYPE with synonyms=('klient','aplikacja','client') comment='Type klienta (SNOWFLAKE_UI, JDBC, ODBC, PYTHON)',
		LOGINS.REPORTED_CLIENT_VERSION as REPORTED_CLIENT_VERSION comment='Wersja klienta',
		LOGINS.FIRST_AUTHENTICATION_FACTOR as FIRST_AUTHENTICATION_FACTOR with synonyms=('metoda uwierzytelniania','password','password','OAUTH') comment='Pierwszy czynnik uwierzytelniania (PASSWORD, OAUTH, KEYPAIR)',
		LOGINS.SECOND_AUTHENTICATION_FACTOR as SECOND_AUTHENTICATION_FACTOR with synonyms=('MFA','2FA','two-component') comment='Second factor (MFA): TOTP, PUSH, DUO - null if no MFA',
		LOGINS.IS_SUCCESS as IS_SUCCESS with synonyms=('sukces','udata','nieudata','failed') comment='YES=sukces, NO=nieudata logowanie',
		LOGINS.ERROR_MESSAGE as ERROR_MESSAGE comment='Error message (null on success)',
		LOGINS.CONNECTION as CONNECTION comment='Connection name'
	)
	metrics (
		LOGINS.TOTAL_ATTEMPTS as COUNT(LOGINS.EVENT_ID) with synonyms=('login attempts','how many logins') comment='Total number of login attempts',
		LOGINS.FAILED_LOGINS as COUNT_IF(LOGINS.IS_SUCCESS = 'NO') with synonyms=('nieudata logowania','login errors','failed logins') comment='Number of failed login attempts',
		LOGINS.SUCCESSFUL_LOGINS as COUNT_IF(LOGINS.IS_SUCCESS = 'YES') with synonyms=('udata logowania','successful logins') comment='Number of successful logins',
		LOGINS.MFA_LOGINS as COUNT_IF(LOGINS.SECOND_AUTHENTICATION_FACTOR IS NOT NULL) with synonyms=('logowania z MFA','MFA logins') comment='Number of MFA logins (second factor)',
		LOGINS.UNIQUE_USERS as COUNT(DISTINCT LOGINS.USER_NAME) with synonyms=('how many users','unique users') comment='Number of unique users'
	)
	comment='UC11 - NIS2 Cybersecurity Compliance. Login history, MFA analysis, failed authentications. Source: SNOWFLAKE.ACCOUNT_USAGE.LOGIN_HISTORY.';"


-- ====== SV_UC12_CSIRE (ORLEN_ENGLISH_DEMO.RFP) ======

"create or replace semantic view SV_UC12_CSIRE
	tables (
		KPI as ORLEN_ENGLISH_DEMO.CSIRE.KPI_DAILY primary key (KPI_ID) with synonyms=('KPI CSIRE','wskazniki rynku energii','kompletnosc','terminowosc','poprawnosc') comment='Dzienne wartosci KPI CSIRE: kompletnosc, terminowosc, poprawnosc'
	)
	facts (
		KPI.NUMERATOR as NUMERATOR comment='Meter KPI',
		KPI.DENOMINATOR as DENOMINATOR comment='Mianownik KPI',
		KPI.KPI_VALUE as KPI_VALUE comment='Wartosc KPI [%]',
		KPI.TARGET_VALUE as TARGET_VALUE comment='Wartosc docelowa URE [%]'
	)
	dimensions (
		KPI.KPI_ID as KPI_ID comment='Identyfikator KPI',
		KPI.CALC_DATE as CALC_DATE with synonyms=('date','day','date obliczenia') comment='Date obliczenia KPI',
		KPI.PROCESS_CODE as PROCESS_CODE with synonyms=('proces','kod CSIRE process') comment='Code CSIRE process',
		KPI.PERIOD_TYPE as PERIOD_TYPE comment='Type periodu (DAILY/MONTHLY)',
		KPI.KPI_TYPE as KPI_TYPE with synonyms=('typ KPI','kompletnosc','terminowosc','poprawnosc','completeness','timeliness','correctness') comment='Type KPI: COMPLETENESS/TIMELINESS/CORRECTNESS',
		KPI.IS_COMPLIANT as IS_COMPLIANT with synonyms=('zgodnosc','zgodny','compliant') comment='Czy KPI spelnia cel URE',
		KPI.OSD_CODE as OSD_CODE with synonyms=('OSD','operator','ENEA','TAURON','PGE','dystrybutor') comment='Code operatora OSD'
	)
	metrics (
		KPI.AVG_KPI_VALUE as AVG(KPI.KPI_VALUE) with synonyms=('srednia KPI','sredni poziom') comment='Srednia wartosc KPI [%]',
		KPI.COMPLIANCE_RATE as SUM(CASE WHEN KPI.IS_COMPLIANT THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0) with synonyms=('wskaznik zgodnosci','compliance rate','% zgodnosci') comment='Wskaznik zgodnosci z celem URE [%]',
		KPI.TOTAL_RECORDS as COUNT(*) comment='Count rekordow KPI',
		KPI.BREACH_COUNT as SUM(CASE WHEN NOT KPI.IS_COMPLIANT THEN 1 ELSE 0 END) with synonyms=('naruszenia','breach','niezgodnosc') comment='Count naruszen progu URE'
	)
	comment='UC12 — Monitor CSIRE, energy market KPIs (kompletnosc/terminowosc/poprawnosc). OSD: ENEA/TAURON/PGE.';"


-- ====== SV_UC13_FINOPS (ORLEN_ENGLISH_DEMO.RFP) ======

"create or replace semantic view SV_UC13_FINOPS
	tables (
		WH as SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY primary key (WAREHOUSE_ID,START_TIME) with synonyms=('warehouse metering','credits warehouse','warehouse credits','zuzycie compute') comment='History zuzycia kredytow per warehouse — granularnosc godzinowa',
		DAILY as SNOWFLAKE.ACCOUNT_USAGE.METERING_DAILY_HISTORY primary key (SERVICE_TYPE,USAGE_DATE) with synonyms=('dayne zuzycie','daily metering','costs dayne','daily costs') comment='Dzienne zuzycie kredytow per typ uslugi (compute, cloud services, serverless)'
	)
	facts (
		WH.CREDITS_USED as CREDITS_USED comment='Credits zuzyte lacznie (compute + cloud services) per warehouse/godzine',
		WH.CREDITS_USED_COMPUTE as CREDITS_USED_COMPUTE comment='Credits zuzyte na compute per warehouse/godzine',
		WH.CREDITS_USED_CLOUD_SERVICES as CREDITS_USED_CLOUD_SERVICES comment='Credits zuzyte na cloud services per warehouse/godzine',
		DAILY.CREDITS_BILLED as CREDITS_BILLED comment='Credits rozliczone (po adjustmencie cloud services) per day/usluge'
	)
	dimensions (
		WH.START_TIME as START_TIME with synonyms=('czas','date','od kiedy','start') comment='Poczatek okna pomiarowego (godzinowego)',
		WH.END_TIME as END_TIME comment='Koniec okna pomiarowego (godzinowego)',
		WH.WAREHOUSE_NAME as WAREHOUSE_NAME with synonyms=('warehouse','hurtownia','WH','nazwa warehouse') comment='Name warehouse',
		WH.WAREHOUSE_ID as WAREHOUSE_ID comment='ID warehouse',
		DAILY.SERVICE_TYPE as SERVICE_TYPE with synonyms=('typ uslugi','usluga','service') comment='Type uslugi: WAREHOUSE_METERING, AUTO_CLUSTERING, MATERIALIZED_VIEW, PIPE, QUERY_ACCELERATION, REPLICATION, SEARCH_OPTIMIZATION, SERVERLESS_TASK, SNOWPIPE_STREAMING',
		DAILY.USAGE_DATE as USAGE_DATE with synonyms=('day','date zuzycia','kiedy') comment='Date zuzycia (day)'
	)
	metrics (
		WH.TOTAL_CREDITS as SUM(WH.CREDITS_USED) with synonyms=('laczne credits','total credits','total kredytow') comment='Total wszystkich kredytow zuzytych',
		WH.TOTAL_COMPUTE as SUM(WH.CREDITS_USED_COMPUTE) with synonyms=('laczny compute','total compute') comment='Total kredytow compute',
		WH.TOTAL_CLOUD_SERVICES as SUM(WH.CREDITS_USED_CLOUD_SERVICES) with synonyms=('laczne cloud services') comment='Total kredytow cloud services',
		WH.METERING_HOURS as COUNT(DISTINCT WH.START_TIME) with synonyms=('godziny pomiaru') comment='Count unikalnych godzin urementch',
		DAILY.TOTAL_BILLED as SUM(DAILY.CREDITS_BILLED) with synonyms=('laczne rozliczone','total billed') comment='Total kredytow rozliczonych'
	)
	comment='UC13 — FinOps Credit Consumption Analytics. Zuzycie kredytow per warehouse (godzinowe) i per usluga (dayne). ALERT: FINOPS_COST_SPIKE_ALERT (daily 08:00 CET, >10 credits/24h threshold). Zrodlo: SNOWFLAKE.ACCOUNT_USAGE.';"


-- ====== EV_CHARGING_INFRASTRUCTURE (BI.SEMANTICS) ======

"create or replace semantic view EV_CHARGING_INFRASTRUCTURE
	tables (
		ORLEN_ENGLISH_DEMO.EV.EV_CHARGING_STATIONS primary key (OSM_ID) comment='All known EV charging stations in Poland with operator and technical details'
	)
	facts (
		EV_CHARGING_STATIONS.CAPACITY as CAPACITY with synonyms=('charging points','connectors') comment='Number of charging connectors/points at the station',
		EV_CHARGING_STATIONS.MAX_POWER_KW as MAX_POWER_KW with synonyms=('power','charging speed') comment='Maximum charging power output in kilowatts',
		EV_CHARGING_STATIONS.SOCKET_TYPE2 as SOCKET_TYPE2 comment='Number of Typee 2 (Mennekes) AC charging sockets',
		EV_CHARGING_STATIONS.SOCKET_TYPE2_COMBO as SOCKET_TYPE2_COMBO comment='Number of CCS/Typee 2 Combo DC fast charging sockets',
		EV_CHARGING_STATIONS.SOCKET_CHADEMO as SOCKET_CHADEMO comment='Number of CHAdeMO DC fast charging sockets',
		EV_CHARGING_STATIONS.SOCKET_TESLA_SC as SOCKET_TESLA_SC comment='Number of Tesla Supercharger DC sockets'
	)
	dimensions (
		EV_CHARGING_STATIONS.OSM_ID as OSM_ID comment='OpenStreetMap node identifier for the charging station',
		EV_CHARGING_STATIONS.OPERATOR as OPERATOR with synonyms=('company','provider') comment='Charging station operator name (e.g. GreenWay, Orlen)',
		EV_CHARGING_STATIONS.BRAND as BRAND comment='Commercial brand name of the charging network',
		EV_CHARGING_STATIONS.NETWORK as NETWORK comment='Charging network affiliation',
		EV_CHARGING_STATIONS.ADDR_CITY as ADDR_CITY with synonyms=('city','miasto') comment='City where the EV station is located',
		EV_CHARGING_STATIONS.ADDR_STREET as ADDR_STREET comment='Street address of the EV station',
		EV_CHARGING_STATIONS.VOIVODSHIP as VOIVODSHIP with synonyms=('province','region','wojewodztwo') comment='Polish voivodeship (province) where the station is located',
		EV_CHARGING_STATIONS.ACCESS as ACCESS comment='Access type (public, private, customers)',
		EV_CHARGING_STATIONS.NAME as NAME comment='Station name or designation',
		EV_CHARGING_STATIONS.FEE as FEE comment='Whether charging requires payment',
		EV_CHARGING_STATIONS.LAT as LAT comment='WGS84 latitude coordinate',
		EV_CHARGING_STATIONS.LON as LON comment='WGS84 longitude coordinate'
	)
	metrics (
		EV_CHARGING_STATIONS.TOTAL_STATIONS as COUNT(OSM_ID) comment='Total number of EV charging stations',
		EV_CHARGING_STATIONS.TOTAL_CHARGING_POINTS as SUM(CAPACITY) comment='Total charging connectors across all stations',
		EV_CHARGING_STATIONS.AVG_MAX_POWER_KW as AVG(MAX_POWER_KW) comment='Average maximum charging power in kW',
		EV_CHARGING_STATIONS.COUNT_FAST_CHARGERS as COUNT_IF(MAX_POWER_KW >= 50) comment='Number of stations with fast charging (50kW+)'
	)
	comment='Existing EV charging station network across Poland from OpenStreetMap date. Contains station locations, operators, charging capacity, power output, and connector types. Used to analyze current market coverage and identify competitive gaps for ORLEN Strategy 2035 EV deployment.
'
	with extension (CA='{""tables"":[{""name"":""EV_CHARGING_STATIONS"",""dimensions"":[{""name"":""OSM_ID""},{""name"":""OPERATOR""},{""name"":""BRAND""},{""name"":""NETWORK""},{""name"":""ADDR_CITY""},{""name"":""ADDR_STREET""},{""name"":""VOIVODSHIP""},{""name"":""ACCESS""},{""name"":""NAME""},{""name"":""FEE""},{""name"":""LAT""},{""name"":""LON""}],""facts"":[{""name"":""CAPACITY""},{""name"":""MAX_POWER_KW""},{""name"":""SOCKET_TYPE2""},{""name"":""SOCKET_TYPE2_COMBO""},{""name"":""SOCKET_CHADEMO""},{""name"":""SOCKET_TESLA_SC""}],""metrics"":[{""name"":""TOTAL_STATIONS""},{""name"":""TOTAL_CHARGING_POINTS""},{""name"":""AVG_MAX_POWER_KW""},{""name"":""COUNT_FAST_CHARGERS""}]}]}');"


-- ====== EV_SITE_SCORING (BI.SEMANTICS) ======

"create or replace semantic view EV_SITE_SCORING
	tables (
		ORLEN_ENGLISH_DEMO.EV_SITE_FINDER.H3_SCORED primary key (H3_INDEX) comment='H3 hex scored candidate sites for EV charging station placement'
	)
	facts (
		H3_SCORED.TOTAL_SCORE as TOTAL_SCORE with synonyms=('overall score','site score','suitability score') comment='Composite site suitability score (0-90) summing all sub-scores',
		H3_SCORED.DEMAND_SCORE as DEMAND_SCORE comment='Demand sub-score (0-30) based on POI density and parking capacity',
		H3_SCORED.GRID_SCORE as GRID_SCORE comment='Grid infrastructure sub-score (0-25) based on proximity to electrical substations',
		H3_SCORED.COMPETITION_SCORE as COMPETITION_SCORE comment='Competition sub-score (0-20) inversely related to nearby existing EV stations',
		H3_SCORED.ZONING_SCORE as ZONING_SCORE comment='Zoning sub-score (0-15) based on land use compatibility',
		H3_SCORED.POI_COUNT as POI_COUNT comment='Total Points of Interest within the hexagon area',
		H3_SCORED.HIGH_DWELL_POI_COUNT as HIGH_DWELL_POI_COUNT comment='High-dwell-time POIs (restaurants, shopping, offices) in the hex',
		H3_SCORED.PARKING_COUNT as PARKING_COUNT comment='Number of parking facilities in the hexagon area',
		H3_SCORED.TOTAL_PARKING_CAPACITY as TOTAL_PARKING_CAPACITY comment='Aggregate parking spaces across all facilities in the hex',
		H3_SCORED.DIST_TO_NEAREST_EV_M as DIST_TO_NEAREST_EV_M comment='Distance in meters to the nearest existing EV charging station',
		H3_SCORED.EV_STATIONS_WITHIN_2KM as EV_STATIONS_WITHIN_2KM comment='Count of existing EV stations within 2 km radius',
		H3_SCORED.DIST_TO_MAJOR_SUBSTATION_M as DIST_TO_MAJOR_SUBSTATION_M comment='Distance in meters to the nearest major (110kV+) electrical substation',
		H3_SCORED.DIST_TO_ANY_SUBSTATION_M as DIST_TO_ANY_SUBSTATION_M comment='Distance in meters to the nearest electrical substation of any type'
	)
	dimensions (
		H3_SCORED.H3_INDEX as H3_INDEX with synonyms=('hex','hexagon','grid cell','location id') comment='H3 resolution-8 hexagonal grid index uniquely identifying each candidate site area',
		H3_SCORED.SCORE_TIER as SCORE_TIER with synonyms=('priority','tier','ranking') comment='Categorical site priority (HIGH, MEDIUM, LOW) for quick filtering',
		H3_SCORED.LANDUSE_TYPES as LANDUSE_TYPES comment='Comma-separated land use types (commercial, industrial, residential) present in the hex',
		H3_SCORED.EXCLUDED as EXCLUDED with synonyms=('is excluded','blocked') comment='Whether the site is excluded due to conservation water or forest area overlap',
		H3_SCORED.IN_CONSERVATION_AREA as IN_CONSERVATION_AREA comment='True if the hex overlaps a nature conservation area',
		H3_SCORED.IN_WATER_AREA as IN_WATER_AREA comment='True if the hex overlaps a water body',
		H3_SCORED.IN_FOREST_AREA as IN_FOREST_AREA comment='True if the hex overlaps a protected forest area',
		H3_SCORED.CENTER_LAT as CENTER_LAT comment='Latitude of the hexagon centroid',
		H3_SCORED.CENTER_LON as CENTER_LON comment='Longitude of the hexagon centroid'
	)
	metrics (
		H3_SCORED.AVG_TOTAL_SCORE as AVG(TOTAL_SCORE) comment='Average total site suitability score across hexagons',
		H3_SCORED.COUNT_HIGH_TIER_SITES as COUNT_IF(SCORE_TIER = 'HIGH') comment='Number of HIGH-tier candidate sites',
		H3_SCORED.COUNT_VIABLE_SITES as COUNT_IF(EXCLUDED = FALSE) comment='Number of non-excluded candidate sites',
		H3_SCORED.AVG_DEMAND_SCORE as AVG(DEMAND_SCORE) comment='Average demand sub-score across candidate sites',
		H3_SCORED.AVG_GRID_SCORE as AVG(GRID_SCORE) comment='Average grid infrastructure sub-score',
		H3_SCORED.AVG_COMPETITION_SCORE as AVG(COMPETITION_SCORE) comment='Average competition sub-score'
	)
	comment='Multi-factor scoring model for optimal EV charging station placement. Each row represents an H3 resolution-8 hexagonal area in Zachodniopomorskie voivodeship. Scores combine demand (0-30), grid infrastructure (0-25), competition (0-20), and zoning (0-15) sub-scores into a total score (0-90). Areas overlapping conservation, water, or forest zones are excluded. Supports ORLEN Strategy 2035 goal of deploying 10,000+ EV charging points across Poland.
'
	with extension (CA='{""tables"":[{""name"":""H3_SCORED"",""dimensions"":[{""name"":""H3_INDEX""},{""name"":""SCORE_TIER""},{""name"":""LANDUSE_TYPES""},{""name"":""EXCLUDED""},{""name"":""IN_CONSERVATION_AREA""},{""name"":""IN_WATER_AREA""},{""name"":""IN_FOREST_AREA""},{""name"":""CENTER_LAT""},{""name"":""CENTER_LON""}],""facts"":[{""name"":""TOTAL_SCORE""},{""name"":""DEMAND_SCORE""},{""name"":""GRID_SCORE""},{""name"":""COMPETITION_SCORE""},{""name"":""ZONING_SCORE""},{""name"":""POI_COUNT""},{""name"":""HIGH_DWELL_POI_COUNT""},{""name"":""PARKING_COUNT""},{""name"":""TOTAL_PARKING_CAPACITY""},{""name"":""DIST_TO_NEAREST_EV_M""},{""name"":""EV_STATIONS_WITHIN_2KM""},{""name"":""DIST_TO_MAJOR_SUBSTATION_M""},{""name"":""DIST_TO_ANY_SUBSTATION_M""}],""metrics"":[{""name"":""AVG_TOTAL_SCORE""},{""name"":""COUNT_HIGH_TIER_SITES""},{""name"":""COUNT_VIABLE_SITES""},{""name"":""AVG_DEMAND_SCORE""},{""name"":""AVG_GRID_SCORE""},{""name"":""AVG_COMPETITION_SCORE""}]}]}');"


-- ====== ORLEN_STATION_NETWORK (BI.SEMANTICS) ======

"create or replace semantic view ORLEN_STATION_NETWORK
	tables (
		ORLEN_ENGLISH_DEMO.DEV.ORLEN_STATIONS primary key (OSM_ID) comment='ORLEN Group fuel stations with brand, fuel types, and location details'
	)
	dimensions (
		ORLEN_STATIONS.OSM_ID as OSM_ID comment='OpenStreetMap element identifier',
		ORLEN_STATIONS.NAME as NAME comment='Fuel station name or designation',
		ORLEN_STATIONS.BRAND as BRAND with synonyms=('marka') comment='Commercial brand (Orlen, Star, Bliska)',
		ORLEN_STATIONS.OPERATOR as OPERATOR comment='Station operating company name',
		ORLEN_STATIONS.COUNTRY as COUNTRY comment='ISO country code (PL, CZ, DE, LT)',
		ORLEN_STATIONS.ADDR_CITY as ADDR_CITY with synonyms=('city','miasto') comment='City name',
		ORLEN_STATIONS.ADDR_STREET as ADDR_STREET comment='Street address',
		ORLEN_STATIONS.FUEL_DIESEL as FUEL_DIESEL comment='Whether diesel fuel is available',
		ORLEN_STATIONS.FUEL_OCTANE_95 as FUEL_OCTANE_95 comment='Whether 95-octane petrol is available',
		ORLEN_STATIONS.FUEL_OCTANE_98 as FUEL_OCTANE_98 comment='Whether 98-octane petrol is available',
		ORLEN_STATIONS.FUEL_LPG as FUEL_LPG comment='Whether LPG autogas is available',
		ORLEN_STATIONS.LATITUDE as LATITUDE comment='WGS84 latitude coordinate',
		ORLEN_STATIONS.LONGITUDE as LONGITUDE comment='WGS84 longitude coordinate'
	)
	metrics (
		ORLEN_STATIONS.TOTAL_STATIONS as COUNT(OSM_ID) comment='Total number of ORLEN Group fuel stations',
		ORLEN_STATIONS.STATIONS_WITH_DIESEL as COUNT_IF(FUEL_DIESEL = TRUE) comment='Number of stations offering diesel',
		ORLEN_STATIONS.STATIONS_WITH_LPG as COUNT_IF(FUEL_LPG = TRUE) comment='Number of stations offering LPG',
		ORLEN_STATIONS.STATIONS_IN_POLAND as COUNT_IF(COUNTRY = 'PL') comment='Number of stations in Poland'
	)
	comment='ORLEN Group fuel station network across Central Europe from OpenStreetMap date. Includes Orlen, Star, and Bliska branded stations with fuel type availability. Key asset base for ORLEN Strategy 2035 EV charger co-location analysis and network expansion planning.
'
	with extension (CA='{""tables"":[{""name"":""ORLEN_STATIONS"",""dimensions"":[{""name"":""OSM_ID""},{""name"":""NAME""},{""name"":""BRAND""},{""name"":""OPERATOR""},{""name"":""COUNTRY""},{""name"":""ADDR_CITY""},{""name"":""ADDR_STREET""},{""name"":""FUEL_DIESEL""},{""name"":""FUEL_OCTANE_95""},{""name"":""FUEL_OCTANE_98""},{""name"":""FUEL_LPG""},{""name"":""LATITUDE""},{""name"":""LONGITUDE""}],""metrics"":[{""name"":""TOTAL_STATIONS""},{""name"":""STATIONS_WITH_DIESEL""},{""name"":""STATIONS_WITH_LPG""},{""name"":""STATIONS_IN_POLAND""}]}]}');"


-- ====== ROAD_TRAFFIC_ANALYSIS (BI.SEMANTICS) ======

"create or replace semantic view ROAD_TRAFFIC_ANALYSIS
	tables (
		ORLEN_ENGLISH_DEMO.GPR_TRAFFIC.GPR_SEGMENTS primary key (NR2020) comment='National road segments with traffic volume measurements from GPR 2020/21'
	)
	facts (
		GPR_SEGMENTS.SDRR as SDRR with synonyms=('traffic volume','daily traffic','AADT') comment='Average Annual Daily Traffic (AADT) in vehicles per day',
		GPR_SEGMENTS.LENGTH_KM as LENGTH_KM comment='Segment length in kilometers',
		GPR_SEGMENTS.PIK_START as PIK_START comment='Chainage start (km)',
		GPR_SEGMENTS.PIK_END as PIK_END comment='Chainage end (km)'
	)
	dimensions (
		GPR_SEGMENTS.NR2020 as NR2020 with synonyms=('segment id','segment number') comment='GPR 2020/21 segment number',
		GPR_SEGMENTS.NRDROGI as NRDROGI with synonyms=('road number','numer drogi') comment='National road number (e.g. A1, S7, 12)',
		GPR_SEGMENTS.NR_E as NR_E comment='European route number (e.g. E75)',
		GPR_SEGMENTS.SECTION_NAME as SECTION_NAME with synonyms=('road section','odcinek') comment='Section description (start - end locality)',
		GPR_SEGMENTS.POINT_TYPE as POINT_TYPE comment='Measurement point type (FV=Full Video, etc.)',
		GPR_SEGMENTS.LOCALITY as LOCALITY with synonyms=('miejscowosc','town') comment='Nearest town/locality of measurement point',
		GPR_SEGMENTS.BRANCH_NAME as BRANCH_NAME with synonyms=('oddzial') comment='GDDKiA regional branch name',
		GPR_SEGMENTS.NR_WOJ as NR_WOJ comment='Voivodship number',
		GPR_SEGMENTS.POINT_LAT as POINT_LAT comment='Measurement point latitude',
		GPR_SEGMENTS.POINT_LON as POINT_LON comment='Measurement point longitude'
	)
	metrics (
		GPR_SEGMENTS.AVG_DAILY_TRAFFIC as AVG(SDRR) comment='Average AADT across all segments',
		GPR_SEGMENTS.MAX_DAILY_TRAFFIC as MAX(SDRR) comment='Maximum AADT observed on any segment',
		GPR_SEGMENTS.TOTAL_ROAD_LENGTH_KM as SUM(LENGTH_KM) comment='Total road network length in kilometers',
		GPR_SEGMENTS.HIGH_TRAFFIC_SEGMENTS as COUNT_IF(SDRR > 20000) comment='Number of segments with AADT above 20000 vehicles per day'
	)
	comment='Road traffic volume date from GDDKiA General Traffic Measurement (GPR 2020/21). Contains AADT (average annual daily traffic) for national road segments across Poland. High-traffic corridors indicate strong EV charging demand for ORLEN Strategy 2035 site selection.
'
	with extension (CA='{""tables"":[{""name"":""GPR_SEGMENTS"",""dimensions"":[{""name"":""NR2020""},{""name"":""NRDROGI""},{""name"":""NR_E""},{""name"":""SECTION_NAME""},{""name"":""POINT_TYPE""},{""name"":""LOCALITY""},{""name"":""BRANCH_NAME""},{""name"":""NR_WOJ""},{""name"":""POINT_LAT""},{""name"":""POINT_LON""}],""facts"":[{""name"":""SDRR""},{""name"":""LENGTH_KM""},{""name"":""PIK_START""},{""name"":""PIK_END""}],""metrics"":[{""name"":""AVG_DAILY_TRAFFIC""},{""name"":""MAX_DAILY_TRAFFIC""},{""name"":""TOTAL_ROAD_LENGTH_KM""},{""name"":""HIGH_TRAFFIC_SEGMENTS""}]}]}');"
