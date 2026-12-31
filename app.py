# Afghanistan Economy — Guided Real-World Data & Decision Dashboard
# 10-Year Real Data (FY2017-FY2026) | 10+ Global Institutions | Live WB API | 2027-2028 Forecast
# Run: streamlit run app.py

from datetime import datetime
import altair as alt
import numpy as np
import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="Afghanistan Economy — Guided Dashboard", page_icon="🇦🇫", layout="wide", initial_sidebar_state="expanded")

st.html("""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
html,body,[class*="css"]{font-family:'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}
.block-container{padding-top:1.3rem;padding-bottom:2.4rem;max-width:1280px}
.hero{background:linear-gradient(130deg,#072721 0%,#114c3c 55%,#1d7359 100%);color:#fff;border-radius:18px;padding:20px 26px;margin-bottom:14px;box-shadow:0 8px 24px rgba(7,39,33,.14)}
.hero-top{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px}
.pill{background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.25);color:#e9f7f1;padding:3px 11px;border-radius:999px;font-size:.76rem;font-weight:600}
.hero h1{color:#fff;margin:0;font-size:1.72rem;font-weight:700;line-height:1.22}
.hero p{margin:6px 0 0;color:#dff2e9;font-size:.96rem;line-height:1.45}
.step-hdr{background:linear-gradient(90deg,#f3f9f6 0%,#fbfdfc 100%);border:1px solid #d5e6de;border-left:5px solid #1d7359;border-radius:12px;padding:13px 18px;margin:8px 0 10px}
.kicker{font-size:.75rem;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:#1d7359;margin-bottom:2px}
.step-hdr h3{margin:0;color:#0b2f28;font-size:1.15rem;font-weight:700}
.step-hdr p{margin:4px 0 0;color:#355049;font-size:.92rem}
.role-tip{background:#fffaf0;border:1px solid #f0d7a7;border-left:4px solid #d9822b;border-radius:10px;padding:10px 14px;margin-bottom:15px;font-size:.9rem;color:#4f340e}
[data-testid="stMetric"]{border:1px solid rgba(130,168,154,.34);border-radius:14px;padding:12px 15px;background:rgba(255,255,255,.04)}
[data-testid="stMetricValue"]{color:#147a5b;font-weight:700}
</style>""")

# ---------------------------------------------------------------------------
# 1. VERIFIED REAL-WORLD SOURCES, CALCULATION VIDEOS & DATASETS (DEC 2026)
# ---------------------------------------------------------------------------
SOURCES = {
    "WB_ADU": ("World Bank ADU (Nov 2026)", "https://thedocs.worldbank.org/en/doc/f2bc573d321cea645142da37660c6d78-0280012026/original/Fall-ADU-November-2026-Full-Final.pdf"),
    "WB_SPRING": ("World Bank Spring ADU (May 2026)", "https://thedocs.worldbank.org/en/doc/e8eeba3d8d46fccafe273e30dff8f595-0310012026/original/Spring-ADU-May-26-2026-Final.pdf"),
    "WB_FALL24": ("World Bank Fall ADU (2024)", "https://thedocs.worldbank.org/en/doc/408313209749d0a632c03c3f87674ce2-0310012025/original/Afghanistan-Development-Update-Fall-2024.pdf"),
    "WB_MON": ("World Bank Economic Monitor (Sep 2026)", "https://thedocs.worldbank.org/en/doc/9ea018094cdbacd22a0e583eb16c2e48-0310012026/original/Afghanistan-Economic-Monitor-September-2026.pdf"),
    "ADB": ("Asian Development Bank ADO (Dec 2026)", "https://www.adb.org/where-we-work/afghanistan/economy"),
    "UNDP": ("UNDP Socioeconomic Review (May 2026)", "https://www.undp.org/afghanistan/press-releases/record-population-returns-drought-and-aid-cuts-push-afghanistan-further-crisis-new-undp-report"),
    "IPC": ("IPC Acute Food Insecurity (Sep/Oct 2026)", "https://www.ipcinfo.org/ipc-country-analysis/details-map/en/c/1165462/"),
    "WFP": ("WFP Emergency & VAM (Dec 2026)", "https://www.wfp.org/emergencies/afghanistan"),
    "OCHA": ("UN OCHA HNRP 2027 (Dec 2026)", "https://reliefweb.int/report/afghanistan/afghanistan-humanitarian-needs-and-response-plan-2027-summary"),
    "UNHCR": ("UNHCR / IOM Portal (Nov 2026)", "https://data.unhcr.org/en/situations/afghanistan"),
    "FAO": ("FAO GIEWS & USDA (2026)", "https://www.fao.org/giews/countrybrief/country.jsp?code=AFG"),
    "FAO_AG": ("FAO / MAIL Agriculture Priority Program", "https://faolex.fao.org/docs/pdf/afg167994.pdf"),
    "NSIA_TE": ("NSIA GDP by Activity (via Trading Economics)", "https://tradingeconomics.com/afghanistan/gdp"),
    "NSIA": ("NSIA H1 1405 Trade (via Pajhwok, Oct 2026)", "https://pajhwok.com/2026/10/27/afghanistan-exports-598-5m-in-1st-6-months-of-the-year/"),
    "MOE": ("Ministry of Economy (via TOLOnews)", "https://www.tolonews.com/business-197421"),
    "IMF_GDP": ("IMF Back to Basics: Measuring GDP", "https://www.imf.org/en/publications/fandd/issues/series/back-to-basics/gross-domestic-product-gdp"),
    "IMF_AFG": ("IMF DSBB: Afghanistan National Accounts", "https://dsbb.imf.org/egdds/dqaf-base/country/AFG/category/NAG00"),
    "FED_INF": ("St. Louis Fed: Money & Inflation", "https://www.stlouisfed.org/education/feducation-video-series/money-and-inflation-explained"),
    "FPP_BOOK": ("Hyndman & Athanasopoulos: Damped Holt Forecasting", "https://otexts.com/fpp2/"),
}

VIDEOS = {
    "gdp_pc": ("Real GDP Per Capita & Standard of Living (MRU)", "https://www.youtube.com/watch?v=aWtoAwsStqM", "IMF_GDP",
               "Explains why dividing inflation-adjusted GDP by population measures living standards—and why rising GDP still lowers average income when population grows faster."),
    "real_nom": ("Real vs. Nominal GDP & Inflation Adjustment (St. Louis Fed)", "https://www.youtube.com/watch?v=TW_zfbbOu9k", "IMF_GDP",
                 "Shows how constant-price ('real') GDP strips out price increases so you measure actual output and buying power."),
    "inflation": ("Inflation & Purchasing Power Explained (MRU)", "https://www.youtube.com/watch?v=RYf362ZyhKs", "FED_INF",
                  "Walks through how rising prices erode flat cash wages (why 200 in flat cash drops to 186.92 real value under 7% inflation)."),
    "holt": ("Exponential Smoothing: Holt-Linear & Damped Trend (Prof. P. Jahangiry)", "https://www.youtube.com/watch?v=NOgF1k16_oM", "FPP_BOOK",
             "Explains the Level (L), Trend (T), and Damping (φ) equations used in Step 6.1 to forecast FY2027–28 from 10 years of history."),
}

TRUST_ICON = {"Stronger": "🟢", "Moderate": "🟡", "Forecast": "🟠"}
TRUST_WHY = {
    "Stronger": "Recorded transactions (customs, fiscal accounts, border counts). Can still miss informal flows.",
    "Moderate": "Survey, satellite, or model estimate. True value may differ due to data limits.",
    "Forecast": "Forward projection sensitive to weather, border closures, aid cuts, and returns.",
}

# 10-Year Real-World Macro History (FY2017 WDI + FY2018-26 WB ADU Nov 2026) & Official WB Proj (FY27-28)
MACRO_COLS = [
    "Year", "Type", "RealGDP_Growth", "GDP_pc_Growth", "RealGDP_2015USD_M", "NomGDP_USD_M",
    "Pop_M", "RealGDP_pc_USD", "CPI_Avg", "Agri_Gr", "Ind_Gr", "Serv_Gr",
    "DomRev_GDP", "Grants_GDP", "CapExp_GDP", "CurrAcct_GDP", "TradeBal_GDP", "ExRate_AFN",
]
MACRO_HISTORY = pd.DataFrame([
    (2017, "Historical",   2.6,  -0.3, 20082, 18883, 35.7, 563,   5.0,  None, None, None, None, None, None,  None,  None, None),
    (2018, "Historical",   1.2,  -1.7, 20323, 18053, 36.7, 553,   0.6,  -4.4, 11.1,  1.9, 14.0, 44.1,  9.5, -21.8, -41.9, 73.5),
    (2019, "Historical",   3.9,   0.9, 21118, 18799, 37.9, 558,   2.3,  17.5,  4.8, -1.4, 14.2, 38.8,  9.5, -18.7, -35.1, 78.2),
    (2020, "Historical",  -2.4,  -5.4, 20622, 19956, 39.1, 528,   5.6,   5.9, -4.6, -5.9, 11.3, 38.1, 10.4, -21.6, -39.1, 76.9),
    (2021, "Historical", -20.7, -22.6, 16345, 14266, 40.0, 409,   7.8,  -9.8,-12.8,-30.1, 11.1, 25.4,  4.1, -15.8, -34.8, 87.7),
    (2022, "Historical",  -6.2,  -7.6, 15325, 14502, 40.6, 378,  10.6,  -6.6, -5.7, -6.5, 15.1, 25.5,  0.8, -18.8, -42.2, 88.5),
    (2023, "Historical",   2.3,   0.1, 15673, 17476, 41.5, 378,  -7.7,   2.2,  1.8,  1.5, 15.6, 18.3,  1.3, -17.6, -44.6, 77.3),
    (2024, "Historical",   1.9,  -1.0, 15966, 17940, 42.6, 374,  -4.3,   2.6,  1.9,  0.5, 19.2, 16.1,  1.8, -28.3, -62.9, 70.3),
    (2025, "Estimate",     4.8,  -5.6, 16738, 20301, 47.3, 354,   3.6,  -5.0, 10.0, 10.3, 20.3, 13.3,  1.3, -36.1, -68.9, 67.8),
    (2026, "Estimate",     3.0,  -3.3, 17246, 23080, 50.4, 342,   7.0,   8.0,  7.0, -1.5, 19.3, 10.1,  1.3, -34.2, -64.4, 65.0),
], columns=MACRO_COLS)

WB_OFFICIAL_PROJ = pd.DataFrame([
    (2027, "WB Baseline", 3.3, 0.6, 17811, 24755, 51.8, 344, 5.0, 3.2, 4.0, 3.1, 20.3, 8.4, 1.3, -34.5, -63.4),
    (2028, "WB Baseline", 3.5, 0.8, 18429, 25792, 53.1, 347, 5.0, 3.2, 3.0, 4.1, 21.3, 7.1, 1.4, -36.2, -64.1),
], columns=MACRO_COLS[:-1])

# NSIA Constant-Price Sub-Industry GVA (Dec 2025, Total GVA = 1,031,877M AFN; Industry = 165,012M AFN)
NSIA_INDUSTRY_SUB = pd.DataFrame([
    ("Manufacturing", 92212, 55.9, 8.9, "Food/beverages, carpets/textiles, cement, soap, booming local pharma (API input imports +117% Apr–Sep 2026)."),
    ("Mining & Quarrying", 25141, 15.2, 2.4, "Coal (Pakistan exports ceased in FY26), gold, gemstones, lead & zinc ores; domestic demand offset coal loss."),
    ("Utilities (Power, Gas, Water)", 24938, 15.1, 2.4, "Hydropower = 71.7% of domestic generation; ~80% of total power imported; solar expanding."),
    ("Construction", 22721, 13.8, 2.2, "Led Industry's +7.0% FY26 rebound via returnee housing & public works (cement imports +17.2% to 3.39M t)."),
], columns=["Sub-Industry", "NSIA Real Output (AFN M)", "% of Industry", "% of Total GVA", "Real-World Drivers (NSIA & WB)"])

SERVICES_SUB = pd.DataFrame([
    ("Wholesale & Retail Trade", "Largest private service (~19% non-farm; +17.9% FY23/24)", "🔴 Pressured", "Import distribution ($16.6B) & bazaars; 60% of informal firms resell goods. Hit by rerouting costs.", "WB ADU 2024–26"),
    ("Government & Public Admin", "Public wage bill alone = 12.2% of nominal GDP (FY26)", "🟡 Cash-capped", "Security 46.3%, Education 15.6%, Governance 8.6% of on-budget spend; paid via bank accounts.", "WB ADU Nov 2026"),
    ("Transport, Storage & Comm.", "51,941M AFN constant GVA (11.1% Services / 5.0% GVA)", "🔴 Contracted", "Trucking, air cargo (+65% air exports to $183M) & telecom; hit by border closure & freight costs.", "NSIA Dec 2025 & WB"),
    ("Real Estate & Hospitality", "Part of 415,760M AFN non-transport Services", "🟡 High rents", ">6M returnees pushed urban housing rents up from late 2024, driving +7.4% non-food inflation.", "WB ADU & NSIA"),
    ("Education & Health Services", "On-budget: Edu 15.6%, Health 2.2% (heavy aid reliance)", "🔴 Contracting", "Shrank (-9.3% edu, -3.1% health FY23/24); aid cuts hit 440+ clinics (UNDP).", "WB ADU & UNDP"),
    ("Finance & Microfinance", "Small share ($3.54B bank assets; <10% adults banked)", "🟡 Microfin +50%", "Bank lending stalled (27% NPLs), while Islamic microfinance grew +50% YoY to 72k+ clients ($77M).", "WB ADU / DAB"),
], columns=["Service Sub-Sector", "Published Scale / Share", "FY26 Trend", "Real-World Evidence", "Source"])

AGRI_ITEMS_WATER = pd.DataFrame([
    ("Wheat & Cereals (Staple)", "5.15M t in 2026 (+13.4%; 4.52M t irrigated @ 3.4 t/ha). Drove ~90% of FY26 total GDP growth (+2.6 of 3.0 pp).",
     "Helmand (0.95M t = 18%), Kunduz, Farah, Takhar, Kandahar, Baghlan, Nimroz (7 surplus; 27 deficit).",
     "Helmand & Panj-Amu", "Helmand 790–1,100 | Panj-Amu 2,590–3,030", "🔴 High Risk in South/West (solar wells -3m/yr; -0.41 pp/yr drought drag)", "MAIL 1405, WB, FAO"),
    ("Horticulture: Dried & Fresh Fruits", "34% of Agri GDP (~6.7% total GDP, >2M jobs). Dried fruit $667M (2025); H1 1405 $223.5M (figs $96M, raisins $69M); Grapes 197× RCA.",
     "Kandahar, Helmand, Herat, Kabul, Parwan, Kapisa, Nangarhar, Farah, Balkh.",
     "Helmand, Kabul, Harirud", "Kabul 430–1,080 | Harirud 620–1,600", "🔴 Severe Stress (Kabul 4× overdraft; fresh exports -88% → dry/process)", "FAO/MAIL, WB, NSIA, OEC"),
    ("Medicinal Plants & Spices (Saffron)", "Highest return per kg & drop of water. H1 1405 $136.9M (NSIA); Saffron $43M (WB). Spice seeds = 323× global RCA.",
     "Herat (saffron hub), Badghis, Balkh, Samangan, Takhar, Baghlan.",
     "Harirud & Northern", "Northern 380–870 | Harirud 620–1,600", "🟡 Best Water-Smart Fit (low water, storable, air-freight viable in dry basins)", "NSIA, WB, OEC"),
    ("Livestock & Dairy (Wool/Carpets)", "15% of Agri GDP (~3.8% total GDP, ~$684M, 1.1M livelihoods). Supplies carpets (204× RCA) & new meat exports.",
     "Balkh, Kunduz, Baghlan, Ghazni, Bamyan, Ghor, Badghis & Kuchi corridors.",
     "Northern & Helmand", "Northern 380–870 | Helmand 790–1,100", "🔴 Drought-Exposed (48% land in drought 2020–25 avg vs 8% in 1990s)", "FAO/MAIL, WB, OEC"),
    ("Cotton & Industrial Crops", "Fastest FY26 export pivot: carded cotton to Central Asia jumped >4× to $94M in H1 FY26 (from $21M).",
     "Helmand, Kunduz, Baghlan, Takhar, Balkh, Nangarhar.",
     "Panj-Amu & Helmand", "Panj-Amu 2,590–3,030 | Helmand 790–1,100", "🟠 Water-Intensive (fits Panj-Amu north; risky in drying Helmand)", "WB ADU Nov 2026"),
    ("Tree Nuts (Pistachio, Almond, Pine)", "High-margin, storable export niche resilient to border closures (part of $667M dried fruit/nut exports).",
     "Pistachios: Badghis, Herat, Samangan | Pine nuts: Paktia, Khost, Nangarhar | Almonds: Samangan, Balkh, Daykundi.",
     "Harirud, Northern, Kabul", "Northern 380–870 | Kabul 430–1,080", "🟡 Resilient if Managed (deep-rooted orchards survive dry spells better)", "FAO, NSIA, WB"),
    ("Vegetables, Potatoes & Melons", "~615k t potatoes (Bamyan ~370k t), 591k t veg, 381k t watermelons, 329k t melons. Fresh veg exports fell -89% in H1 FY26.",
     "Bamyan, Nangarhar, Kandahar, Parwan, Logar, Wardak, Herat, Balkh.",
     "Kabul, Helmand, Northern", "Kabul 430–1,080 | Northern 380–870", "🔴 Dual Water + Market Shock (Koh-e Baba glaciers -28%; needs cold storage)", "WB ADU, FAO, NSIA"),
], columns=["Product / Sub-Sector", "GDP & Export Return (Real Data)", "Primary Growing Provinces", "River Basin", "Water Level (m³/person/yr)", "Water Risk Status", "Sources"])

BASIN_WATER_DF = pd.DataFrame([
    ("Panj-Amu (Northeast)", 2590, 3030, "🟢 Above 1,700 (No stress)", "Badakhshan, Takhar, Kunduz, Baghlan", "Irrigated wheat, rice, cotton, Qosh Tepa source; rapid glacier retreat"),
    ("Harirud-Murghab (West)", 620, 1600, "🟠 Stress or Scarcity", "Herat, Badghis, Ghor", "Saffron, grapes, pistachios, Salma & Pashdan dams; rapid GRACE drying"),
    ("Helmand (South & SW)", 790, 1100, "🟠 Stress or Scarcity", "Helmand, Kandahar, Farah, Nimroz, Zabul, Ghazni", "18% national wheat, grapes, cotton; worst drought GDP drag (-0.41 pp/yr)"),
    ("Kabul / Indus (East & Central)", 430, 1080, "🟠 Stress or Scarcity", "Kabul, Nangarhar, Parwan, Kapisa, Logar, Kunar", "Citrus, grapes, veg, pine nuts; Kabul aquifer 4× overdraft (-25m to -90m)"),
    ("Northern Basin", 380, 870, "🔴 Acute Scarcity (<1,000)", "Balkh, Jawzjan, Faryab, Sar-e-Pul, Samangan", "Rainfed wheat, melons, almonds, livestock; Qosh Tepa target; high hunger"),
], columns=["River Basin", "Low (m³/person/yr)", "High (m³/person/yr)", "Falkenmark Status", "Key Provinces", "Crops & Water Reality"])

ORG_FACTS = [
    ("World Bank", "Macro", "Real GDP Growth", "3.0% (FY26) → 3.3% (FY27) → 3.5% (FY28)", "FY26–28", "Moderate", "WB_ADU"),
    ("World Bank", "Macro", "Real GDP per Capita", "-3.3% (FY26), 3rd straight decline ($342 in 2015 USD)", "FY26", "Moderate", "WB_ADU"),
    ("World Bank", "Prices", "Average CPI Inflation", "7.0% (FY26), easing to 5.0% (FY27–28)", "FY26–28", "Moderate", "WB_ADU"),
    ("Asian Development Bank", "Macro", "Real GDP Growth", "1.5% (2026) → 2.2% (2027) — more cautious than WB", "2026–27", "Forecast", "ADB"),
    ("Asian Development Bank", "Prices", "Average CPI Inflation", "3.6% (2026) → 8.0% (2027) — higher 2027 price risk", "2026–27", "Forecast", "ADB"),
    ("UNDP", "Poverty", "Subsistence Insecurity", "74% nationally (~28M) & 92% of recent returnees cannot meet basic needs", "2025–26", "Moderate", "UNDP"),
    ("UNDP", "Jobs & Health", "Debt, Jobs & Clinics", ">80% households in debt; 3% formal jobs in high-return areas; 440+ clinics hit", "2025–26", "Moderate", "UNDP"),
    ("IPC", "Food", "Acute Hunger (Phase 3+)", "15.9M (32%) post-harvest → 19.2M (38%) projected Nov 2026–Apr 2027", "2026–27", "Forecast", "IPC"),
    ("IPC", "Food", "Emergency Hunger (Phase 4)", "3.4M post-harvest → 5.1M this winter (largest Emergency caseload globally)", "2026–27", "Forecast", "IPC"),
    ("WFP", "Labor & Aid", "Casual Labor & Flour", "1.97 days/wk (-14% YoY); weekly pay buys 20 kg flour (-27% YoY)", "Sep 2026", "Moderate", "WFP"),
    ("WFP", "Aid Gap", "Emergency Funding Need", "$501M needed through May 2027; 5M+ women & children need malnutrition care", "2026–27", "Stronger", "WFP"),
    ("UN OCHA", "Humanitarian", "People in Need (HNRP 2027)", "16.3M in need (7.5M extreme overlapping needs, +30% YoY); $1.6B appeal", "2027", "Forecast", "OCHA"),
    ("UNHCR / IOM", "Demographics", "Cross-Border Returns", "1.47M returned in 2026 (through Nov 28, 701k deportations); >6M since 2023–24", "2023–26", "Stronger", "UNHCR"),
    ("FAO / USDA / MAIL", "Agriculture", "Wheat & Horticulture", "5.15M t wheat (+13.4%); horticulture = 34% agri GDP; ~4.1–4.6M t cereal imports", "2026/27", "Moderate", "FAO"),
    ("NSIA / Min. Economy", "Sectors & Trade", "Activity GVA & H1 Trade", "Manufacturing 92.2B AFN (55.9% Industry); H1 1405 exports $598.5M vs imports $6,656.6M", "1403–05", "Stronger", "NSIA_TE"),
    ("World Bank (Water)", "Water", "Depletion & WASH Cost", "-4.9B m³/yr lost since 2003; IWRM 12/100; WASH disease costs $630M/yr (3.5% GDP)", "2003–26", "Moderate", "WB_ADU"),
]

LIVE_INDICATORS = {
    "GDP per person (US$)": ("NY.GDP.PCAP.CD", True), "Economic growth (%)": ("NY.GDP.MKTP.KD.ZG", True),
    "Inflation (%)": ("FP.CPI.TOTL.ZG", False), "Foreign direct investment (% of GDP)": ("BX.KLT.DINV.WD.GD.ZS", True),
    "Electricity access (%)": ("EG.ELC.ACCS.ZS", True), "Basic drinking water (%)": ("SH.H2O.BASW.ZS", True),
    "Life expectancy (years)": ("SP.DYN.LE00.IN", True), "Child deaths per 1,000": ("SH.DYN.MORT", False),
    "Internet users (%)": ("IT.NET.USER.ZS", True), "Women in labor force (%)": ("SL.TLF.CACT.FE.ZS", True),
}
PEERS = {"AFG": "Afghanistan", "PAK": "Pakistan", "UZB": "Uzbekistan", "TJK": "Tajikistan", "IRN": "Iran", "BGD": "Bangladesh", "NPL": "Nepal"}

DECISION_ACTIONS = [
    ("Winter food & nutrition surge", "Humanitarian", "Immediate (Winter 26–27)", "Deliver & Scale",
     "19.2M projected in IPC 3+ (5.1M Emergency); WFP $501M gap.",
     "Target food/cash & nutrition clinics in 7 Phase-4 provinces (Badakhshan, Badghis, Daykundi, rural Ghazni, Ghor, Samangan, Sar-e-Pul).",
     "Donor / Humanitarian Agency", "IPC Phase 3+/4 share & clinic admissions"),
    ("Cash-for-work canal & karez repair", "Jobs & Water", "Immediate (Now–2027)", "Deliver & Scale",
     "Casual work down 14% (1.97 days/wk); 1/3 irrigable land idle.",
     "Fund labor-intensive rehab of canals, karezes & watersheds in high-return areas (3–5x return vs new builds).",
     "Donor / Humanitarian Agency", "Casual workdays/week & irrigated ha"),
    ("Protect 2027 wheat harvest inputs", "Agriculture", "Near-Term (Spring 2027)", "Deliver & Scale",
     "Urea +27% YoY; drought cuts 2027 GDP growth from 3.3% to 0.5%.",
     "Monitor fertilizer access, support 2.3M smallholders with seeds, and keep Central Asia grain routes fluid.",
     "Policymaker / Ministry", "2027 wheat output (M tons) & urea price"),
    ("Kabul water-loss & recharge pilot", "Water Security", "Near-Term (2027)", "Deliver & Scale",
     "Kabul pumps 4× recharge (127M vs 33M m³/yr); poor pay 15–30% of income.",
     "Launch aquifer recharge pilots, borehole registries, licensed water kiosks & finish stalled MTP1 lots.",
     "Policymaker / Ministry", "Kabul groundwater level & water loss %"),
    ("Diversify & de-risk trade corridors", "Trade & Logistics", "Medium-Term (2027–28)", "Prepare & De-Risk",
     "97% imports via Iran & Central Asia; corridor shock cuts 2027 growth to 1.2%.",
     "Facilitate Hairatan/Torghundi rail transit, hold wheat/fuel/fertilizer buffers, and seek Pakistan reopening.",
     "Private Investor / Trader", "Top-2 corridor import share & transit days"),
    ("Shift exports to storable, water-smart crops", "Private Sector", "Medium-Term (2027–28)", "Build the Platform",
     "Fresh produce fell -88%, while dried figs ($96M), saffron ($43M), medicinal plants ($136.9M) & cotton ($94M) rose.",
     "Invest in drying/cold storage, spice/saffron processing in dry western/northern basins, and local pharma (+117% APIs).",
     "Private Investor / Trader", "Processed agro, saffron & dried-fruit exports ($M)"),
    ("Expand digital payments & microfinance", "Finance", "Medium-Term (2027–28)", "Build the Platform",
     "<10% adult accounts; 1.9 POS/100k adults; microfinance +50% YoY to 72k clients.",
     "Scale low-cost QR/USSD instant payments, strengthen Islamic microfinance, and help top-10% informal firms formalize.",
     "Private Investor / Trader", "Active microfinance clients & QR volume"),
    ("Restore women's education & workforce access", "Human Capital", "Immediate → Long-Term", "Prepare & De-Risk",
     "HCI+ score 80/325 (lowest globally); exclusion shrinks labor force & WASH reach.",
     "Restore girls' schooling & women's employment; support women-led local WASH/health delivery.",
     "Policymaker / Ministry", "Female labor participation & schooling years"),
    ("Broaden direct tax & raise capital budget", "Fiscal Policy", "Medium-Term (2027–28)", "Prepare & De-Risk",
     "Domestic revenue strong (19.3% GDP), but capital spend is 1.3% GDP vs 2.9% peer median.",
     "Expand digital direct/property taxes and rebalance budget toward water, power, and roads.",
     "Policymaker / Ministry", "Capital spending (% GDP) & direct tax share"),
    ("Transboundary water treaties & major dams", "Strategic Infra", "Long-Term (2028+)", "Appraise for Later",
     "Qosh Tepa & big dams carry high cost & downstream risks (0.7–6% Uzbekistan GDP risk).",
     "Require independent feasibility, O&M financing, and basin water treaties before major capital outlays.",
     "Researcher / General Public", "Basin agreements & verified O&M funding"),
]

# ---------------------------------------------------------------------------
# 2. LIVE API & 10-YEAR -> 2-YEAR FORECAST / SCENARIO ENGINE
# ---------------------------------------------------------------------------
@st.cache_data(ttl=21600, show_spinner="Fetching live World Bank Open Data…")
def fetch_wb_live(code: str):
    r = requests.get(f"https://api.worldbank.org/v2/country/{';'.join(PEERS)}/indicator/{code}",
                     params={"format": "json", "per_page": 600, "date": "2015:2026"}, timeout=15)
    r.raise_for_status()
    p = r.json()
    if not isinstance(p, list) or len(p) < 2 or not p[1]:
        return pd.DataFrame(columns=["Year", "Country", "Value"]), datetime.now().strftime("%d %b %Y %H:%M")
    rows = [{"Year": int(x["date"]), "Country": PEERS[x["countryiso3code"]], "Value": float(x["value"])}
            for x in p[1] if x.get("value") is not None and x.get("countryiso3code") in PEERS]
    return pd.DataFrame(rows), datetime.now().strftime("%d %b %Y %H:%M")


def fit_10yr_forecast(years: np.ndarray, values: np.ndarray, mode: str = "regime_weighted"):
    y, t = np.asarray(values, dtype=float), np.asarray(years, dtype=float)
    is_lvl = float(np.mean(np.abs(y))) > 50.0
    trace, params = [], {"mode": mode, "is_level": is_lvl}

    if mode == "full_10yr_ols":
        slope, intercept = np.polyfit(t, y, 1)
        f27, f28, fitted = intercept + slope * 2027, intercept + slope * 2028, intercept + slope * t
        rstd = float(np.std(y - fitted, ddof=1))
        trace = [{"Year": int(yr), "Actual": round(float(a), 2), "OLS Fit": round(float(fv), 2), "Residual": round(float(a - fv), 2)} for yr, a, fv in zip(t, y, fitted)]
        params.update({"slope": round(float(slope), 4), "intercept": round(float(intercept), 2)})
    elif mode == "post_2022_trend":
        m = t >= 2023
        ts, ys = t[m], y[m]
        slope, intercept = np.polyfit(ts, ys, 1)
        lvl, cap = float(ys[-1]), (15.0 if is_lvl else 1.5)
        ds = float(np.clip(slope * 0.45, -cap, cap))
        f27, f28 = lvl + ds * 0.85, lvl + ds * 1.40
        fitted = intercept + slope * ts
        rstd = max(12.0 if is_lvl else 1.2, float(np.std(ys - fitted, ddof=1)) * 1.35)
        trace = [{"Year": int(yr), "Actual": round(float(a), 2), "Sub Fit": round(float(fv), 2), "Residual": round(float(a - fv), 2)} for yr, a, fv in zip(ts, ys, fitted)]
        params.update({"raw_slope": round(float(slope), 3), "damped_slope": round(ds, 3), "last_level": round(lvl, 2), "cap": cap})
    else:
        alpha, beta, phi = (0.65 if is_lvl else 0.55), 0.25, 0.65
        lvl, tr, errs, sth = float(y[0]), 0.0, [], (60.0 if is_lvl else 10.0)
        trace.append({"Year": int(t[0]), "Actual": round(float(y[0]), 2), "Predicted": None, "Error": None, "Level (L)": round(lvl, 2), "Trend (T)": 0.0, "Note": "Init"})
        for i in range(1, len(y)):
            pred = lvl + phi * tr
            err = float(y[i]) - pred
            errs.append(err)
            prev = lvl
            lvl = alpha * float(y[i]) + (1.0 - alpha) * pred
            tr = beta * (lvl - prev) + (1.0 - beta) * (phi * tr)
            note = "Normal"
            if abs(err) > sth:
                tr *= 0.30
                note = f"Shock guard (|err|>{sth:.0f}) -> T×0.30"
            trace.append({"Year": int(t[i]), "Actual": round(float(y[i]), 2), "Predicted": round(pred, 2), "Error": round(err, 2), "Level (L)": round(lvl, 2), "Trend (T)": round(tr, 2), "Note": note})
        f27, f28 = lvl + phi * tr, lvl + (phi + phi ** 2) * tr
        rstd = max(10.0 if is_lvl else 1.2, float(np.std(np.array(errs[-5:]), ddof=1)) * 0.55)
        params.update({"alpha": alpha, "beta": beta, "phi": phi, "shock_thresh": sth, "L_2026": round(lvl, 2), "T_2026": round(tr, 2)})

    return {"y27": round(float(f27), 2), "y28": round(float(f28), 2), "lo27": round(float(f27 - 1.28 * rstd), 2),
            "hi27": round(float(f27 + 1.28 * rstd), 2), "lo28": round(float(f28 - 1.65 * rstd), 2),
            "hi28": round(float(f28 + 1.65 * rstd), 2), "std": round(rstd, 2), "params": params, "trace_df": pd.DataFrame(trace)}


def simulate_2yr(border, weather, corridor, ret_m, aid, reform, anchor="World Bank Baseline", details=False):
    if anchor == "ADB Cautious Baseline":
        bg, bc = [2.2, 2.5], [8.0, 6.5]
    elif anchor == "10-Yr Statistical Trend":
        gf = fit_10yr_forecast(MACRO_HISTORY["Year"], MACRO_HISTORY["RealGDP_Growth"])
        cf = fit_10yr_forecast(MACRO_HISTORY["Year"], MACRO_HISTORY["CPI_Avg"])
        bg, bc = [gf["y27"], gf["y28"]], [cf["y27"], cf["y28"]]
    else:
        bg, bc = [3.3, 3.5], [5.0, 5.0]

    b_g = {"Closed (Baseline)": (0.0, 0.0), "Partial Reopen": (0.6, 0.7), "Full Reopen": (1.2, 1.0)}[border]
    b_c = {"Closed (Baseline)": (0.0, 0.0), "Partial Reopen": (-0.8, -0.6), "Full Reopen": (-1.5, -1.0)}[border]
    w_g = {"Severe Drought (like FY25)": (-2.8, -0.8), "Below Normal / High Urea Cost": (-1.2, -0.4), "Normal Harvest (Baseline)": (0.0, 0.0), "Strong Harvest + Irrigation": (0.8, 0.6)}[weather]
    w_c = {"Severe Drought (like FY25)": (3.2, 1.5), "Below Normal / High Urea Cost": (1.4, 0.6), "Normal Harvest (Baseline)": (0.0, 0.0), "Strong Harvest + Irrigation": (-0.9, -0.5)}[weather]
    c_g = {"Stable (Baseline)": (0.0, 0.0), "Moderate Friction": (-1.0, -0.6), "Severe Disruption (Iran / North Rail)": (-2.1, -1.3)}[corridor]
    c_c = {"Stable (Baseline)": (0.0, 0.0), "Moderate Friction": (1.6, 0.9), "Severe Disruption (Iran / North Rail)": (3.5, 2.0)}[corridor]
    a_g = {"Steep Aid Cut (-30%)": (-0.9, -0.8), "Gradual Decline (Baseline)": (0.0, 0.0), "Stabilized Aid": (0.5, 0.4)}[aid]
    a_c = {"Steep Aid Cut (-30%)": (1.2, 0.8), "Gradual Decline (Baseline)": (0.0, 0.0), "Stabilized Aid": (-0.4, -0.3)}[aid]
    r_g = {"Status Quo (Baseline)": (0.0, 0.0), "Canal Rehab + SME Finance": (0.4, 0.9), "Broad Reform (+Women's Work & Water)": (0.7, 1.6)}[reform]

    ex_ret, pop26 = ret_m - 0.4, 50.4
    pgr27 = 2.78 + (ex_ret / pop26) * 100.0
    pop27 = pop26 * (1 + pgr27 / 100.0)
    pgr28 = 2.51 + (ex_ret / pop27) * 100.0
    pop28 = pop27 * (1 + pgr28 / 100.0)
    rg_ret27, rg_ret28 = 0.44 * ((ex_ret / pop26) * 100.0), 0.44 * ((ex_ret / pop27) * 100.0)

    g27 = bg[0] + b_g[0] + w_g[0] + c_g[0] + a_g[0] + r_g[0] + rg_ret27
    g28 = bg[1] + b_g[1] + w_g[1] + c_g[1] + a_g[1] + r_g[1] + rg_ret28
    cpi27 = max(-2.0, bc[0] + b_c[0] + w_c[0] + c_c[0] + a_c[0])
    cpi28 = max(-2.0, bc[1] + b_c[1] + w_c[1] + c_c[1] + a_c[1])

    rgdp27 = 17246.0 * (1 + g27 / 100.0)
    rgdp28 = rgdp27 * (1 + g28 / 100.0)
    pc27, pc28 = rgdp27 / pop27, rgdp28 / pop28
    pcg27, pcg28 = (pc27 / 342.1 - 1) * 100.0, (pc28 / pc27 - 1) * 100.0
    ngdp27 = 23080.0 * (1 + g27 / 100.0) * (1 + cpi27 / 100.0 * 0.78)
    ngdp28 = ngdp27 * (1 + g28 / 100.0) * (1 + cpi28 / 100.0 * 0.78)
    h27 = float(np.clip(19.2 - (pcg27 - 0.6) * 0.9 + (cpi27 - 5.0) * 0.35 + ex_ret * 0.65, 11.0, 28.0))
    h28 = float(np.clip(h27 - (pcg28 - 0.8) * 0.85 + (cpi28 - 5.0) * 0.30 + ex_ret * 0.45, 10.0, 29.0))

    df = pd.DataFrame([
        {"Year": 2027, "Type": "Your Scenario", "RealGDP_Growth": round(g27, 2), "GDP_pc_Growth": round(pcg27, 2), "RealGDP_2015USD_M": round(rgdp27), "NomGDP_USD_M": round(ngdp27), "Pop_M": round(pop27, 2), "RealGDP_pc_USD": round(pc27, 1), "CPI_Avg": round(cpi27, 2), "Hunger_M": round(h27, 1)},
        {"Year": 2028, "Type": "Your Scenario", "RealGDP_Growth": round(g28, 2), "GDP_pc_Growth": round(pcg28, 2), "RealGDP_2015USD_M": round(rgdp28), "NomGDP_USD_M": round(ngdp28), "Pop_M": round(pop28, 2), "RealGDP_pc_USD": round(pc28, 1), "CPI_Avg": round(cpi28, 2), "Hunger_M": round(h28, 1)},
    ])
    if not details:
        return df
    attr = pd.DataFrame([
        (f"Baseline Anchor ({anchor})", round(bg[0], 2), round(bg[1], 2), round(bc[0], 2), round(bc[1], 2)),
        (f"Pakistan Border ({border})", b_g[0], b_g[1], b_c[0], b_c[1]),
        (f"Weather & Harvest ({weather})", w_g[0], w_g[1], w_c[0], w_c[1]),
        (f"Iran / North Corridors ({corridor})", c_g[0], c_g[1], c_c[0], c_c[1]),
        (f"External Aid ({aid})", a_g[0], a_g[1], a_c[0], a_c[1]),
        (f"Domestic Reforms ({reform})", r_g[0], r_g[1], 0.0, 0.0),
        (f"Extra Returnees ({ex_ret:+.1f}M/yr vs 0.4M base)", round(rg_ret27, 2), round(rg_ret28, 2), 0.0, 0.0),
        ("TOTAL SIMULATED RATE (%)", round(g27, 2), round(g28, 2), round(cpi27, 2), round(cpi28, 2)),
    ], columns=["Driver", "FY27 GDP (pp)", "FY28 GDP (pp)", "FY27 CPI (pp)", "FY28 CPI (pp)"])
    return df, {"attr": attr, "ex_ret": round(ex_ret, 2), "pgr27": round(pgr27, 2), "pgr28": round(pgr28, 2), "pop27": round(pop27, 2), "pop28": round(pop28, 2),
                "rgdp27": round(rgdp27, 1), "rgdp28": round(rgdp28, 1), "pc27": round(pc27, 2), "pc28": round(pc28, 2), "g27": round(g27, 2), "g28": round(g28, 2),
                "pcg27": round(pcg27, 2), "pcg28": round(pcg28, 2), "cpi27": round(cpi27, 2), "cpi28": round(cpi28, 2), "h27": round(h27, 1)}

# ---------------------------------------------------------------------------
# 3. UNIFIED 7-STEP / 20-SUB-STEP GUIDED JOURNEY & HELPERS
# ---------------------------------------------------------------------------
JOURNEY = [
    (1, "The Main Picture", 1, "1.1 Headline Paradox & 4 Shocks", "Why total GDP grows (+3.0%) while average income per person falls (-3.3%)."),
    (1, "The Main Picture", 2, "1.2 Personal Wallet Calculator", "Translate -3.3%, 7% inflation, and -27% labor shock into a single person's income."),
    (2, "Multi-Org Reality Check", 1, "2.1 World Bank vs. ADB Forecast Split", "See where major institutions disagree on 2026–2027 growth and inflation."),
    (2, "Multi-Org Reality Check", 2, "2.2 9-Institution Real-World Registry", "Cross-check WB, ADB, UNDP, IPC, WFP, OCHA, UNHCR, FAO & NSIA in one table."),
    (3, "People, Jobs & Finance", 1, "3.1 Food Security & Winter Hunger", "Why a strong 5.15M ton wheat harvest still leaves 19.2M facing winter hunger."),
    (3, "People, Jobs & Finance", 2, "3.2 Casual Wages (-27%) & Informal Firms", "Track flour buying power and the 5.9× formal-vs.-informal productivity gap."),
    (3, "People, Jobs & Finance", 3, "3.3 Banking, Cash & Microfinance", "Inspect cash hoarding, low POS density (1.9/100k), and +50% microfinance growth."),
    (4, "Deep Economy, Budget & Trade", 1, "4.1 Services & Industry Breakdown", "Which sub-industries & sub-services generate Afghanistan's GDP (NSIA & World Bank)."),
    (4, "Deep Economy, Budget & Trade", 2, "4.2 Agriculture: Crops, Regions & Water", "Which crops earn the highest GDP/export returns, where they grow, and basin water levels."),
    (4, "Deep Economy, Budget & Trade", 3, "4.3 Government Budget & Tax Flow", "How domestic revenue (19.3% GDP) funds the state while capital spend stays 1.3% GDP."),
    (4, "Deep Economy, Budget & Trade", 4, "4.4 Trade Corridors & Rerouting", "How 97% of imports shifted to Iran & Central Asia and which exports survived."),
    (5, "Water, Energy & Mega-Projects", 1, "5.1 Water Crisis & 5 River Basins", "Freshwater loss (-4.9B m³/yr), Kabul's 4× overdraft, and $630M/yr WASH disease toll."),
    (5, "Water, Energy & Mega-Projects", 2, "5.2 Qosh Tepa & Regional Corridors", "Interactive scale check for Qosh Tepa plus TAPI, CASA-1000 & Trans-Afghan Railway."),
    (5, "Water, Energy & Mega-Projects", 3, "5.3 Dams, Power & Investment Gaps", "Review existing/proposed dams and the five biggest capital shortfalls."),
    (6, "10-Yr Data & 2-Yr Forecast Lab", 1, "6.1 10-Yr Statistical Model (2027–28)", "Damped Holt, Post-2022 & OLS models with year-by-year math trace and video."),
    (6, "10-Yr Data & 2-Yr Forecast Lab", 2, "6.2 Interactive 2027–28 Simulator", "Stress-test borders, drought, corridors, returnees & reforms with live wallet math."),
    (6, "10-Yr Data & 2-Yr Forecast Lab", 3, "6.3 Live World Bank API Peers", "Pull live regional benchmarks across Afghanistan and 6 neighbors via World Bank API."),
    (7, "Decision Plan & Resource Hub", 1, "7.1 Active 2027–28 Forecast & Wallet", "Review your live simulated 2027–2028 outlook and personal wallet path from Step 6."),
    (7, "Decision Plan & Resource Hub", 2, "7.2 Urgency × Feasibility Matrix", "Filter prioritized decisions by World Bank quadrant, horizon, and role."),
    (7, "Decision Plan & Resource Hub", 3, "7.3 Calculation Videos & Export", "Watch calculation explainer videos, inspect official sources & download your brief."),
]
MAIN_STEPS = list(dict.fromkeys((r[0], r[1]) for r in JOURNEY))

ROLE_TIPS = {
    "Policymaker / Ministry": {
        1: "Output (+3.0%) is outpaced by population (+6.6%)—turning growth into higher living standards requires job-creating investment.",
        2: "ADB (1.5% growth, 8.0% 2027 CPI) is far more cautious than World Bank. Plan budgets for the downside.",
        3: "31 of 34 provinces lost purchasing power. Reliable power and digital accounts unlock 4–6× informal firm productivity.",
        4: "Manufacturing (55.9% of Industry) & Horticulture (34% of Agri GDP) drive value-add, yet capital spend is 1.3% GDP and agriculture gets 1.1% on-budget.",
        5: "Water insecurity drags per-capita growth by 0.23 pp/yr & WASH disease costs $630M/yr. Canal/karez rehab yields 3–5× returns.",
        6: "Test border reopening (+1.2 pp) vs. a 2027 drought (-2.8 pp) before finalizing FY2027–28 fiscal priorities.",
        7: "Follow 7.1 → 7.2 → 7.3 to lock your forecast, sequence Deliver & Scale actions, and export your brief.",
    },
    "Donor / Humanitarian Agency": {
        1: "External grants dropped from 16.1% to 10.1% of GDP in two years, amplifying household stress despite a good harvest.",
        2: "Triangulate IPC (19.2M winter hunger), OCHA (7.5M extreme needs, +30%), and WFP ($501M gap through May 2027).",
        3: "Access—not just wheat supply—drives hunger: casual laborers get 1.97 days/wk and 92% of recent returnees face subsistence insecurity.",
        4: "27 of 34 provinces remain in wheat deficit and off-budget aid still funds ~1/3 of public spending—clinic closures (440+) track aid cuts.",
        5: "Closing the basic WASH gap ($164M/yr) costs almost the same as what donors already spend treating WASH illness ($144M/yr).",
        6: "Simulate steeper aid cuts or extra returnees to size 2027–2028 emergency food, cash-for-work, and clinic budgets.",
        7: "Use 7.1 → 7.2 → 7.3 to isolate high-feasibility third-party delivery programs and export your brief.",
    },
    "Private Investor / Trader": {
        1: "Private investment fell 15% to 8% of GDP—resilience comes from import-substitution and storable value-add niches.",
        2: "Watch the 2027 inflation split (WB 5.0% vs. ADB 8.0%) and H1 1405 trade gap ($6.66B imports vs. $598.5M exports).",
        3: "Formal firms earn 5.9× more per worker. Microfinance (+50% YoY) and QR/USSD payments are massively underserved.",
        4: "Manufacturing leads Industry (55.9%); in Agriculture, dried fruits ($667M), medicinal plants ($136.9M), saffron ($43M), cotton ($94M) & pharma APIs (+117%) beat fresh produce (-88%).",
        5: "Factor water scarcity (Northern 380–870 m³; Kabul 4× overdraft) & 80% imported power into site selection.",
        6: "Stress-test your 2027–2028 margins against Iran/Central Asia corridor friction vs. a Pakistan border reopening.",
        7: "Use 7.1 → 7.2 → 7.3 to filter 'Build the Platform' plays and download your tailored brief.",
    },
    "Researcher / General Public": {
        1: "Start in 1.1 to grasp the GDP vs. per-capita paradox, then test your own income in 1.2's Personal Wallet Calculator.",
        2: "Compare 9 global organizations and see why GDP, population, and inflation figures differ.",
        3: "Look beneath macro totals at weekly flour wages, household debt, informal firms, and banking trust.",
        4: "Inspect which exact sub-industries, services, and crops generate GDP, where they grow, and basin water levels.",
        5: "See why the World Bank's Nov 2026 Special Focus puts water at the center of Afghanistan's economic future.",
        6: "Explore 10 years of real data (FY2017–26), inspect forecasting math & videos, and run 2027–28 simulations.",
        7: "Complete 7.1 → 7.2 → 7.3 to review your forecast, filter actions, watch calculation videos, and download data.",
    },
}

DEFAULTS = {"pos": 0, "sc_anchor": "World Bank Baseline", "sc_border": "Closed (Baseline)", "sc_weather": "Normal Harvest (Baseline)",
            "sc_corridor": "Stable (Baseline)", "sc_returnees": 0.4, "sc_aid": "Gradual Decline (Baseline)",
            "sc_reform": "Status Quo (Baseline)", "wallet_base": 200.0, "wallet_unit": "USD ($)"}
for k, v in DEFAULTS.items():
    st.session_state.setdefault(k, v)

def set_pos(p): st.session_state.pos = max(0, min(len(JOURNEY) - 1, int(p)))
def jump_main(m): st.session_state.pos = next(i for i, r in enumerate(JOURNEY) if r[0] == m)
def cite(*keys): st.caption("Sources: " + " · ".join(f"[{SOURCES[k][0]}]({SOURCES[k][1]})" for k in keys if k in SOURCES))
def fmt_w(amt, u): return f"${amt:,.2f}" if u == "USD ($)" else (f"{amt:,.2f} AFN" if u == "AFN (؋)" else f"{amt:,.2f}")

def show_video(vkey):
    title, url, gkey, summary = VIDEOS[vkey]
    gname, gurl = SOURCES[gkey]
    st.markdown(f"**🎬 Video Explanation:** [{title}]({url})")
    st.caption(summary)
    c1, c2 = st.columns([1.45, 1.0])
    with c1: st.video(url)
    with c2:
        st.markdown(f"**📘 Official Reading & Links**\n- [{gname}]({gurl})\n- [Open video on YouTube]({url})\n- [World Bank ADU Nov 2026 PDF]({SOURCES['WB_ADU'][1]})")

def nav_bar(tag):
    p, n = st.session_state.pos, len(JOURNEY)
    c1, c2, c3 = st.columns([1.45, 2.1, 1.45])
    if p > 0:
        c1.button(f"← {JOURNEY[p - 1][3]}", key=f"prev_{tag}_{p}", use_container_width=True, on_click=set_pos, args=(p - 1,))
    c2.markdown(f"<div style='text-align:center;padding-top:8px;font-size:.88rem;font-weight:600;color:#114c3c;'>Stop {p + 1} of {n} · Step {JOURNEY[p][0]}.{JOURNEY[p][2]}</div>", unsafe_allow_html=True)
    if p < n - 1:
        c3.button(f"Next: {JOURNEY[p + 1][3]} →", key=f"next_{tag}_{p}", type="primary", use_container_width=True, on_click=set_pos, args=(p + 1,))

# ---------------------------------------------------------------------------
# 4. SIDEBAR, HERO & SUB-STEP TRAIL
# ---------------------------------------------------------------------------
cur_pos = st.session_state.pos
cur_main, cur_mtitle, cur_sub, cur_stitle, cur_sdesc = JOURNEY[cur_pos]
sub_idxs = [i for i, r in enumerate(JOURNEY) if r[0] == cur_main]

with st.sidebar:
    st.markdown("## 🧭 Guided Decision Tour")
    role = st.selectbox("Your decision lens", list(ROLE_TIPS.keys()))
    st.progress((cur_pos + 1) / len(JOURNEY))
    st.caption(f"Overall progress: **Stop {cur_pos + 1} of {len(JOURNEY)}** (Step {cur_main}.{cur_sub})")

    mlabs = [f"Step {n} · {t}" for n, t in MAIN_STEPS]
    cm = mlabs.index(st.radio("Main Chapters (7 Steps):", mlabs, index=cur_main - 1)) + 1
    if cm != cur_main:
        jump_main(cm)
        st.rerun()

    st.markdown(f"**Inside Step {cur_main} ({len(sub_idxs)} sub-steps):**")
    slabs = [JOURNEY[i][3] for i in sub_idxs]
    cs = sub_idxs[slabs.index(st.radio("Sub-steps:", slabs, index=sub_idxs.index(cur_pos), label_visibility="collapsed"))]
    if cs != cur_pos:
        set_pos(cs)
        st.rerun()

    st.divider()
    st.caption("• **10-Yr History:** FY2017–FY2026\n• **2-Yr Forecast:** FY2027–FY2028\n• **Sources:** WB, NSIA, ADB, UNDP, IPC, WFP, OCHA, UNHCR, FAO, OEC\n• **Verified:** 31 Dec 2026")
    with st.expander("Confidence Legend"):
        for k, ic in TRUST_ICON.items():
            st.markdown(f"{ic} **{k}:** {TRUST_WHY[k]}")

st.html(f"""<div class="hero">
  <div class="hero-top"><span class="pill">STEP {cur_main} OF 7 · SUB-STEP {cur_main}.{cur_sub} OF {cur_main}.{len(sub_idxs)}</span><span class="pill">100% REAL-WORLD DATA · DEC 2026</span></div>
  <h1>🇦🇫 Afghanistan Economy: Guided Real-World Data & Decision Dashboard</h1>
  <p>Total GDP grew <strong>+3.0%</strong> in FY2026, yet income per person fell <strong>-3.3%</strong>. Follow each step & sub-step for sub-sector GDP, crop returns & basin water levels, live math & videos, and 2027–2028 predictions.</p>
</div>""")

nav_bar("top")
if len(sub_idxs) > 1:
    for col, ji in zip(st.columns(len(sub_idxs)), sub_idxs):
        col.button(f"● {JOURNEY[ji][3]}" if ji == cur_pos else JOURNEY[ji][3], key=f"sp_{ji}", type="primary" if ji == cur_pos else "secondary", use_container_width=True, on_click=set_pos, args=(ji,))

st.html(f"""<div class="step-hdr"><div class="kicker">Step {cur_main}: {cur_mtitle} ▸ Sub-Step {cur_main}.{cur_sub}</div><h3>{cur_stitle}</h3><p>{cur_sdesc}</p></div>
<div class="role-tip"><strong>🎯 Decision Lens ({role}):</strong> {ROLE_TIPS[role][cur_main]}</div>""")

# ---------------------------------------------------------------------------
# 5. ALL 20 GUIDED SUB-STEPS (1.1 TO 7.3)
# ---------------------------------------------------------------------------
key = (cur_main, cur_sub)

if key == (1, 1):
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Real GDP Growth (FY26)", "3.0%", "-1.8 pp vs FY25")
    k2.metric("GDP per Person Growth", "-3.3%", "3rd straight fall ($342)")
    k3.metric("Winter Hunger (IPC 3+)", "19.2M", "+3.3M vs post-harvest", delta_color="inverse")
    k4.metric("Top 2 Trade Corridors", "97%", "Iran & Central Asia", delta_color="off")
    cite("WB_ADU", "IPC")

    with st.expander("🧮 How did we get -3.3% per person from +3.0% GDP growth? (Math + Video)"):
        st.markdown(
            "1. **Total Pie (Real GDP, constant 2015 USD):** FY25 **$16,738M** → FY26 **$17,246M** (`+3.04%`, reported **+3.0%**)\n"
            "2. **People Sharing (Population, >6M returnees since 2023–24):** FY25 **47.3M** → FY26 **50.4M** (`+6.55%`, reported **+6.6%**)\n"
            "3. **Each Person's Slice (Real GDP ÷ Pop):** `$16,738M ÷ 47.3M = $353.87` → `$17,246M ÷ 50.4M = $342.18` *(WB Table 1: `$353.6 → $342.1`)* → **`-3.30%`**"
        )
        st.latex(r"g_{\text{per person}} = \frac{1 + g_{\text{GDP}}}{1 + g_{\text{Pop}}} - 1 = \frac{1.03035}{1.06554} - 1 = -3.30\%")
        st.divider()
        show_video("gdp_pc")

    st.subheader("Total Output vs. Output per Person (10-Year Index, FY2018 = 100)")
    b_gdp = float(MACRO_HISTORY.loc[MACRO_HISTORY["Year"] == 2018, "RealGDP_2015USD_M"].iloc[0])
    b_pc = float(MACRO_HISTORY.loc[MACRO_HISTORY["Year"] == 2018, "RealGDP_pc_USD"].iloc[0])
    idx_df = pd.DataFrame({"Year": MACRO_HISTORY["Year"], "Total Real GDP (2018=100)": (MACRO_HISTORY["RealGDP_2015USD_M"] / b_gdp * 100).round(1), "Real GDP per Person (2018=100)": (MACRO_HISTORY["RealGDP_pc_USD"] / b_pc * 100).round(1)}).melt("Year", var_name="Series", value_name="Index")
    ch = alt.Chart(idx_df).mark_line(point=True, strokeWidth=3).encode(x="Year:O", y=alt.Y("Index:Q", scale=alt.Scale(domain=[55, 112])), color=alt.Color("Series:N", scale=alt.Scale(range=["#1d7359", "#c0392b"]), legend=alt.Legend(orient="top")), tooltip=["Year", "Series", "Index"]).properties(height=320)
    st.altair_chart(ch + alt.Chart(pd.DataFrame({"Year": [2021]})).mark_rule(strokeDash=[5, 5], color="#666").encode(x="Year:O"), use_container_width=True)

    st.subheader("Four Overlapping FY2026 Shocks")
    s1, s2, s3, s4 = st.columns(4)
    s1.error("**1. Pakistan Border Closed**\nSince Oct 2025. Exports -15.1%; fresh produce tonnage -88% to -89%.")
    s2.warning("**2. Middle East Conflict**\nFeb 2026 escalation disrupted Iran route; urea fertilizer +27% YoY.")
    s3.info("**3. Mass Refugee Returns**\n>6M returns since 2023–24 (~1.47M in 2026). Population +6.6%.")
    s4.error("**4. Declining Foreign Aid**\nGrants dropped 16.1% → 10.1% of GDP (FY24–26), hitting clinics.")

elif key == (1, 2):
    with st.container(border=True):
        c1, c2 = st.columns([1.4, 1.0])
        st.session_state.wallet_base = c1.number_input("Enter a single person's 2025 income (try 200):", min_value=1.0, max_value=1_000_000.0, value=float(st.session_state.wallet_base), step=10.0, key="w_s12")
        st.session_state.wallet_unit = c2.selectbox("Currency / unit:", ["USD ($)", "AFN (؋)", "Custom units"], index=["USD ($)", "AFN (؋)", "Custom units"].index(st.session_state.wallet_unit), key="wu_s12")
        w0, wu = float(st.session_state.wallet_base), st.session_state.wallet_unit
        w26, wloss, wflat, wneed, wlab = w0 * 0.967, w0 * 0.033, w0 / 1.07, w0 * 0.967 * 1.07, w0 * 0.73
        w27_wb, w28_wb, w27_dr, w27_re = w26 * 1.006, w26 * 1.006 * 1.008, w26 * 0.978, w26 * 1.017

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("2025 Start", fmt_w(w0, wu), "Baseline (100%)", delta_color="off")
        m2.metric("2026 Real (-3.3%)", fmt_w(w26, wu), f"{w26 - w0:+.2f} buying power")
        m3.metric("Flat Cash (7% CPI)", fmt_w(wflat, wu), f"{wflat - w0:+.2f} (-6.5% real)")
        m4.metric("Daily Laborer (-27%)", fmt_w(wlab, wu), f"{wlab - w0:+.2f} (flour terms)")

        wdf = pd.DataFrame([
            ("2025 Start", round(w0, 2), "Historical"), ("2026 (-3.3%)", round(w26, 2), "Historical"),
            ("2027 WB Base (+0.6%)", round(w27_wb, 2), "WB Baseline"), ("2028 WB Base (+0.8%)", round(w28_wb, 2), "WB Baseline"),
            ("2027 Drought (-2.2%)", round(w27_dr, 2), "Downside"), ("2027 Reopen (+1.7%)", round(w27_re, 2), "Upside"),
        ], columns=["Point", "Real Value", "Group"])
        st.altair_chart(alt.Chart(wdf).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(
            x=alt.X("Point:N", sort=None, title=""), y=alt.Y("Real Value:Q", scale=alt.Scale(zero=False)),
            color=alt.Color("Group:N", scale=alt.Scale(range=["#5d6d7e", "#1d7359", "#c0392b", "#2980b9"]), legend=alt.Legend(orient="top")),
            tooltip=["Point", alt.Tooltip("Real Value:Q", format=",.2f")]).properties(height=260), use_container_width=True)

    with st.expander(f"🔍 Step-by-Step Math for Your {fmt_w(w0, wu)} Income"):
        st.latex(rf"\text{{Loss}} = {w0:,.2f} \times 0.033 = {wloss:,.2f} \;\Longrightarrow\; \text{{2026 Real}} = {w0:,.2f} - {wloss:,.2f} = \mathbf{{{w26:,.2f}}}")
        st.markdown(f"- **Cash vs. 7% Inflation:** Even if cash pay rose `+3.5%` to **{fmt_w(wneed, wu)}**, `7%` CPI erodes it back to `{wneed:,.2f} ÷ 1.07 =` **{fmt_w(w26, wu)}**. Flat cash (`{w0:,.2f}`) drops to `{w0:,.2f} ÷ 1.07 =` **{fmt_w(wflat, wu)}** (`-6.5%`).\n- **Daily Laborer (`-27%` Flour Power):** `{w0:,.2f} × 0.73 =` **{fmt_w(wlab, wu)}**.")
        st.dataframe(pd.DataFrame([
            ("2026 Actual (-3.3%)", f"{w0:,.2f} × 0.967", fmt_w(w26, wu), f"{w26 - w0:+.2f}"),
            ("2027 WB Base (+0.6%)", f"{w26:,.2f} × 1.006", fmt_w(w27_wb, wu), f"{w27_wb - w0:+.2f}"),
            ("2028 WB Base (+0.8%)", f"{w27_wb:,.2f} × 1.008", fmt_w(w28_wb, wu), f"{w28_wb - w0:+.2f}"),
            ("2027 Drought (-2.2%)", f"{w26:,.2f} × 0.978", fmt_w(w27_dr, wu), f"{w27_dr - w0:+.2f}"),
            ("2027 Border Reopen (+1.7%)", f"{w26:,.2f} × 1.017", fmt_w(w27_re, wu), f"{w27_re - w0:+.2f}"),
        ], columns=["Scenario / Year", "Formula", "Real Value", "vs. 2025"]), hide_index=True, use_container_width=True)

    with st.expander("🎬 Watch Videos: Real vs. Nominal GDP & Inflation Purchasing Power"):
        show_video("real_nom")
        st.divider()
        show_video("inflation")

elif key == (2, 1):
    cl, cr = st.columns([1.15, 1.0])
    with cl:
        cm = st.radio("Compare:", ["Real GDP Growth (%)", "CPI Inflation (%)"], horizontal=True)
        cdf = pd.DataFrame([("2026", "World Bank (Nov 26)", 3.0), ("2027", "World Bank (Nov 26)", 3.3), ("2026", "ADB (Dec 26)", 1.5), ("2027", "ADB (Dec 26)", 2.2)] if cm == "Real GDP Growth (%)"
                           else [("2026", "World Bank (Nov 26)", 7.0), ("2027", "World Bank (Nov 26)", 5.0), ("2026", "ADB (Dec 26)", 3.6), ("2027", "ADB (Dec 26)", 8.0)], columns=["Year", "Institution", "Value"])
        st.altair_chart(alt.Chart(cdf).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(x="Year:N", xOffset="Institution:N", y=alt.Y("Value:Q", title=cm), color=alt.Color("Institution:N", scale=alt.Scale(range=["#1d7359", "#d9822b"]), legend=alt.Legend(orient="top")), tooltip=["Year", "Institution", "Value"]).properties(height=300), use_container_width=True)
        cite("WB_ADU", "ADB")
    with cr:
        with st.container(border=True):
            st.markdown("#### Why Published Numbers Differ\n- **GDP Size:** Ministry of Economy/NSIA reports **$16B** (1403); World Bank estimates **$17.9B** (FY24), **$20.3B** (FY25), **$23.1B** (FY26).\n- **Population:** MAIL uses **37.2M**, NSIA **36.4M**, UN DESA **43.8M**, while WB & IPC include mass returnees (**50.4–50.5M**).\n- **2027 Inflation:** WB expects **5.0%**; ADB warns supply-chain shocks could lift CPI to **8.0%**.\n- **Aid Scope:** OCHA HNRP 2027 counts **16.3M** in need (targeting 10.1M), while IPC projects **19.2M** in winter hunger.")

elif key == (2, 2):
    orgs, topics = sorted({r[0] for r in ORG_FACTS}), sorted({r[1] for r in ORG_FACTS})
    f1, f2 = st.columns(2)
    po, pt = f1.multiselect("Filter Organization", orgs, default=orgs), f2.multiselect("Filter Theme", topics, default=topics)
    dfo = pd.DataFrame([{"Organization": r[0], "Theme": r[1], "Indicator": r[2], "Published Finding": r[3], "Period": r[4], "Confidence": f"{TRUST_ICON[r[5]]} {r[5]}", "Source Link": SOURCES[r[6]][1]} for r in ORG_FACTS if r[0] in po and r[1] in pt])
    st.dataframe(dfo, hide_index=True, use_container_width=True, column_config={"Source Link": st.column_config.LinkColumn("Source", display_text="Open report")})
    st.download_button("📥 Download Multi-Org Registry (CSV)", dfo.to_csv(index=False), "afghanistan_multi_org_2026.csv", mime="text/csv")

elif key == (3, 1):
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("2026 Wheat Harvest", "5.15M tons", "+13.4% YoY (MAIL)")
    m2.metric("Cereal Import Need", "~4.1–4.6M tons", ">40% consumption (FAO/USDA)")
    m3.metric("Post-Harvest Hunger", "15.9M (32%)", "3.4M Emergency (Sep–Oct 26)")
    m4.metric("Winter Peak (IPC 3+)", "19.2M (38%)", "5.1M Emergency (Nov 26–Apr 27)", delta_color="inverse")
    idf = pd.DataFrame([("Sep–Oct 25", "Phase 3 (Crisis)", 10.9), ("Sep–Oct 25", "Phase 4 (Emergency)", 2.9), ("Nov 25–Mar 26", "Phase 3 (Crisis)", 12.7), ("Nov 25–Mar 26", "Phase 4 (Emergency)", 4.7), ("Sep–Oct 26", "Phase 3 (Crisis)", 12.5), ("Sep–Oct 26", "Phase 4 (Emergency)", 3.4), ("Nov 26–Apr 27 (Proj)", "Phase 3 (Crisis)", 14.1), ("Nov 26–Apr 27 (Proj)", "Phase 4 (Emergency)", 5.1)], columns=["Period", "Phase", "Millions"])
    st.altair_chart(alt.Chart(idf).mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5).encode(x=alt.X("Period:N", sort=None), y="Millions:Q", color=alt.Color("Phase:N", scale=alt.Scale(range=["#e67e22", "#922b21"]), legend=alt.Legend(orient="top")), tooltip=["Period", "Phase", "Millions"]).properties(height=310), use_container_width=True)
    st.info("**Access, Not Just Harvest:** 27 of 34 provinces remain in wheat deficit, flour prices rose 10–20%, and 7 areas face Emergency (Phase 4) this winter: **Badakhshan, Badghis, Daykundi, rural Ghazni, Ghor, Samangan, Sar-e-Pul**.")
    cite("IPC", "WB_ADU", "WFP", "FAO")

elif key == (3, 2):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Casual Workdays / Wk", "1.97 days", "-14% vs Sep 2025")
    c2.metric("Weekly Pay in Flour", "20 kg", "-27% vs 28 kg a year ago")
    c3.metric("Returnee Basic-Needs Gap", "92%", "UNDP (vs 74% national)")
    c4.metric("Formal / Informal Sales", "5.9×", "Per worker (net of sector/region)")
    with st.expander("🧮 How is the -27% casual worker purchasing-power drop calculated?"):
        st.latex(r"\text{Weekly Flour (kg)} = \frac{\text{Workdays/Week} \times \text{Daily Wage (AFN)}}{\text{Flour Price (AFN/kg)}}")
        st.markdown("- **Sep 2025:** `~2.29 days × ~312.5 AFN ≈ 716 AFN` ÷ `~25.6 AFN/kg` ≈ **28 kg flour**\n- **Sep 2026:** `1.97 days (-14%) × 300 AFN (-4%) = 591 AFN` ÷ `~29.6 AFN/kg (+13%)` ≈ **20 kg flour**\n- **34-Province Drop:** **-27%** (~50% fewer days, ~40% higher flour prices, ~10% lower daily wage).")
    fdf = pd.DataFrame([("Informal (All, 3,411)", 1, 84000, 3, 85), ("Informal (5+ workers)", 6, 30000, 10, 85), ("Formal Small (5–19)", 10, 333000, 69, 42), ("Formal Medium (20–99)", 30, 417000, 59, 42), ("Formal Large (100+)", 180, 273000, 72, 42)], columns=["Segment", "Median Workers", "Median Sales/Worker (AFN)", "Bank Account (%)", "Power Outages (%)"])
    st.altair_chart(alt.Chart(fdf).mark_bar(color="#1d7359", cornerRadiusEnd=5).encode(y=alt.Y("Segment:N", sort="-x", title=""), x="Median Sales/Worker (AFN):Q", tooltip=["Segment", "Median Sales/Worker (AFN)", "Bank Account (%)"]).properties(height=230), use_container_width=True)
    st.dataframe(fdf, hide_index=True, use_container_width=True)
    cite("WB_ADU", "UNDP", "WFP")

elif key == (3, 3):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Broad Money (M2)", "AFN 591B", "+0.1% YoY (cash +3.7%)")
    c2.metric("Banking Assets / NPLs", "$3.54B", "27% legacy NPLs")
    c3.metric("POS / 100k Adults", "1.9", "80× fewer than Pakistan (152)")
    c4.metric("Microfinance Clients", "72,000+", "+50% YoY (43% women)")
    ca, cb = st.columns(2)
    ca.dataframe(pd.DataFrame([("Afghanistan", 1.4, 1.9), ("Pakistan", 13.0, 152.0), ("Tajikistan", 41.0, 130.0), ("Uzbekistan", 50.0, 1760.0), ("Iran", 84.0, 14900.0)], columns=["Country", "ATMs / 100k", "POS / 100k"]), hide_index=True, use_container_width=True)
    with cb.container(border=True):
        st.markdown("**Financial Reality**\n- Currency in circulation rose 3.7% (AFN 396B) while deposits fell 7.2%.\n- <10% of adults & 3% of informal firms hold a bank account.\n- Matching Pakistan's POS network costs $60–100M; **QR & USSD** mobile rails are the practical leapfrog.\n- Islamic microfinance grew to 132 branches in 26 provinces ($77M portfolio).")
    cite("WB_ADU")

elif key == (4, 1):
    a, b, c, d = st.columns(4)
    a.metric("Services Share (FY26)", "46.3% GDP", "FY26: -1.5% (~$10.7B)")
    b.metric("Agriculture Share (FY26)", "37.0% GDP", "FY26: +8.0% (~$8.5B)")
    c.metric("Industry Share (FY26)", "16.7% GDP", "FY26: +7.0% (~$3.9B)")
    d.metric("NSIA Constant GVA (Dec 25)", "1,031.9B AFN", "2016 constant prices")

    st.subheader("1. Inside Industry (16.7% of GDP) — Exact NSIA Sub-Sector Shares")
    ci1, ci2 = st.columns([1.0, 1.4])
    ci1.altair_chart(alt.Chart(NSIA_INDUSTRY_SUB).mark_bar(cornerRadiusEnd=6).encode(y=alt.Y("Sub-Industry:N", sort="-x", title=""), x="% of Industry:Q", color=alt.Color("Sub-Industry:N", scale=alt.Scale(range=["#1d7359", "#2980b9", "#d9822b", "#7f8c8d"]), legend=None), tooltip=["Sub-Industry", "NSIA Real Output (AFN M)", "% of Industry", "% of Total GVA"]).properties(height=220), use_container_width=True)
    ci2.dataframe(NSIA_INDUSTRY_SUB, hide_index=True, use_container_width=True)

    st.subheader("2. Inside Services (46.3% of GDP) — Real-World Sub-Sector Evidence")
    st.info("**No Synthetic Splits:** NSIA's public constant-price release (Dec 2025) reports Services at **467,701M AFN**, breaking out **Transport, Storage & Comm. (51,941M AFN = 11.1% of Services / 5.0% of GVA)** and grouping the other **415,760M AFN**. Below pairs NSIA totals with World Bank ADU sub-sector measurements.")
    st.dataframe(SERVICES_SUB, hide_index=True, use_container_width=True)

    with st.expander("📈 9-Year Macro Sector Growth History (FY2018–FY2026) & IMF GDP Methodology"):
        sh = MACRO_HISTORY.dropna(subset=["Agri_Gr"])[["Year", "Agri_Gr", "Ind_Gr", "Serv_Gr"]].rename(columns={"Agri_Gr": "Agriculture", "Ind_Gr": "Industry", "Serv_Gr": "Services"}).melt("Year", var_name="Sector", value_name="Growth (%)")
        st.altair_chart(alt.Chart(sh).mark_line(point=True, strokeWidth=2.6).encode(x="Year:O", y="Growth (%):Q", color=alt.Color("Sector:N", scale=alt.Scale(range=["#1d7359", "#2980b9", "#8e44ad"]), legend=alt.Legend(orient="top")), tooltip=["Year", "Sector", "Growth (%)"]).properties(height=270), use_container_width=True)
        st.markdown(f"Official GDP calculation methodology: [{SOURCES['IMF_GDP'][0]}]({SOURCES['IMF_GDP'][1]}) · [{SOURCES['IMF_AFG'][0]}]({SOURCES['IMF_AFG'][1]})")
    cite("NSIA_TE", "WB_ADU", "WB_SPRING", "WB_FALL24")

elif key == (4, 2):
    a1, a2, a3, a4 = st.columns(4)
    a1.metric("Agriculture GDP & Jobs", "37.0% GDP", "46% of all employment")
    a2.metric("Horticulture Return", "34% of Agri GDP", "$667M dried fruit (2025)")
    a3.metric("Medicinal Plants (H1 1405)", "$136.9M", "Spice seeds: 323× global RCA")
    a4.metric("Agri Water Footprint", "95% withdrawals", "76.5% farms below median eff.")

    cl, cr = st.columns(2)
    with cl:
        st.markdown("**Published H1 1405 / H1 FY26 Top Agri Export Earners (US$M)**")
        ae = pd.DataFrame([("Dried & Fresh Fruit (NSIA)", 223.5, "Figs $96M, Raisins $69M"), ("Medicinal Plants & Spices (NSIA)", 136.9, "Saffron $43M, Hing, Cumin"), ("Carded Cotton (WB H1 FY26)", 94.0, "Up >4× via Central Asia"), ("Seeds (NSIA)", 12.5, "Sesame, melon/cumin seeds")], columns=["Item", "US$M", "Note"])
        st.altair_chart(alt.Chart(ae).mark_bar(color="#1d7359", cornerRadiusEnd=6).encode(y=alt.Y("Item:N", sort="-x", title=""), x="US$M:Q", tooltip=["Item", "US$M", "Note"]).properties(height=210), use_container_width=True)
    with cr:
        st.markdown("**Global Export Specialization (OEC RCA Index, >1 = Advantage)**")
        rca = pd.DataFrame([("Spice Seeds", 323), ("Knotted Carpets (Wool)", 204), ("Grapes (Fresh & Raisins)", 197)], columns=["Product", "RCA Index"])
        st.altair_chart(alt.Chart(rca).mark_bar(color="#d9822b", cornerRadiusEnd=6).encode(y=alt.Y("Product:N", sort="-x", title=""), x="RCA Index:Q", tooltip=["Product", "RCA Index"]).properties(height=210), use_container_width=True)

    st.subheader("Crop-by-Crop Matrix: GDP Return, Growing Provinces & Basin Water Level")
    pi = st.multiselect("Filter agricultural products:", AGRI_ITEMS_WATER["Product / Sub-Sector"].tolist(), default=AGRI_ITEMS_WATER["Product / Sub-Sector"].tolist())
    st.dataframe(AGRI_ITEMS_WATER[AGRI_ITEMS_WATER["Product / Sub-Sector"].isin(pi)], hide_index=True, use_container_width=True)
    with st.expander("💧 Quick Water-Level Reference Across All 5 River Basins (m³/person/year)"):
        st.markdown("Falkenmark thresholds: **>1,700 m³** No Stress · **1,000–1,700 m³** Stress · **<1,000 m³** Scarcity. Dry northern/western basins earn highest return per drop from **saffron, medicinal plants, dried fruits & nuts**.")
        st.dataframe(BASIN_WATER_DF, hide_index=True, use_container_width=True)
    cite("WB_ADU", "FAO_AG", "NSIA", "FAO")

elif key == (4, 3):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Domestic Revenue", "19.3% GDP", "Above 16.7% peer median")
    c2.metric("Off-Budget Grants", "10.1% GDP", "Down from 16.1% FY24")
    c3.metric("Dom. Capital Spend", "1.3% GDP", "< Half 2.9% peer median")
    c4.metric("Balance (excl. grants)", "-12.2% GDP", "Overall: -2.1% (no debt)")
    l, r = st.columns([1.2, 1.0])
    with l:
        st.markdown("**Government Money Flow (% of GDP, FY2026 Projection)**")
        st.graphviz_chart("""digraph{rankdir=LR;bgcolor=transparent;node[shape=box style="rounded,filled" fillcolor="#e6f4ee" fontname="Sans" fontsize=10];edge[color="#1d7359"];
        "Goods & Services Tax 4.0%"->"Pool (31.5% GDP)";"Trade Taxes 3.6%"->"Pool (31.5% GDP)";"Direct & Other Tax 4.1%"->"Pool (31.5% GDP)";
        "Non-Tax 7.5%"->"Pool (31.5% GDP)";"Grants 10.1%"->"Pool (31.5% GDP)";"Cash Deficit 2.1%"->"Pool (31.5% GDP)";
        "Pool (31.5% GDP)"->"Wages 12.2%";"Pool (31.5% GDP)"->"Off-Budget Donor 10.1%";"Pool (31.5% GDP)"->"Goods & Services 4.6%";
        "Pool (31.5% GDP)"->"Social Transfers 2.7%";"Pool (31.5% GDP)"->"Capital 1.3%";"Pool (31.5% GDP)"->"Other 0.6%";}""")
    with r:
        st.markdown("**On-Budget Spending by Sector (FY26 to Sep, %)**")
        bd = pd.DataFrame([("Security", 46.3), ("Education", 15.6), ("Infrastructure & Res.", 9.1), ("Governance", 8.6), ("Social Protection", 8.0), ("Economy & Private", 7.2), ("Health", 2.2), ("Agriculture", 1.1), ("Other", 2.0)], columns=["Sector", "Share (%)"])
        st.altair_chart(alt.Chart(bd).mark_bar(color="#114c3c", cornerRadiusEnd=5).encode(y=alt.Y("Sector:N", sort="-x", title=""), x="Share (%):Q", tooltip=["Sector", "Share (%)"]).properties(height=270), use_container_width=True)
    cite("WB_ADU", "WB_MON")

elif key == (4, 4):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("FY26 Exports", "$1.8B (7.6% GDP)", "-22% real volume")
    c2.metric("FY26 Imports", "$16.6B (72.1% GDP)", "Imports ~8× exports")
    c3.metric("Current Account", "-34.2% GDP", "~$7.9B gap")
    c4.metric("Iran + Central Asia", "97% imports", "Pakistan 20.1% → 0.3%")
    cl, cr = st.columns(2)
    with cl:
        sc = pd.DataFrame([("Cement imports", 143, "Replaced"), ("Finished medicines", 52, "Partial (+117% APIs)"), ("Dried fruit exports", 41, "Partial"), ("Fresh fruit exports", 9, "Severe Loss"), ("Vegetable exports", 0, "Severe Loss"), ("Capital goods imports", 0, "Iran Shock")], columns=["Product", "% Replaced", "Status"])
        st.altair_chart(alt.Chart(sc).mark_bar(cornerRadiusEnd=5).encode(y=alt.Y("Product:N", sort="-x", title=""), x="% Replaced:Q", color=alt.Color("Status:N", legend=alt.Legend(orient="bottom")), tooltip=["Product", "% Replaced", "Status"]).properties(height=260) + alt.Chart(pd.DataFrame({"x": [100]})).mark_rule(strokeDash=[4, 4], color="#222").encode(x="x:Q"), use_container_width=True)
    with cr.container(border=True):
        st.markdown("**Top Partners & Export Shifts (2026 YTD)**\n- **Buyers:** India **41.2%**, Uzbekistan **9.5%**, Iran **8.9%**, China **8.2%**, UAE **7.5%**, Türkiye **6.7%**, Pakistan **4.8%**.\n- **Suppliers:** Iran **34.0%**, China **14.2%**, UAE **10.6%**, Uzbekistan **9.3%**, Kazakhstan **7.3%**, Turkmenistan **5.8%**, Russia **4.3%**.\n- **Winners:** Dried figs ($96M), raisins ($69M), saffron ($43M), cotton ($94M), pharma APIs (+117%).\n- **Shock:** ~490,000 tons of fresh produce lost export outlets in 6 months.")
    cite("WB_ADU", "WB_MON", "NSIA")

elif key == (5, 1):
    w1, w2, w3, w4 = st.columns(4)
    w1.metric("Freshwater Lost", "-4.9B m³/yr", "119B m³ since 2003")
    w2.metric("IWRM Score", "12 / 100", "Lowest of 191 countries")
    w3.metric("WASH Disease Cost", "$630M / yr", "3.5% GDP (7,100 deaths)")
    w4.metric("Drought GDP Drag", "-0.23 pp / yr", "Up to -0.50 pp in South")
    ca, cb = st.columns(2)
    with ca:
        bm = BASIN_WATER_DF[["River Basin", "Low (m³/person/yr)", "High (m³/person/yr)"]].melt("River Basin", var_name="Estimate", value_name="m³")
        bc = alt.Chart(bm).mark_bar(cornerRadiusEnd=5).encode(y=alt.Y("River Basin:N", sort="-x", title=""), yOffset="Estimate:N", x=alt.X("m³:Q", title="m³ / person / year"), color=alt.Color("Estimate:N", scale=alt.Scale(range=["#c0392b", "#1d7359"]), legend=alt.Legend(orient="top")), tooltip=["River Basin", "Estimate", "m³"]).properties(height=260)
        st.altair_chart(bc + alt.Chart(pd.DataFrame({"x": [1700]})).mark_rule(strokeDash=[4, 4], color="#d9822b").encode(x="x:Q") + alt.Chart(pd.DataFrame({"x": [1000]})).mark_rule(strokeDash=[4, 4], color="#922b21").encode(x="x:Q"), use_container_width=True)
    with cb:
        wsh = pd.DataFrame([("Safely Managed WASH Need", 857, "Need"), ("WASH Disease Annual Cost", 630, "Cost of Inaction"), ("Universal Basic WASH Need", 164, "Need"), ("Fiscal/Donor Disease Treatment", 144, "Cost of Inaction"), ("2024 WASH Aid (ODA)", 26, "Current Funding")], columns=["Category", "US$M/yr", "Group"])
        st.altair_chart(alt.Chart(wsh).mark_bar(cornerRadiusEnd=5).encode(y=alt.Y("Category:N", sort="-x", title=""), x="US$M/yr:Q", color=alt.Color("Group:N", scale=alt.Scale(range=["#c0392b", "#2980b9", "#1d7359"]), legend=alt.Legend(orient="top")), tooltip=["Category", "US$M/yr", "Group"]).properties(height=260), use_container_width=True)
    st.dataframe(BASIN_WATER_DF, hide_index=True, use_container_width=True)
    cite("WB_ADU")

elif key == (5, 2):
    st.subheader("Qosh Tepa Canal — Interactive Scale Check")
    q1, q2, q3 = st.columns(3)
    q1.metric("Irrigated Land Target", "500–600k ha")
    q2.metric("Expected Jobs", "~200,000")
    q3.metric("Estimated Cost", "Up to $1.5B")
    gain = st.radio("Published academic annual output estimate:", ["$400M (GDP)", "$470M (Revenue low)", "$550M (Revenue high)"], horizontal=True)
    usd = {"$400M (GDP)": 400, "$470M (Revenue low)": 470, "$550M (Revenue high)": 550}[gain]
    r1, r2 = st.columns(2)
    r1.metric("Implied Level per Person / Yr", f"${usd / 50.4:.2f}")
    r2.metric("Share of FY26 Nominal GDP ($23.08B)", f"{usd / 23080:.1%}")
    st.warning("Low confidence: Academic estimates (not WB/ADB forecasts); revenue ≠ GDP, omits O&M costs, and downstream studies warn Uzbekistan could lose **0.7–6% of GDP** and ~250k jobs without water treaties.")
    st.dataframe(pd.DataFrame([("TAPI Gas Pipeline", "Herat section 52–92% (reports vary); Afghan gas targeted 2027", "Fuel & transit fees"), ("CASA-1000 Power Line", "Afghan section ~70%; finish projected Mar 2028", "Transit revenue & grid"), ("Trans-Afghan Railway", "Proposed (~$4.8B, 5+ yrs); Russia est. 8–15M t cargo/yr", "Cheaper trade & transit")], columns=["Project", "Status (Late 2026)", "Potential Benefit"]), hide_index=True, use_container_width=True)
    cite("WB_ADU")

elif key == (5, 3):
    st.subheader("Major Dams & Hydropower Potential")
    st.dataframe(pd.DataFrame([("Salma (Herat)", "Completed 2016", "42 MW", "~75,000 ha"), ("Kamal Khan (Nimroz)", "Inaugurated 2021", "~9 MW", "Up to 174,000 ha"), ("Shah wa Arus (Kabul)", "Reported complete", "1.2 MW", "2,700 ha"), ("Pashdan (Herat)", "Inaugurated 2025", "2 MW", "Sources conflict"), ("Kunar River Dams", "Proposed", ">2,000 MW", "Transboundary risk")], columns=["Dam", "Status", "Power", "Irrigation"]), hide_index=True, use_container_width=True)
    st.subheader("Five Critical Investment Gaps")
    st.dataframe(pd.DataFrame([("Electricity", "~80% imported (hydro = 71.7% domestic)", "Solar/hydro rehab & grid"), ("Private Business", "Private investment fell to 8% GDP", "Credit, power, stable trade"), ("Capital Goods", "Capital goods imports plunged 63% (Apr–Sep 26)", "Factory & cold-chain gear"), ("Agriculture Budget", "1.1% on-budget vs 37% GDP & 46% jobs", "Canals, karezes & seeds"), ("Water Storage", "48 m³/person (40× less than Central Asia)", "Desilt & rehab reservoirs first")], columns=["Sector", "Verified Gap", "Priority Investment"]), hide_index=True, use_container_width=True)
    cite("WB_ADU", "WB_MON")

elif key == (6, 1):
    cm1, cm2 = st.columns([1.15, 1.85])
    ind_labels = {"RealGDP_Growth": "Real GDP Growth (%)", "GDP_pc_Growth": "Real GDP per Capita Growth (%)", "CPI_Avg": "Consumer Price Inflation (%)", "RealGDP_pc_USD": "Real GDP per Capita (2015 US$)"}
    ind = cm1.selectbox("Indicator (10 yrs → next 2 yrs):", list(ind_labels), format_func=ind_labels.get)
    mod_labels = {"regime_weighted": "Regime-Weighted Damped Holt (Recommended)", "post_2022_trend": "Post-2022 Trend", "full_10yr_ols": "Naive 10-Yr OLS (Shows 2021 Skew)"}
    mod = cm2.radio("Statistical model:", list(mod_labels), horizontal=True, format_func=mod_labels.get)

    fit = fit_10yr_forecast(MACRO_HISTORY["Year"].values, MACRO_HISTORY[ind].values, mod)
    wb27, wb28 = float(WB_OFFICIAL_PROJ.loc[WB_OFFICIAL_PROJ["Year"] == 2027, ind].iloc[0]), float(WB_OFFICIAL_PROJ.loc[WB_OFFICIAL_PROJ["Year"] == 2028, ind].iloc[0])
    fmt = (lambda v: f"${v:,.0f}") if ind == "RealGDP_pc_USD" else (lambda v: f"{v:+.1f}%" if v < 0 else f"{v:.1f}%")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Model (2027)", fmt(fit["y27"]), f"80%: {fmt(fit['lo27'])} to {fmt(fit['hi27'])}", delta_color="off")
    c2.metric("Model (2028)", fmt(fit["y28"]), f"80%: {fmt(fit['lo28'])} to {fmt(fit['hi28'])}", delta_color="off")
    c3.metric("World Bank (2027)", fmt(wb27), f"vs Model: {wb27 - fit['y27']:+.1f}")
    c4.metric("World Bank (2028)", fmt(wb28), f"vs Model: {wb28 - fit['y28']:+.1f}")

    lv = float(MACRO_HISTORY[ind].iloc[-1])
    hp = MACRO_HISTORY[["Year", ind]].rename(columns={ind: "Value"}).assign(Series="10-Yr Real Data (FY17–26)")
    sp = pd.DataFrame([{"Year": 2026, "Value": lv}, {"Year": 2027, "Value": fit["y27"]}, {"Year": 2028, "Value": fit["y28"]}]).assign(Series="Statistical Model")
    wp = pd.DataFrame([{"Year": 2026, "Value": lv}, {"Year": 2027, "Value": wb27}, {"Year": 2028, "Value": wb28}]).assign(Series="World Bank Baseline")
    allp = pd.concat([hp, sp, wp], ignore_index=True)
    if ind == "RealGDP_Growth": allp = pd.concat([allp, pd.DataFrame([{"Year": 2027, "Value": 2.2, "Series": "ADB (Dec 2026)"}])], ignore_index=True)
    elif ind == "CPI_Avg": allp = pd.concat([allp, pd.DataFrame([{"Year": 2027, "Value": 8.0, "Series": "ADB (Dec 2026)"}])], ignore_index=True)
    bdf = pd.DataFrame([{"Year": 2026, "Low": lv, "High": lv}, {"Year": 2027, "Low": fit["lo27"], "High": fit["hi27"]}, {"Year": 2028, "Low": fit["lo28"], "High": fit["hi28"]}])
    st.altair_chart(alt.Chart(bdf).mark_area(opacity=0.18, color="#d9822b").encode(x="Year:O", y="Low:Q", y2="High:Q") +
                    alt.Chart(allp).mark_line(point=alt.OverlayMarkDef(size=65), strokeWidth=2.8).encode(x="Year:O", y=alt.Y("Value:Q", title=ind_labels[ind]), color=alt.Color("Series:N", legend=alt.Legend(orient="top")), strokeDash=alt.condition(alt.datum.Series == "10-Yr Real Data (FY17–26)", alt.value([1, 0]), alt.value([5, 4])), tooltip=["Year", "Series", alt.Tooltip("Value:Q", format=".2f")]).properties(height=340), use_container_width=True)

    with st.expander("🧮 Click to inspect exact 10-year calculation, year-by-year trace & video"):
        p = fit["params"]
        if mod == "regime_weighted":
            st.markdown(f"**Damped Holt** (`α={p['alpha']}`, `β={p['beta']}`, `φ={p['phi']}`, Shock Guard `|err|>{p['shock_thresh']:.0f}` → `T×0.30`):")
            st.latex(rf"\hat{{y}}_t=L_{{t-1}}+{p['phi']}T_{{t-1}},\quad L_t={p['alpha']}y_t+{1-p['alpha']:.2f}\hat{{y}}_t,\quad T_t={p['beta']}(L_t-L_{{t-1}})+{1-p['beta']:.2f}({p['phi']}T_{{t-1}})")
            st.latex(rf"\text{{2027}}={p['L_2026']}+{p['phi']}({p['T_2026']:+.2f})=\mathbf{{{fit['y27']}}},\qquad \text{{2028}}={p['L_2026']}+({p['phi']}+{p['phi']}^2)({p['T_2026']:+.2f})=\mathbf{{{fit['y28']}}}")
        elif mod == "post_2022_trend":
            st.markdown(f"**Post-2022 Trend:** Raw slope `{p['raw_slope']:+.3f}` → Damped `{p['damped_slope']:+.3f}` → 2027=**`{fit['y27']}`**, 2028=**`{fit['y28']}`**, `σ={fit['std']}`.")
        else:
            st.markdown(f"**Naive 10-Yr OLS:** `y = {p['intercept']:,.2f} + ({p['slope']:+.4f})×Year` → 2027=**`{fit['y27']}`**, 2028=**`{fit['y28']}`**, `σ={fit['std']}`.")
        st.dataframe(fit["trace_df"], hide_index=True, use_container_width=True)
        st.divider()
        show_video("holt")

    with st.expander("📋 View & Download 10-Year Historical Dataset (FY2017–FY2026)"):
        st.dataframe(MACRO_HISTORY, hide_index=True, use_container_width=True)
        st.download_button("📥 Download 10-Yr Dataset (CSV)", MACRO_HISTORY.to_csv(index=False), "afghanistan_10yr_macro.csv", mime="text/csv")
    cite("WB_ADU", "ADB", "FPP_BOOK")

elif key == (6, 2):
    p1, p2, p3 = st.columns(3)
    o_an = ["World Bank Baseline", "ADB Cautious Baseline", "10-Yr Statistical Trend"]
    o_bo = ["Closed (Baseline)", "Partial Reopen", "Full Reopen"]
    o_we = ["Severe Drought (like FY25)", "Below Normal / High Urea Cost", "Normal Harvest (Baseline)", "Strong Harvest + Irrigation"]
    o_co = ["Stable (Baseline)", "Moderate Friction", "Severe Disruption (Iran / North Rail)"]
    o_ai = ["Steep Aid Cut (-30%)", "Gradual Decline (Baseline)", "Stabilized Aid"]
    o_re = ["Status Quo (Baseline)", "Canal Rehab + SME Finance", "Broad Reform (+Women's Work & Water)"]
    st.session_state.sc_anchor = p1.selectbox("Baseline Anchor", o_an, index=o_an.index(st.session_state.sc_anchor))
    st.session_state.sc_border = p2.selectbox("Pakistan Border", o_bo, index=o_bo.index(st.session_state.sc_border))
    st.session_state.sc_weather = p3.selectbox("2027–28 Harvest", o_we, index=o_we.index(st.session_state.sc_weather))
    p4, p5, p6 = st.columns(3)
    st.session_state.sc_corridor = p4.selectbox("Iran / North Corridors", o_co, index=o_co.index(st.session_state.sc_corridor))
    st.session_state.sc_returnees = p5.slider("Returnees / Yr (M)", 0.2, 2.0, float(st.session_state.sc_returnees), 0.1)
    st.session_state.sc_aid = p6.selectbox("External Aid", o_ai, index=o_ai.index(st.session_state.sc_aid))
    st.session_state.sc_reform = st.radio("Domestic Reforms:", o_re, index=o_re.index(st.session_state.sc_reform), horizontal=True)

    sdf, det = simulate_2yr(st.session_state.sc_border, st.session_state.sc_weather, st.session_state.sc_corridor, st.session_state.sc_returnees, st.session_state.sc_aid, st.session_state.sc_reform, st.session_state.sc_anchor, details=True)
    y27, y28 = sdf.iloc[0], sdf.iloc[1]
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("2027 Real GDP", f"{y27['RealGDP_Growth']:.1f}%", f"vs WB 3.3% ({y27['RealGDP_Growth']-3.3:+.1f} pp)")
    k2.metric("2028 Real GDP", f"{y28['RealGDP_Growth']:.1f}%", f"vs WB 3.5% ({y28['RealGDP_Growth']-3.5:+.1f} pp)")
    k3.metric("2027 Per-Capita", f"{y27['GDP_pc_Growth']:+.1f}%", f"Level: ${y27['RealGDP_pc_USD']:.0f}")
    k4.metric("2027–28 Avg CPI", f"{(y27['CPI_Avg']+y28['CPI_Avg'])/2:.1f}%", f"2027: {y27['CPI_Avg']:.1f}%")
    k5.metric("Est. Hunger (2027)", f"{y27['Hunger_M']:.1f}M", f"vs 19.2M ({y27['Hunger_M']-19.2:+.1f}M)", delta_color="inverse")

    comb = pd.concat([MACRO_HISTORY[["Year", "RealGDP_pc_USD"]].assign(Path="10-Yr History"), pd.concat([pd.DataFrame([{"Year": 2026, "RealGDP_pc_USD": 342.1}]), WB_OFFICIAL_PROJ[["Year", "RealGDP_pc_USD"]]]).assign(Path="WB Baseline"), pd.concat([pd.DataFrame([{"Year": 2026, "RealGDP_pc_USD": 342.1}]), sdf[["Year", "RealGDP_pc_USD"]]]).assign(Path="Your Scenario")], ignore_index=True)
    st.altair_chart(alt.Chart(comb).mark_line(point=True, strokeWidth=3).encode(x="Year:O", y=alt.Y("RealGDP_pc_USD:Q", title="Real GDP/Person (2015 US$)", scale=alt.Scale(zero=False)), color=alt.Color("Path:N", scale=alt.Scale(range=["#5d6d7e", "#1d7359", "#d9822b"]), legend=alt.Legend(orient="top")), tooltip=["Year", "Path", alt.Tooltip("RealGDP_pc_USD:Q", format="$.1f")]).properties(height=290), use_container_width=True)

    st.markdown("#### 💵 Live Personal Wallet Impact")
    pw1, pw2 = st.columns([1.15, 2.85])
    st.session_state.wallet_base = pw1.number_input(f"2025 Income ({st.session_state.wallet_unit}):", 1.0, 1_000_000.0, float(st.session_state.wallet_base), 10.0, key="w_s62")
    w0, wu = float(st.session_state.wallet_base), st.session_state.wallet_unit
    w26, w27, w28 = w0 * 0.967, w0 * 0.967 * (1 + y27["GDP_pc_Growth"] / 100), w0 * 0.967 * (1 + y27["GDP_pc_Growth"] / 100) * (1 + y28["GDP_pc_Growth"] / 100)
    wm1, wm2, wm3, wm4 = pw2.columns(4)
    wm1.metric("2025 Start", fmt_w(w0, wu))
    wm2.metric("2026 (-3.3%)", fmt_w(w26, wu), f"{w26 - w0:+.2f}")
    wm3.metric(f"2027 ({y27['GDP_pc_Growth']:+.1f}%)", fmt_w(w27, wu), f"{w27 - w0:+.2f} vs 2025")
    wm4.metric(f"2028 ({y28['GDP_pc_Growth']:+.1f}%)", fmt_w(w28, wu), f"{w28 - w0:+.2f} vs 2025")

    with st.expander("🧮 Click to see every step of your 2027–2028 scenario & wallet math"):
        st.dataframe(det["attr"], hide_index=True, use_container_width=True)
        st.markdown(f"**Population:** `50.4M → {det['pop27']:.2f}M (+{det['pgr27']:.2f}%) → {det['pop28']:.2f}M (+{det['pgr28']:.2f}%)`. Extra returnees use WB `0.44` elasticity.")
        st.latex(rf"\text{{PC}}_{{2027}}=\frac{{\${det['rgdp27']:,.1f}\text{{M}}}}{{{det['pop27']:.2f}\text{{M}}}}=\mathbf{{\${det['pc27']:.2f}}}\;({det['pcg27']:+.2f}\%),\quad \text{{PC}}_{{2028}}=\frac{{\${det['rgdp28']:,.1f}\text{{M}}}}{{{det['pop28']:.2f}\text{{M}}}}=\mathbf{{\${det['pc28']:.2f}}}\;({det['pcg28']:+.2f}\%)")
        st.markdown(f"**Wallet Compounding:** `{w0:,.2f} × 0.967 = {w26:,.2f}` (2026) → `× {1 + y27['GDP_pc_Growth']/100:.4f} = {w27:,.2f}` (2027) → `× {1 + y28['GDP_pc_Growth']/100:.4f} = {w28:,.2f}` (2028).")
    cite("WB_ADU", "ADB")

elif key == (6, 3):
    if st.button("🔄 Refresh Live World Bank Open Data API"):
        fetch_wb_live.clear()
    rows, series, stamp = [], {}, None
    with st.spinner("Connecting to World Bank API…"):
        for lbl, (code, hb) in LIVE_INDICATORS.items():
            try:
                dfa, stamp = fetch_wb_live(code)
                if dfa.empty or "Afghanistan" not in dfa["Country"].values: continue
                lat = dfa.sort_values("Year").groupby("Country").tail(1).set_index("Country")
                af, pm = lat.loc["Afghanistan"], lat.drop("Afghanistan")["Value"].median()
                if pd.isna(pm): continue
                series[lbl] = dfa
                ver = "⚪ Older" if int(af["Year"]) < datetime.now().year - 4 else ("🟢 Above peers" if (af["Value"] > pm) == hb else "🔴 Below peers")
                rows.append({"Indicator": lbl, "Position": ver, "Afghanistan": round(float(af["Value"]), 1), "AFG Year": int(af["Year"]), "Regional Median": round(float(pm), 1)})
            except Exception:
                continue
    if rows:
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        st.caption(f"Live World Bank API fetched {stamp}.")
        pi = st.selectbox("Inspect 10-year peer trend:", list(series))
        pc = st.multiselect("Countries:", list(PEERS.values()), default=["Afghanistan", "Pakistan", "Uzbekistan", "Tajikistan"])
        dp = series[pi]
        dp = dp[dp["Country"].isin(pc)]
        if not dp.empty:
            st.altair_chart(alt.Chart(dp).mark_line(point=True, strokeWidth=2.6).encode(x="Year:O", y=alt.Y("Value:Q", title=pi), color=alt.Color("Country:N", legend=alt.Legend(orient="top")), tooltip=["Year", "Country", alt.Tooltip("Value:Q", format=".2f")]).properties(height=300), use_container_width=True)
    else:
        st.warning("Live World Bank API is currently unreachable. All other steps remain active using verified 2026 datasets.")

elif key == (7, 1):
    sn = simulate_2yr(st.session_state.sc_border, st.session_state.sc_weather, st.session_state.sc_corridor, st.session_state.sc_returnees, st.session_state.sc_aid, st.session_state.sc_reform, st.session_state.sc_anchor)
    y27, y28 = sn.iloc[0], sn.iloc[1]
    w0, wu = float(st.session_state.wallet_base), st.session_state.wallet_unit
    w26, w27, w28 = w0 * 0.967, w0 * 0.967 * (1 + y27["GDP_pc_Growth"] / 100), w0 * 0.967 * (1 + y27["GDP_pc_Growth"] / 100) * (1 + y28["GDP_pc_Growth"] / 100)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("2027–28 Real GDP", f"{y27['RealGDP_Growth']:.1f}% → {y28['RealGDP_Growth']:.1f}%")
    m2.metric("2027–28 Per-Capita", f"{y27['GDP_pc_Growth']:+.1f}% → {y28['GDP_pc_Growth']:+.1f}%")
    m3.metric("2027–28 Avg CPI", f"{y27['CPI_Avg']:.1f}% → {y28['CPI_Avg']:.1f}%")
    m4.metric("Est. Winter Hunger", f"{y27['Hunger_M']:.1f}M → {y28['Hunger_M']:.1f}M")
    with st.container(border=True):
        st.markdown("#### 💵 Personal Wallet Trajectory Under Your Active Scenario")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("2025 Start", fmt_w(w0, wu))
        c2.metric("2026 (-3.3%)", fmt_w(w26, wu), f"{w26 - w0:+.2f}")
        c3.metric("2027 Projected", fmt_w(w27, wu), f"{w27 - w0:+.2f} vs 2025")
        c4.metric("2028 Projected", fmt_w(w28, wu), f"{w28 - w0:+.2f} vs 2025")
        st.caption(f"Step 6.2 Assumptions: Anchor=**{st.session_state.sc_anchor}** · Border=**{st.session_state.sc_border}** · Harvest=**{st.session_state.sc_weather}** · Corridors=**{st.session_state.sc_corridor}** · Returnees=**{st.session_state.sc_returnees:.1f}M/yr** · Aid=**{st.session_state.sc_aid}** · Reform=**{st.session_state.sc_reform}**")
    st.info("👉 Click **Next: 7.2 Urgency × Feasibility Matrix** to filter concrete decisions backed by this outlook.")

elif key == (7, 2):
    f1, f2, f3 = st.columns(3)
    pq = f1.selectbox("Sequencing Quadrant (WB)", ["All", "Deliver & Scale", "Prepare & De-Risk", "Build the Platform", "Appraise for Later"])
    orole = f2.toggle(f"Only actions led by '{role}'", value=False)
    ph = f3.selectbox("Time Horizon", ["All", "Immediate", "Near-Term", "Medium-Term", "Long-Term"])
    pdf = pd.DataFrame(DECISION_ACTIONS, columns=["Priority", "Domain", "Horizon", "Quadrant", "Evidence", "Recommended Decision", "Primary Lead", "KPI"])
    sh = pdf.copy()
    if pq != "All": sh = sh[sh["Quadrant"] == pq]
    if orole: sh = sh[sh["Primary Lead"] == role]
    if ph != "All": sh = sh[sh["Horizon"].str.contains(ph, case=False)]
    qc = {"Deliver & Scale": "🟢", "Prepare & De-Risk": "🟠", "Build the Platform": "🔵", "Appraise for Later": "⚪"}
    if sh.empty:
        st.info("No actions match this filter. Turn off the role toggle or pick 'All'.")
    else:
        for _, r in sh.iterrows():
            with st.expander(f"{qc.get(r['Quadrant'], '')} **{r['Priority']}** ({r['Quadrant']} · {r['Horizon']})"):
                st.markdown(f"**Evidence:** {r['Evidence']}\n\n**Decision:** {r['Recommended Decision']}\n\n**Lead:** {r['Primary Lead']} | **KPI:** `{r['KPI']}`")
    st.download_button("📊 Download Filtered Action Matrix (CSV)", sh.to_csv(index=False), "afghanistan_action_matrix.csv", mime="text/csv")
    st.info("👉 Click **Next: 7.3 Calculation Videos & Export** to watch methodology videos and download your complete brief.")

elif key == (7, 3):
    sn = simulate_2yr(st.session_state.sc_border, st.session_state.sc_weather, st.session_state.sc_corridor, st.session_state.sc_returnees, st.session_state.sc_aid, st.session_state.sc_reform, st.session_state.sc_anchor)
    y27, y28 = sn.iloc[0], sn.iloc[1]
    w0, wu = float(st.session_state.wallet_base), st.session_state.wallet_unit
    w26, w27, w28 = w0 * 0.967, w0 * 0.967 * (1 + y27["GDP_pc_Growth"] / 100), w0 * 0.967 * (1 + y27["GDP_pc_Growth"] / 100) * (1 + y28["GDP_pc_Growth"] / 100)

    st.subheader("1. Calculation Video Library")
    vmap = {"GDP per Capita (-3.3%)": "gdp_pc", "Real vs. Nominal GDP": "real_nom", "Inflation & Wallet Power": "inflation", "10-Yr Damped Holt Forecast": "holt"}
    vc = st.segmented_control("Choose a calculation topic:", list(vmap), default="GDP per Capita (-3.3%)")
    with st.container(border=True):
        show_video(vmap[vc or "GDP per Capita (-3.3%)"])

    st.subheader("2. Complete Official Source & Methodology Directory")
    st.dataframe(pd.DataFrame([{"Reference": n, "Direct URL": u} for n, u in SOURCES.values()]), hide_index=True, use_container_width=True, column_config={"Direct URL": st.column_config.LinkColumn("Open Source", display_text="Open link")})

    st.subheader("3. Download Executive Brief & Datasets")
    pall = pd.DataFrame(DECISION_ACTIONS, columns=["Priority", "Domain", "Horizon", "Quadrant", "Evidence", "Recommended Decision", "Primary Lead", "KPI"])
    brief = (
        f"# Afghanistan Economy — Data-Driven Decision Brief\nGenerated: {datetime.now().strftime('%d %b %Y %H:%M')} | Lens: {role}\n\n"
        f"## Executive Diagnosis (Verified Dec 2026)\n"
        f"- Real GDP grew 3.0% (Services 46.3%, Agriculture 37.0%, Industry 16.7%), while population grew 6.6%, cutting Real GDP per person by 3.3% to $342.\n"
        f"- Manufacturing = 55.9% of Industry GVA (NSIA Dec 2025). Agriculture returns led by Horticulture (34% of Agri GDP, $667M dried fruit), Medicinal Plants ($136.9M), Saffron ($43M), Cotton ($94M).\n"
        f"- Hunger: 15.9M post-harvest → 19.2M projected winter 2026–27 (IPC). Freshwater loss: -4.9B m3/yr (World Bank).\n\n"
        f"## Your 2027–2028 Forecast (Step 6.2)\n"
        f"- FY27: Real GDP {y27['RealGDP_Growth']:.1f}%, Per-Capita {y27['GDP_pc_Growth']:+.1f}% (${y27['RealGDP_pc_USD']:.0f}), CPI {y27['CPI_Avg']:.1f}%, Hunger {y27['Hunger_M']:.1f}M\n"
        f"- FY28: Real GDP {y28['RealGDP_Growth']:.1f}%, Per-Capita {y28['GDP_pc_Growth']:+.1f}% (${y28['RealGDP_pc_USD']:.0f}), CPI {y28['CPI_Avg']:.1f}%, Hunger {y28['Hunger_M']:.1f}M\n"
        f"- Personal Wallet ({wu}): {fmt_w(w0, wu)} (2025) -> {fmt_w(w26, wu)} (2026) -> {fmt_w(w27, wu)} (2027) -> {fmt_w(w28, wu)} (2028)\n\n"
        f"## Priority Decisions\n" + "\n".join(f"- [{r['Quadrant']} | {r['Horizon']}] {r['Priority']}: {r['Recommended Decision']} (KPI: {r['KPI']})" for _, r in pall.iterrows())
    )
    d1, d2, d3 = st.columns(3)
    d1.download_button("📄 Executive Brief (.md)", brief, "afghanistan_decision_brief.md", mime="text/markdown", use_container_width=True)
    d2.download_button("📊 Action Matrix (.csv)", pall.to_csv(index=False), "afghanistan_action_matrix.csv", mime="text/csv", use_container_width=True)
    d3.download_button("🌾 Agri & Water Data (.csv)", AGRI_ITEMS_WATER.to_csv(index=False), "afghanistan_agri_water.csv", mime="text/csv", use_container_width=True)

st.divider()
nav_bar("bottom")
