# Afghanistan Economy — Guided Real-World Data & Decision Dashboard (v2)
# ----------------------------------------------------------------------
# Synthesizes 10 years of real-world data (FY2017-FY2026) from 10+ institutions:
#   - World Bank (Afghanistan Development Update, Nov 2026; Spring ADU May 2026; Fall ADU 2024; Economic Monitor Sep 2026)
#   - National Statistics & Information Authority (NSIA, Constant-Price GDP by Activity Dec 2025 & H1 1405 Trade)
#   - Asian Development Bank (ADO, Dec 2026)
#   - UNDP (Socioeconomic Review, May 2026)
#   - IPC (Acute Food Insecurity Analysis, Sep/Oct 2026)
#   - WFP (VAM Market Monitoring & Emergency Update, Dec 2026)
#   - UN OCHA (HNRP 2027, Dec 2026)
#   - UNHCR & IOM (Operational Data Portal, Nov 2026)
#   - FAO / USDA / MAIL (Wheat Report 1405 & NCADPP Agriculture Value Breakdown)
#   - OEC (Revealed Comparative Advantage Export Specialization)
#
# Features:
#   - Full 7-Step, 20-Sub-Step Guided Decision Tour (seamless Next / Previous through every step & sub-step)
#   - Deep real-world sub-sector GDP breakdown (Services, Industry, Agriculture crops, growing regions & basin water levels)
#   - Personal Wallet Calculator synced across Steps 1, 6, and 7
#   - Click-to-inspect live math formulas, year-by-year traces, methodology links & embedded explainer videos
#   - Live World Bank Open Data API regional peer comparison
#
# Run locally (or rename to app.py on Streamlit Community Cloud):
#     streamlit run app-v2.py

from datetime import datetime
import altair as alt
import numpy as np
import pandas as pd
import requests
import streamlit as st

# ---------------------------------------------------------------------------
# 1. PAGE CONFIG & CLEAN EXECUTIVE UI THEME
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Afghanistan Economy — Guided Decision Dashboard",
    page_icon="🇦🇫",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

.block-container {
    padding-top: 1.4rem;
    padding-bottom: 2.5rem;
    max-width: 1280px;
}

.hero-card {
    background: linear-gradient(130deg, #072721 0%, #114c3c 55%, #1d7359 100%);
    color: #ffffff;
    border-radius: 18px;
    padding: 22px 28px;
    margin-bottom: 14px;
    box-shadow: 0 8px 24px rgba(7, 39, 33, 0.14);
}
.hero-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 6px;
}
.hero-pill {
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.25);
    color: #e9f7f1;
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.02em;
}
.hero-card h1 {
    color: #ffffff;
    margin: 0;
    font-size: 1.78rem;
    font-weight: 700;
    line-height: 1.22;
}
.hero-card p {
    margin: 7px 0 0;
    color: #dff2e9;
    font-size: 0.98rem;
    line-height: 1.45;
}

.step-header {
    background: linear-gradient(90deg, #f3f9f6 0%, #fbfdfc 100%);
    border: 1px solid #d5e6de;
    border-left: 5px solid #1d7359;
    border-radius: 12px;
    padding: 14px 18px;
    margin: 8px 0 12px 0;
}
.step-kicker {
    font-size: 0.76rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #1d7359;
    margin-bottom: 3px;
}
.step-header h3 {
    margin: 0;
    color: #0b2f28;
    font-size: 1.18rem;
    font-weight: 700;
}
.step-header p {
    margin: 4px 0 0;
    color: #355049;
    font-size: 0.93rem;
}

.role-banner {
    background: #fffaf0;
    border: 1px solid #f0d7a7;
    border-left: 4px solid #d9822b;
    border-radius: 10px;
    padding: 10px 14px;
    margin-bottom: 16px;
    font-size: 0.91rem;
    color: #4f340e;
}

[data-testid="stMetric"] {
    border: 1px solid rgba(130, 168, 154, 0.32);
    border-radius: 14px;
    padding: 13px 16px;
    background: rgba(255, 255, 255, 0.04);
    box-shadow: 0 1px 4px rgba(10, 40, 34, 0.04);
}
[data-testid="stMetricLabel"] {
    font-weight: 600;
    font-size: 0.84rem;
}
[data-testid="stMetricValue"] {
    color: #147a5b;
    font-weight: 700;
}
</style>
""")

# ---------------------------------------------------------------------------
# 2. VERIFIED REAL-WORLD SOURCES, CALCULATION GUIDES & VIDEO LIBRARY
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
    "IMF_AFG": ("IMF DSBB: Afghanistan National Accounts Method", "https://dsbb.imf.org/egdds/dqaf-base/country/AFG/category/NAG00"),
    "FED_INF": ("St. Louis Fed: Money & Inflation Explained", "https://www.stlouisfed.org/education/feducation-video-series/money-and-inflation-explained"),
    "FPP_BOOK": ("Hyndman & Athanasopoulos: Forecasting (Damped Holt)", "https://otexts.com/fpp2/"),
}

# Verified Educational Videos & Guides Explaining Every Calculation in This Dashboard
LEARNING_VIDEOS = {
    "gdp_per_capita": {
        "title": "Real GDP Per Capita & Standard of Living (Marginal Revolution University)",
        "url": "https://www.youtube.com/watch?v=aWtoAwsStqM",
        "guide_key": "IMF_GDP",
        "summary": "Explains why dividing inflation-adjusted GDP by population is the core yardstick of living standards—and why rising GDP can still leave people poorer when population grows faster.",
    },
    "real_vs_nominal": {
        "title": "Real vs. Nominal GDP & Inflation Adjustment (Federal Reserve Bank of St. Louis)",
        "url": "https://www.youtube.com/watch?v=TW_zfbbOu9k",
        "guide_key": "IMF_GDP",
        "summary": "Shows step-by-step how constant-price ('real') GDP strips out price increases so you measure actual production and buying power, not inflation.",
    },
    "inflation_power": {
        "title": "Inflation & Purchasing Power Explained (Marginal Revolution University)",
        "url": "https://www.youtube.com/watch?v=RYf362ZyhKs",
        "guide_key": "FED_INF",
        "summary": "Walks through how rising prices erode flat cash wages (why 200 in flat cash drops to 186.92 real value under 7% inflation).",
    },
    "holt_damped": {
        "title": "Exponential Smoothing: SES, Holt-Linear & Damped Trend Forecasting (Prof. Pedram Jahangiry)",
        "url": "https://www.youtube.com/watch?v=NOgF1k16_oM",
        "guide_key": "FPP_BOOK",
        "summary": "Explains the exact Level (L), Trend (T), and Damping (φ) equations used in Step 6.1 to forecast FY2027–FY2028 from 10 years of historical data without over-extrapolating.",
    },
}

TRUST_ICON = {"Stronger": "🟢", "Moderate": "🟡", "Forecast": "🟠"}
TRUST_WHY = {
    "Stronger": "Recorded transactions (customs, fiscal accounts, border counts). Still misses informal/smuggled flows.",
    "Moderate": "Survey, satellite, or model estimate. True value may differ due to data constraints.",
    "Forecast": "Forward projection. Sensitive to weather, border closures, aid cuts, and returnee waves.",
}

# 10-Year Real-World Historical Macro Dataset (FY2017-FY2026) + WB Baseline (FY2027-FY2028)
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
], columns=[
    "Year", "Type", "RealGDP_Growth", "GDP_pc_Growth", "RealGDP_2015USD_M", "NomGDP_USD_M",
    "Pop_M", "RealGDP_pc_USD", "CPI_Avg", "Agri_Gr", "Ind_Gr", "Serv_Gr",
    "DomRev_GDP", "Grants_GDP", "CapExp_GDP", "CurrAcct_GDP", "TradeBal_GDP", "ExRate_AFN"
])

WB_OFFICIAL_PROJ = pd.DataFrame([
    (2027, "WB Baseline", 3.3, 0.6, 17811, 24755, 51.8, 344, 5.0, 3.2, 4.0, 3.1, 20.3, 8.4, 1.3, -34.5, -63.4),
    (2028, "WB Baseline", 3.5, 0.8, 18429, 25792, 53.1, 347, 5.0, 3.2, 3.0, 4.1, 21.3, 7.1, 1.4, -36.2, -64.1),
], columns=[
    "Year", "Type", "RealGDP_Growth", "GDP_pc_Growth", "RealGDP_2015USD_M", "NomGDP_USD_M",
    "Pop_M", "RealGDP_pc_USD", "CPI_Avg", "Agri_Gr", "Ind_Gr", "Serv_Gr",
    "DomRev_GDP", "Grants_GDP", "CapExp_GDP", "CurrAcct_GDP", "TradeBal_GDP"
])

# ---------------------------------------------------------------------------
# REAL-WORLD SUB-SECTORAL GDP DATA (NSIA DEC 2025 CONSTANT AFN + WORLD BANK ADU)
# ---------------------------------------------------------------------------
# NSIA constant-price Gross Value Added (Dec 2025 via Trading Economics):
#   Agriculture = 399,164M AFN | Industry = 165,012M AFN (Mfg 92,212 + Mining 25,141 + Utilities 24,938 + Construction 22,721)
#   Services = 467,701M AFN (Transport, Storage & Comm = 51,941M AFN; Other Services incl. Trade, Public Admin, Real Estate, Finance = 415,760M AFN)
#   Total GVA = 1,031,877M AFN
NSIA_INDUSTRY_SUB = pd.DataFrame([
    {
        "Sub-Industry": "Manufacturing",
        "NSIA Real Output (AFN M)": 92212,
        "% of Industry": round(92212 / 165012 * 100, 1),
        "% of Total GVA": round(92212 / 1031877 * 100, 1),
        "Key Real-World Drivers (WB / NSIA)": "Food & beverage processing, textiles/carpets, cement, soap, and booming local pharma formulation (API input imports +117% in Apr–Sep 2026).",
        "Source": "NSIA (Dec 2025) & WB ADU (Nov 2026)",
    },
    {
        "Sub-Industry": "Mining & Quarrying",
        "NSIA Real Output (AFN M)": 25141,
        "% of Industry": round(25141 / 165012 * 100, 1),
        "% of Total GVA": round(25141 / 1031877 * 100, 1),
        "Key Real-World Drivers (WB / NSIA)": "Coal (exports to Pakistan ceased in FY26), gold, gemstones, lead & zinc ores. Resilient in FY26 via domestic demand & precious stones.",
        "Source": "NSIA (Dec 2025) & WB ADU (Nov 2026)",
    },
    {
        "Sub-Industry": "Utilities (Electricity, Gas & Water)",
        "NSIA Real Output (AFN M)": 24938,
        "% of Industry": round(24938 / 165012 * 100, 1),
        "% of Total GVA": round(24938 / 1031877 * 100, 1),
        "Key Real-World Drivers (WB / NSIA)": "71.7% of domestic electricity generation is hydropower; ~80% of total power is imported; solar capacity expanding (+5% sector growth in FY23/24).",
        "Source": "NSIA (Dec 2025) & WB ADU (Nov 2026)",
    },
    {
        "Sub-Industry": "Construction",
        "NSIA Real Output (AFN M)": 22721,
        "% of Industry": round(22721 / 165012 * 100, 1),
        "% of Total GVA": round(22721 / 1031877 * 100, 1),
        "Key Real-World Drivers (WB / NSIA)": "Shrank >40% post-2019, then led Industry's +7.0% FY26 rebound via returnee housing demand & public works (cement imports +17.2% to 3.39M t).",
        "Source": "NSIA (Dec 2025) & WB ADU (Nov 2026)",
    },
])

SERVICES_SUB_EVIDENCE = pd.DataFrame([
    {
        "Service Sub-Sector": "Wholesale & Retail Trade",
        "Real-World Scale / Share": "Largest private service (~19% of non-farm activity; +17.9% in FY23/24)",
        "FY2026 Direction": "🔴 Pressured",
        "Real-World Detail (WB / NSIA)": "Domestic bazaars, cross-border import distribution ($16.6B imports), and transit trade; 60% of informal firms resell goods. Hit by border rerouting costs.",
        "Source": "World Bank Spring/Fall ADU (2024–2026)",
    },
    {
        "Service Sub-Sector": "Government & Public Administration",
        "Real-World Scale / Share": "Public wage bill alone = 12.2% of nominal GDP (FY26)",
        "FY2026 Direction": "🟡 Steady (cash-capped)",
        "Real-World Detail (WB / NSIA)": "Security accounts for 46.3% of on-budget spending, education 15.6%, governance 8.6%. Paid digitally via bank accounts; real wages restrained.",
        "Source": "World Bank ADU (Nov 2026, MoF data)",
    },
    {
        "Service Sub-Sector": "Transport, Storage & Communications",
        "Real-World Scale / Share": "51,941M AFN constant GVA (11.1% of Services / 5.0% of Total GVA)",
        "FY2026 Direction": "🔴 Contracted",
        "Real-World Detail (WB / NSIA)": "Trucking, air cargo (+65% air exports to $183M), warehousing & telecom. Directly hit by Pakistan border closure and Middle East freight/insurance spikes.",
        "Source": "NSIA (Dec 2025) & WB ADU (Nov 2026)",
    },
    {
        "Service Sub-Sector": "Real Estate, Housing & Hospitality",
        "Real-World Scale / Share": "Part of 415,760M AFN non-transport services (hotels/restaurants +1.6% in FY23/24)",
        "FY2026 Direction": "🟡 Mixed (high rents)",
        "Real-World Detail (WB / NSIA)": "Mass returns (>6M since 2023–24) pushed up urban housing rents from late 2024, lifting non-food inflation (+7.4% YoY in Sep 2026) despite low investment.",
        "Source": "World Bank ADU (Nov 2026) & NSIA",
    },
    {
        "Service Sub-Sector": "Education & Health Services",
        "Real-World Scale / Share": "On-budget: Education 15.6%, Health 2.2% (heavy off-budget donor reliance)",
        "FY2026 Direction": "🔴 Contracting",
        "Real-World Detail (WB / NSIA)": "Contracted (-9.3% education, -3.1% health in FY23/24); aid cuts hit 440+ clinics (UNDP) and female schooling bans shrink future human capital.",
        "Source": "World Bank ADU (2024–2026) & UNDP (2026)",
    },
    {
        "Service Sub-Sector": "Finance, Insurance & Microfinance",
        "Real-World Scale / Share": "Tiny share of GDP (total banking assets $3.54B; <10% adults banked)",
        "FY2026 Direction": "🟡 Cash-heavy / Microfinance +50%",
        "Real-World Detail (WB / NSIA)": "Traditional lending stalled (27% NPLs), while Islamic microfinance grew nearly +50% YoY to 72,000+ active clients ($77M portfolio) across 26 provinces.",
        "Source": "World Bank ADU (Nov 2026, DAB data)",
    },
])

# ---------------------------------------------------------------------------
# REAL-WORLD AGRICULTURE CROP RETURNS, GROWING PROVINCES & BASIN WATER LEVELS
# ---------------------------------------------------------------------------
AGRI_ITEMS_WATER = pd.DataFrame([
    {
        "Product / Sub-Sector": "Wheat & Cereals (Staple Backbone)",
        "GDP / Economic Return (Real Data)": "5.15M tons harvested in 2026 (+13.4% YoY; 4.52M t irrigated @ 3.4 t/ha, 0.63M t rainfed). Drove ~90% of FY26 total GDP growth (+2.6 pp of 3.0%).",
        "Primary Growing Provinces": "Helmand (0.95M t = 18% of national wheat), Kunduz, Farah, Takhar, Kandahar, Baghlan, Nimroz (only 7 surplus provinces; 27 in deficit).",
        "River Basin": "Helmand & Panj-Amu Basins",
        "Surface Water Level (m³/person/yr)": "Helmand: 790–1,100 (Stress/Scarcity) | Panj-Amu: 2,590–3,030 (No Stress)",
        "Water Risk Status": "🔴 High Risk in South/West (solar wells falling up to 3 m/yr; -0.41 pp/yr drought GDP drag in Helmand)",
        "Sources": "MAIL 1405, WB ADU Nov 2026, FAO",
    },
    {
        "Product / Sub-Sector": "Horticulture: Dried & Fresh Fruits (Grapes, Figs, Raisins, Pomegranates)",
        "GDP / Economic Return (Real Data)": "34% of Agricultural GDP (~6.7% of total GDP, >2M jobs; FAO/WB). Dried fruit exports hit $667M (2025); H1 1405 fruit exports $223.5M (NSIA), led by dried figs ($96M) & raisins ($69M). Grapes = 197× global export RCA.",
        "Primary Growing Provinces": "Kandahar, Helmand, Herat, Kabul, Parwan, Kapisa, Nangarhar, Farah, Balkh.",
        "River Basin": "Helmand, Kabul & Harirud-Murghab",
        "Surface Water Level (m³/person/yr)": "Kabul: 430–1,080 | Harirud: 620–1,600 | Helmand: 790–1,100",
        "Water Risk Status": "🔴 Severe Stress (Kabul aquifers 4× overdraft, -25m to -90m drop; fresh fruit export volume fell -88% after border closure → drying/processing is key)",
        "Sources": "FAO/MAIL NCADPP, WB ADU Nov 2026, NSIA, OEC",
    },
    {
        "Product / Sub-Sector": "Medicinal Plants & Spices (Saffron, Hing/Asafoetida, Cumin)",
        "GDP / Economic Return (Real Data)": "Highest value per kg & per drop of water. H1 1405 medicinal plant exports = $136.9M (NSIA); Saffron = $43M in H1 FY26 (WB). Spice seeds = 323× world-average export specialization (highest RCA in Afghanistan).",
        "Primary Growing Provinces": "Herat (saffron hub), Badghis, Balkh, Samangan, Takhar, Baghlan.",
        "River Basin": "Harirud-Murghab & Northern Basins",
        "Surface Water Level (m³/person/yr)": "Northern: 380–870 (Scarcity) | Harirud: 620–1,600 (Stress/Scarcity)",
        "Water Risk Status": "🟡 Water-Efficient Fit (Basins are drying rapidly, so low-water, storable, air-freight-viable saffron & spices give the best return per m³)",
        "Sources": "NSIA H1 1405, WB ADU Nov 2026, OEC",
    },
    {
        "Product / Sub-Sector": "Livestock & Dairy (Milk, Meat, Wool/Carpets)",
        "GDP / Economic Return (Real Data)": "15% of Agricultural GDP (~3.8% of total GDP, ~$684M output, 1.1M livelihoods; FAO/MAIL). Supplies knotted carpets (204× global RCA) and emerging meat exports.",
        "Primary Growing Provinces": "Nationwide: Balkh, Kunduz, Baghlan, Ghazni, Bamyan, Ghor, Badghis & Kuchi pastoral corridors.",
        "River Basin": "Northern, Helmand & Central Highlands",
        "Surface Water Level (m³/person/yr)": "Northern: 380–870 (Scarcity) | Helmand: 790–1,100",
        "Water Risk Status": "🔴 Drought-Exposed (48% of Afghan land averaged agricultural drought in 2020–25 vs 8% in 1990s, degrading grazing pastures)",
        "Sources": "FAO/MAIL NCADPP, WB ADU Nov 2026, OEC",
    },
    {
        "Product / Sub-Sector": "Cotton & Industrial Crops",
        "GDP / Economic Return (Real Data)": "Fastest-growing FY26 export pivot: carded cotton exports to Central Asia surged >4× to $94M in H1 FY26 (from $21M), lifting total textiles to $113M.",
        "Primary Growing Provinces": "Helmand, Kunduz, Baghlan, Takhar, Balkh, Nangarhar.",
        "River Basin": "Panj-Amu & Helmand Basins",
        "Surface Water Level (m³/person/yr)": "Panj-Amu: 2,590–3,030 | Helmand: 790–1,100",
        "Water Risk Status": "🟠 Water-Intensive (Viable in Panj-Amu north, but risky in water-scarce Helmand where aquifers are depleting rapidly)",
        "Sources": "WB ADU Nov 2026, NSIA",
    },
    {
        "Product / Sub-Sector": "Tree Nuts (Pistachios, Almonds, Pine Nuts, Walnuts)",
        "GDP / Economic Return (Real Data)": "High-margin, storable export niche resilient to border closures; included in $667M dried fruit/nut export complex.",
        "Primary Growing Provinces": "Pistachios: Badghis, Herat, Samangan, Takhar | Pine nuts: Paktia, Paktika, Khost, Nangarhar | Almonds: Samangan, Balkh, Daykundi, Zabul.",
        "River Basin": "Harirud-Murghab, Northern & Kabul Basins",
        "Surface Water Level (m³/person/yr)": "Northern: 380–870 | Kabul: 430–1,080 | Harirud: 620–1,600",
        "Water Risk Status": "🟡 Resilient if Managed (Deep-rooted orchards survive dry spells better than annual crops, but need watershed & rain-harvesting care)",
        "Sources": "FAO, NSIA, WB ADU Nov 2026",
    },
    {
        "Product / Sub-Sector": "Vegetables, Potatoes & Melons",
        "GDP / Economic Return (Real Data)": "~615k t potatoes (Bamyan ~370k t), ~591k t vegetables, 381k t watermelons, 329k t melons, 150k t onions (FAO/NSIA). Bulky fresh vegetable export tonnage crashed -89% in H1 FY26 due to Pakistan border closure.",
        "Primary Growing Provinces": "Bamyan (potatoes), Nangarhar, Kandahar, Parwan, Logar, Wardak, Herat, Balkh.",
        "River Basin": "Kabul, Helmand & Northern Basins",
        "Surface Water Level (m³/person/yr)": "Kabul: 430–1,080 | Helmand: 790–1,100 | Northern: 380–870",
        "Water Risk Status": "🔴 Dual Water + Market Shock (Koh-e Baba glaciers above Bamyan lost 28% area in 20 yrs; perishable produce at $0.28–0.31/kg needs cold storage/processing)",
        "Sources": "WB ADU Nov 2026, FAO, NSIA",
    },
])

# 5 River Basins Water Balance Table (World Bank ADU Nov 2026, Figure 37 & pp. 44-57)
BASIN_WATER_DF = pd.DataFrame([
    {"River Basin": "Panj-Amu (Northeast)", "Low Estimate (m³/person/yr)": 2590, "High Estimate (m³/person/yr)": 3030, "Falkenmark Status": "🟢 Above 1,700 (No stress)", "Key Provinces": "Badakhshan, Takhar, Kunduz, Baghlan", "Main Crops & Hydro": "Irrigated wheat, rice, cotton, Qosh Tepa source; fastest glacier retreat (Badakhshan/Takhar)"},
    {"River Basin": "Harirud-Murghab (West)", "Low Estimate (m³/person/yr)": 620, "High Estimate (m³/person/yr)": 1600, "Falkenmark Status": "🟠 Stress or Scarcity", "Key Provinces": "Herat, Badghis, Ghor", "Main Crops & Hydro": "Saffron, grapes, pistachios, wheat; Salma & Pashdan dams; rapid GRACE drying"},
    {"River Basin": "Helmand (South & SW)", "Low Estimate (m³/person/yr)": 790, "High Estimate (m³/person/yr)": 1100, "Falkenmark Status": "🟠 Stress or Scarcity", "Key Provinces": "Helmand, Kandahar, Farah, Nimroz, Zabul, Ghazni", "Main Crops & Hydro": "18% of national wheat (Helmand), grapes, pomegranates, cotton; worst drought GDP loss (-0.41 pp/yr)"},
    {"River Basin": "Kabul / Indus (East & Central)", "Low Estimate (m³/person/yr)": 430, "High Estimate (m³/person/yr)": 1080, "Falkenmark Status": "🟠 Stress or Scarcity", "Key Provinces": "Kabul, Nangarhar, Parwan, Kapisa, Logar, Laghman, Kunar", "Main Crops & Hydro": "Citrus, grapes, vegetables, pine nuts; Kabul aquifer 4× overdraft (-25m to -90m drop)"},
    {"River Basin": "Northern Basin", "Low Estimate (m³/person/yr)": 380, "High Estimate (m³/person/yr)": 870, "Falkenmark Status": "🔴 Acute Scarcity (<1,000)", "Key Provinces": "Balkh, Jawzjan, Faryab, Sar-e-Pul, Samangan", "Main Crops & Hydro": "Rainfed wheat, melons, almonds, livestock; Qosh Tepa target area; highest winter hunger shares"},
])

# Multi-Organization Evidence Registry (9+ institutions)
ORG_FACTS = [
    ("World Bank", "Macro", "Real GDP Growth", "3.0% (FY26) → 3.3% (FY27) → 3.5% (FY28)", "FY2026–28", "Moderate", "WB_ADU"),
    ("World Bank", "Macro", "Real GDP per Capita Growth", "-3.3% (FY26), third straight decline ($342 in 2015 USD)", "FY2026", "Moderate", "WB_ADU"),
    ("World Bank", "Prices", "Average CPI Inflation", "7.0% (FY26), easing to 5.0% (FY27–28)", "FY2026–28", "Moderate", "WB_ADU"),
    ("Asian Development Bank", "Macro", "Real GDP Growth", "1.5% (2026) → 2.2% (2027) — more cautious than WB", "2026–27", "Forecast", "ADB"),
    ("Asian Development Bank", "Prices", "Average CPI Inflation", "3.6% (2026) → 8.0% (2027) — sees stronger 2027 price risk", "2026–27", "Forecast", "ADB"),
    ("UNDP", "Poverty", "Subsistence Insecurity", "74% nationally (~28M) & 92% of recent returnees cannot meet basic needs", "2025–26", "Moderate", "UNDP"),
    ("UNDP", "Jobs & Health", "Debt, Jobs & Clinics", ">80% households in debt; 3% formal jobs in high-return areas; 440+ clinics hit", "2025–26", "Moderate", "UNDP"),
    ("IPC", "Food", "Acute Food Insecurity (Phase 3+)", "15.9M (32%) post-harvest → 19.2M (38%) projected Nov 2026–Apr 2027", "Sep 26–Apr 27", "Forecast", "IPC"),
    ("IPC", "Food", "Emergency Hunger (Phase 4)", "3.4M post-harvest → 5.1M projected this winter (largest Emergency caseload globally)", "Sep 26–Apr 27", "Forecast", "IPC"),
    ("WFP", "Labor & Aid", "Casual Labor & Flour Power", "1.97 workdays/wk (-14% YoY); weekly pay buys 20 kg flour (-27% YoY)", "Sep 2026", "Moderate", "WFP"),
    ("WFP", "Aid Gap", "Emergency Funding Need", "$501M needed through May 2027; 5M+ women & children need malnutrition treatment", "Dec 2026–27", "Stronger", "WFP"),
    ("UN OCHA", "Humanitarian", "People in Need (HNRP 2027)", "16.3M in need in 2027 (7.5M extreme overlapping needs, +30% YoY); $1.6B appeal", "2027 Plan", "Forecast", "OCHA"),
    ("UNHCR / IOM", "Demographics", "Cross-Border Returns", "1.47M returned in 2026 (through Nov 28, incl. 701k deportations); >6M since 2023–24", "2023–Nov 2026", "Stronger", "UNHCR"),
    ("FAO / USDA / MAIL", "Agriculture", "Wheat & Horticulture Value", "5.15M t wheat (+13.4%); horticulture = 34% of agri GDP; ~4.1–4.6M t cereal imports needed", "2026/27", "Moderate", "FAO"),
    ("NSIA / Ministry of Economy", "Sectors & Trade", "Constant-Price Activity & H1 Trade", "Manufacturing 92.2B AFN (55.9% of Industry); H1 1405 exports $598.5M vs imports $6,656.6M", "1403–1405", "Stronger", "NSIA_TE"),
    ("World Bank (Water)", "Water", "Freshwater Depletion & WASH Cost", "-4.9B m³/yr lost since 2003; IWRM 12/100; WASH disease costs $630M/yr (3.5% GDP)", "2003–2026", "Moderate", "WB_ADU"),
]

# World Bank Live API Config
LIVE_INDICATORS = {
    "GDP per person (US$)": ("NY.GDP.PCAP.CD", True),
    "Economic growth (%)": ("NY.GDP.MKTP.KD.ZG", True),
    "Inflation (%)": ("FP.CPI.TOTL.ZG", False),
    "Foreign direct investment (% of GDP)": ("BX.KLT.DINV.WD.GD.ZS", True),
    "Electricity access (%)": ("EG.ELC.ACCS.ZS", True),
    "Basic drinking water (%)": ("SH.H2O.BASW.ZS", True),
    "Life expectancy (years)": ("SP.DYN.LE00.IN", True),
    "Child deaths per 1,000": ("SH.DYN.MORT", False),
    "Internet users (%)": ("IT.NET.USER.ZS", True),
    "Women in labor force (%)": ("SL.TLF.CACT.FE.ZS", True),
}
PEERS = {
    "AFG": "Afghanistan",
    "PAK": "Pakistan",
    "UZB": "Uzbekistan",
    "TJK": "Tajikistan",
    "IRN": "Iran",
    "BGD": "Bangladesh",
    "NPL": "Nepal",
}

DECISION_ACTIONS = [
    ("Winter food & nutrition surge", "Humanitarian / Food", "Immediate (Winter 2026–27)", "Deliver & Scale",
     "19.2M projected in IPC Phase 3+ (5.1M Emergency); WFP faces $501M gap.",
     "Target emergency food/cash & nutrition clinics in 7 Phase-4 provinces (Badakhshan, Badghis, Daykundi, rural Ghazni, Ghor, Samangan, Sar-e-Pul).",
     "Donor / Humanitarian Agency", "IPC Phase 3+/4 share & clinic admissions"),
    ("Cash-for-work canal & karez repair", "Jobs & Water", "Immediate (Now–2027)", "Deliver & Scale",
     "Casual work down 14% (1.97 days/wk); 1/3 of irrigable land idle due to maintenance.",
     "Fund labor-intensive rehabilitation of existing canals, karezes & watersheds in high-return provinces (3–5x benefit-cost vs new builds).",
     "Donor / Humanitarian Agency", "Casual workdays/week & irrigated ha"),
    ("Protect 2027 wheat harvest inputs", "Agriculture", "Near-Term (Spring 2027)", "Deliver & Scale",
     "Urea fertilizer +27% YoY; drought/weak harvest cuts 2027 GDP growth from 3.3% to 0.5%.",
     "Monitor fertilizer affordability, sustain seed/extension support to 2.3M smallholders, and keep Central Asia grain corridors fluid.",
     "Policymaker / Ministry", "2027 wheat output (million tons) & urea price"),
    ("Kabul water-loss & recharge pilot", "Water Security", "Near-Term (2027)", "Deliver & Scale",
     "Kabul pumps 4x natural recharge (127M vs 33M m³/yr); poor pay 15–30% of income for water.",
     "Launch managed aquifer recharge pilots, borehole registries, licensed last-mile water kiosks, and complete stalled MTP1 water lots.",
     "Policymaker / Ministry", "Kabul groundwater level & non-revenue water %"),
    ("Diversify & de-risk trade corridors", "Trade & Logistics", "Medium-Term (2027–28)", "Prepare & De-Risk",
     "97% of imports via Iran & Central Asia; corridor shock cuts 2027 growth to 1.2%.",
     "Facilitate Hairatan/Torghundi rail transit, hold contingency wheat/fuel/fertilizer reserves, and pursue Pakistan border reopening.",
     "Private Investor / Trader", "Import share of top 2 corridors & transit times"),
    ("Shift exports to storable, water-smart crops", "Private Sector", "Medium-Term (2027–28)", "Build the Platform",
     "Fresh produce volume plunged 88–89%, while dried figs ($96M), saffron ($43M), medicinal plants ($136.9M) & cotton ($94M) grew.",
     "Invest in drying/cold storage, spice/saffron processing in dry western/northern basins, and local pharma formulation (+117% APIs).",
     "Private Investor / Trader", "Processed agro, saffron & dried-fruit export value ($M)"),
    ("Expand digital payments & microfinance", "Finance", "Medium-Term (2027–28)", "Build the Platform",
     "<10% adult bank accounts; only 1.9 POS/100k adults; microfinance grew +50% to 72k clients.",
     "Scale low-cost QR/USSD instant payments, strengthen Sharia-compliant microfinance windows, and help top-10% informal firms formalize.",
     "Private Investor / Trader", "Active microfinance clients & digital transaction volume"),
    ("Restore women's education & workforce access", "Human Capital", "Immediate → Long-Term", "Prepare & De-Risk",
     "HCI+ score 80/325 (lowest globally); women's exclusion shrinks labor force & WASH/health reach.",
     "Restore girls' schooling and women's employment; support women-led local WASH/health delivery channels.",
     "Policymaker / Ministry", "Female labor force participation & schooling years"),
    ("Broaden direct tax & raise capital budget", "Fiscal Policy", "Medium-Term (2027–28)", "Prepare & De-Risk",
     "Domestic revenue strong (19.3% GDP), but capital spending is just 1.3% GDP vs 2.9% peer median.",
     "Shift from border-dependent duties to digital direct/property taxes and rebalance spending toward water, power, and roads.",
     "Policymaker / Ministry", "Capital spending (% GDP) & direct tax share"),
    ("Transboundary water treaties & major dams", "Strategic Infra", "Long-Term (2028+)", "Appraise for Later",
     "Qosh Tepa & large dams offer irrigation/power gains but carry high cost & downstream risks (0.7–6% Uzbekistan GDP risk).",
     "Conduct independent feasibility, O&M financing, and basin-level water agreements before committing major capital.",
     "Researcher / General Public", "Basin agreements & verified O&M funding"),
]

# ---------------------------------------------------------------------------
# 3. LIVE API & 10-YEAR -> 2-YEAR STATISTICAL FORECAST ENGINE
# ---------------------------------------------------------------------------
@st.cache_data(ttl=21600, show_spinner="Fetching live World Bank Open Data…")
def fetch_wb_live(indicator_code: str):
    url = f"https://api.worldbank.org/v2/country/{';'.join(PEERS)}/indicator/{indicator_code}"
    r = requests.get(url, params={"format": "json", "per_page": 600, "date": "2015:2026"}, timeout=15)
    r.raise_for_status()
    payload = r.json()
    if not isinstance(payload, list) or len(payload) < 2 or not payload[1]:
        return pd.DataFrame(columns=["Year", "Country", "Value"]), datetime.now().strftime("%d %b %Y %H:%M")
    rows = [
        {"Year": int(x["date"]), "Country": PEERS[x["countryiso3code"]], "Value": float(x["value"])}
        for x in payload[1]
        if x.get("value") is not None and x.get("countryiso3code") in PEERS
    ]
    return pd.DataFrame(rows), datetime.now().strftime("%d %b %Y %H:%M")


def fit_10yr_damped_forecast(years: np.ndarray, values: np.ndarray, mode: str = "regime_weighted"):
    y = np.asarray(values, dtype=float)
    t = np.asarray(years, dtype=float)
    n = len(y)
    is_level = float(np.mean(np.abs(y))) > 50.0
    trace_rows = []
    params = {"mode": mode, "is_level": is_level}

    if mode == "full_10yr_ols":
        slope, intercept = np.polyfit(t, y, 1)
        f27 = intercept + slope * 2027
        f28 = intercept + slope * 2028
        fitted = intercept + slope * t
        resid_std = float(np.std(y - fitted, ddof=1))
        for yr, act, fit_v in zip(t, y, fitted):
            trace_rows.append({
                "Year": int(yr),
                "Actual": round(float(act), 2),
                "OLS Line Fit": round(float(fit_v), 2),
                "Residual (Actual - Fit)": round(float(act - fit_v), 2),
            })
        params.update({"slope": round(float(slope), 4), "intercept": round(float(intercept), 2)})
    elif mode == "post_2022_trend":
        mask = t >= 2023
        t_sub, y_sub = t[mask], y[mask]
        slope, intercept = np.polyfit(t_sub, y_sub, 1)
        level = float(y_sub[-1])
        cap = 15.0 if is_level else 1.5
        damped_slope = float(np.clip(slope * 0.45, -cap, cap))
        f27 = level + damped_slope * 0.85
        f28 = f27 + damped_slope * 0.55
        fitted = intercept + slope * t_sub
        min_std = 12.0 if is_level else 1.2
        resid_std = max(min_std, float(np.std(y_sub - fitted, ddof=1)) * 1.35)
        for yr, act, fit_v in zip(t_sub, y_sub, fitted):
            trace_rows.append({
                "Year": int(yr),
                "Actual (Post-2022)": round(float(act), 2),
                "Sub-Period Fit": round(float(fit_v), 2),
                "Residual": round(float(act - fit_v), 2),
            })
        params.update({
            "raw_slope": round(float(slope), 3),
            "damped_slope": round(float(damped_slope), 3),
            "last_level": round(float(level), 2),
            "cap": cap,
        })
    else:
        alpha = 0.65 if is_level else 0.55
        beta = 0.25
        phi = 0.65
        level = float(y[0])
        trend = 0.0
        errors = []
        shock_thresh = 60.0 if is_level else 10.0
        trace_rows.append({
            "Year": int(t[0]),
            "Actual": round(float(y[0]), 2),
            "Predicted": None,
            "Error": None,
            "Updated Level (L)": round(level, 2),
            "Updated Trend (T)": round(trend, 2),
            "Note": "Initial state (L0 = Actual, T0 = 0)",
        })
        for i in range(1, n):
            pred = level + phi * trend
            err = float(y[i]) - pred
            errors.append(err)
            prev_level = level
            level = alpha * float(y[i]) + (1.0 - alpha) * pred
            trend = beta * (level - prev_level) + (1.0 - beta) * (phi * trend)
            note = "Normal update"
            if abs(err) > shock_thresh:
                trend *= 0.30
                note = f"Shock guard (|err| > {shock_thresh:.0f}) -> T x 0.30"
            trace_rows.append({
                "Year": int(t[i]),
                "Actual": round(float(y[i]), 2),
                "Predicted": round(pred, 2),
                "Error": round(err, 2),
                "Updated Level (L)": round(level, 2),
                "Updated Trend (T)": round(trend, 2),
                "Note": note,
            })
        f27 = level + phi * trend
        f28 = level + (phi + phi ** 2) * trend
        recent_err = np.array(errors[-5:]) if len(errors) >= 5 else np.array(errors)
        min_std = 10.0 if is_level else 1.2
        resid_std = max(min_std, float(np.std(recent_err, ddof=1)) * 0.55)
        params.update({
            "alpha": alpha, "beta": beta, "phi": phi,
            "shock_thresh": shock_thresh,
            "L_2026": round(level, 2), "T_2026": round(trend, 2),
        })

    return {
        "y27": round(float(f27), 2),
        "y28": round(float(f28), 2),
        "lo27": round(float(f27 - 1.28 * resid_std), 2),
        "hi27": round(float(f27 + 1.28 * resid_std), 2),
        "lo28": round(float(f28 - 1.65 * resid_std), 2),
        "hi28": round(float(f28 + 1.65 * resid_std), 2),
        "std": round(resid_std, 2),
        "params": params,
        "trace_df": pd.DataFrame(trace_rows),
    }


def simulate_2yr_scenario(
    border_status: str,
    weather_harvest: str,
    corridor_risk: str,
    returnees_m_per_yr: float,
    aid_path: str,
    reform_push: str,
    anchor_model: str = "World Bank Baseline",
    return_details: bool = False,
):
    if anchor_model == "ADB Cautious Baseline":
        base_gdp = [2.2, 2.5]
        base_cpi = [8.0, 6.5]
    elif anchor_model == "10-Yr Statistical Trend":
        g_fit = fit_10yr_damped_forecast(MACRO_HISTORY["Year"], MACRO_HISTORY["RealGDP_Growth"], "regime_weighted")
        c_fit = fit_10yr_damped_forecast(MACRO_HISTORY["Year"], MACRO_HISTORY["CPI_Avg"], "regime_weighted")
        base_gdp = [g_fit["y27"], g_fit["y28"]]
        base_cpi = [c_fit["y27"], c_fit["y28"]]
    else:
        base_gdp = [3.3, 3.5]
        base_cpi = [5.0, 5.0]

    border_gdp = {"Closed (Baseline)": (0.0, 0.0), "Partial Reopen": (0.6, 0.7), "Full Reopen": (1.2, 1.0)}[border_status]
    border_cpi = {"Closed (Baseline)": (0.0, 0.0), "Partial Reopen": (-0.8, -0.6), "Full Reopen": (-1.5, -1.0)}[border_status]

    weather_gdp = {
        "Severe Drought (like FY25)": (-2.8, -0.8),
        "Below Normal / High Urea Cost": (-1.2, -0.4),
        "Normal Harvest (Baseline)": (0.0, 0.0),
        "Strong Harvest + Irrigation": (0.8, 0.6),
    }[weather_harvest]
    weather_cpi = {
        "Severe Drought (like FY25)": (3.2, 1.5),
        "Below Normal / High Urea Cost": (1.4, 0.6),
        "Normal Harvest (Baseline)": (0.0, 0.0),
        "Strong Harvest + Irrigation": (-0.9, -0.5),
    }[weather_harvest]

    corr_gdp = {
        "Stable (Baseline)": (0.0, 0.0),
        "Moderate Friction": (-1.0, -0.6),
        "Severe Disruption (Iran / North Rail)": (-2.1, -1.3),
    }[corridor_risk]
    corr_cpi = {
        "Stable (Baseline)": (0.0, 0.0),
        "Moderate Friction": (1.6, 0.9),
        "Severe Disruption (Iran / North Rail)": (3.5, 2.0),
    }[corridor_risk]

    aid_gdp = {"Steep Aid Cut (-30%)": (-0.9, -0.8), "Gradual Decline (Baseline)": (0.0, 0.0), "Stabilized Aid": (0.5, 0.4)}[aid_path]
    aid_cpi = {"Steep Aid Cut (-30%)": (1.2, 0.8), "Gradual Decline (Baseline)": (0.0, 0.0), "Stabilized Aid": (-0.4, -0.3)}[aid_path]

    ref_gdp = {
        "Status Quo (Baseline)": (0.0, 0.0),
        "Canal Rehab + SME Finance": (0.4, 0.9),
        "Broad Reform (+Women's Work & Water)": (0.7, 1.6),
    }[reform_push]

    extra_ret = returnees_m_per_yr - 0.4
    pop_2026 = 50.4
    pop_gr_27 = 2.78 + (extra_ret / pop_2026) * 100.0
    pop_2027 = pop_2026 * (1 + pop_gr_27 / 100.0)
    pop_gr_28 = 2.51 + (extra_ret / pop_2027) * 100.0
    pop_2028 = pop_2027 * (1 + pop_gr_28 / 100.0)

    ret_gdp_27 = 0.44 * ((extra_ret / pop_2026) * 100.0)
    ret_gdp_28 = 0.44 * ((extra_ret / pop_2027) * 100.0)

    g27 = base_gdp[0] + border_gdp[0] + weather_gdp[0] + corr_gdp[0] + aid_gdp[0] + ref_gdp[0] + ret_gdp_27
    g28 = base_gdp[1] + border_gdp[1] + weather_gdp[1] + corr_gdp[1] + aid_gdp[1] + ref_gdp[1] + ret_gdp_28

    cpi27 = max(-2.0, base_cpi[0] + border_cpi[0] + weather_cpi[0] + corr_cpi[0] + aid_cpi[0])
    cpi28 = max(-2.0, base_cpi[1] + border_cpi[1] + weather_cpi[1] + corr_cpi[1] + aid_cpi[1])

    rgdp26 = 17246.0
    rgdp27 = rgdp26 * (1 + g27 / 100.0)
    rgdp28 = rgdp27 * (1 + g28 / 100.0)

    pc26 = 342.1
    pc27 = rgdp27 / pop_2027
    pc28 = rgdp28 / pop_2028
    pc_gr_27 = (pc27 / pc26 - 1) * 100.0
    pc_gr_28 = (pc28 / pc27 - 1) * 100.0

    ngdp26 = 23080.0
    ngdp27 = ngdp26 * (1 + g27 / 100.0) * (1 + cpi27 / 100.0 * 0.78)
    ngdp28 = ngdp27 * (1 + g28 / 100.0) * (1 + cpi28 / 100.0 * 0.78)

    hunger_27 = np.clip(19.2 - (pc_gr_27 - 0.6) * 0.9 + (cpi27 - 5.0) * 0.35 + extra_ret * 0.65, 11.0, 28.0)
    hunger_28 = np.clip(hunger_27 - (pc_gr_28 - 0.8) * 0.85 + (cpi28 - 5.0) * 0.30 + extra_ret * 0.45, 10.0, 29.0)

    df_out = pd.DataFrame([
        {
            "Year": 2027, "Type": "Your Scenario",
            "RealGDP_Growth": round(g27, 2), "GDP_pc_Growth": round(pc_gr_27, 2),
            "RealGDP_2015USD_M": round(rgdp27, 0), "NomGDP_USD_M": round(ngdp27, 0),
            "Pop_M": round(pop_2027, 2), "RealGDP_pc_USD": round(pc27, 1),
            "CPI_Avg": round(cpi27, 2), "Hunger_M": round(float(hunger_27), 1),
        },
        {
            "Year": 2028, "Type": "Your Scenario",
            "RealGDP_Growth": round(g28, 2), "GDP_pc_Growth": round(pc_gr_28, 2),
            "RealGDP_2015USD_M": round(rgdp28, 0), "NomGDP_USD_M": round(ngdp28, 0),
            "Pop_M": round(pop_2028, 2), "RealGDP_pc_USD": round(pc28, 1),
            "CPI_Avg": round(cpi28, 2), "Hunger_M": round(float(hunger_28), 1),
        },
    ])
    if not return_details:
        return df_out

    attribution_df = pd.DataFrame([
        {"Driver": f"Baseline Anchor ({anchor_model})", "FY2027 GDP (pp)": round(base_gdp[0], 2), "FY2028 GDP (pp)": round(base_gdp[1], 2), "FY2027 CPI (pp)": round(base_cpi[0], 2), "FY2028 CPI (pp)": round(base_cpi[1], 2)},
        {"Driver": f"Pakistan Border ({border_status})", "FY2027 GDP (pp)": border_gdp[0], "FY2028 GDP (pp)": border_gdp[1], "FY2027 CPI (pp)": border_cpi[0], "FY2028 CPI (pp)": border_cpi[1]},
        {"Driver": f"Weather & Harvest ({weather_harvest})", "FY2027 GDP (pp)": weather_gdp[0], "FY2028 GDP (pp)": weather_gdp[1], "FY2027 CPI (pp)": weather_cpi[0], "FY2028 CPI (pp)": weather_cpi[1]},
        {"Driver": f"Iran / North Corridors ({corridor_risk})", "FY2027 GDP (pp)": corr_gdp[0], "FY2028 GDP (pp)": corr_gdp[1], "FY2027 CPI (pp)": corr_cpi[0], "FY2028 CPI (pp)": corr_cpi[1]},
        {"Driver": f"External Aid ({aid_path})", "FY2027 GDP (pp)": aid_gdp[0], "FY2028 GDP (pp)": aid_gdp[1], "FY2027 CPI (pp)": aid_cpi[0], "FY2028 CPI (pp)": aid_cpi[1]},
        {"Driver": f"Domestic Reforms ({reform_push})", "FY2027 GDP (pp)": ref_gdp[0], "FY2028 GDP (pp)": ref_gdp[1], "FY2027 CPI (pp)": 0.0, "FY2028 CPI (pp)": 0.0},
        {"Driver": f"Extra Returnees ({extra_ret:+.1f}M/yr vs 0.4M base)", "FY2027 GDP (pp)": round(ret_gdp_27, 2), "FY2028 GDP (pp)": round(ret_gdp_28, 2), "FY2027 CPI (pp)": 0.0, "FY2028 CPI (pp)": 0.0},
        {"Driver": "TOTAL SIMULATED RATE (%)", "FY2027 GDP (pp)": round(g27, 2), "FY2028 GDP (pp)": round(g28, 2), "FY2027 CPI (pp)": round(cpi27, 2), "FY2028 CPI (pp)": round(cpi28, 2)},
    ])
    details = {
        "attribution_df": attribution_df,
        "extra_ret": round(extra_ret, 2),
        "pop_gr_27": round(pop_gr_27, 2),
        "pop_gr_28": round(pop_gr_28, 2),
        "pop_2027": round(pop_2027, 2),
        "pop_2028": round(pop_2028, 2),
        "rgdp26": rgdp26, "rgdp27": round(rgdp27, 1), "rgdp28": round(rgdp28, 1),
        "pc26": pc26, "pc27": round(pc27, 2), "pc28": round(pc28, 2),
        "g27": round(g27, 2), "g28": round(g28, 2),
        "pc_gr_27": round(pc_gr_27, 2), "pc_gr_28": round(pc_gr_28, 2),
        "cpi27": round(cpi27, 2), "cpi28": round(cpi28, 2),
        "hunger_27": round(float(hunger_27), 1), "hunger_28": round(float(hunger_28), 1),
    }
    return df_out, details


# ---------------------------------------------------------------------------
# 4. UNIFIED 7-STEP / 20-SUB-STEP GUIDED JOURNEY ARCHITECTURE
# ---------------------------------------------------------------------------
# Every Main Step contains explicit Sub-Steps. The user advances smoothly through
# ALL 20 stops using Next / Previous, OR jumps directly via sidebar / sub-step bar.
JOURNEY = [
    # Step 1 (2 sub-steps)
    (1, "The Main Picture", 1, "1.1 Headline Paradox & 4 Shocks", "Why total GDP grows (+3.0%) while average income per person falls (-3.3%)."),
    (1, "The Main Picture", 2, "1.2 Personal Wallet Calculator", "Translate -3.3%, 7% inflation, and -27% labor shock into a single person's income."),
    # Step 2 (2 sub-steps)
    (2, "Multi-Org Reality Check", 1, "2.1 World Bank vs. ADB Forecast Split", "See where major global institutions disagree on 2026–2027 growth and inflation."),
    (2, "Multi-Org Reality Check", 2, "2.2 9-Institution Real-World Registry", "Cross-check WB, ADB, UNDP, IPC, WFP, OCHA, UNHCR, FAO & NSIA in one filterable table."),
    # Step 3 (3 sub-steps)
    (3, "People, Jobs & Finance", 1, "3.1 Food Security & Winter Hunger", "Why a strong 5.15M ton wheat harvest still leaves 19.2M facing winter hunger."),
    (3, "People, Jobs & Finance", 2, "3.2 Casual Wages (-27%) & Informal Firms", "Track flour purchasing power and the 5.9× formal-vs.-informal productivity gap."),
    (3, "People, Jobs & Finance", 3, "3.3 Banking, Cash Dominance & Microfinance", "Inspect cash hoarding, low POS density (1.9/100k), and +50% microfinance growth."),
    # Step 4 (4 sub-steps — Deep Real-World Sectoral & Agriculture/Water Breakdown!)
    (4, "Deep Economy, Budget & Trade", 1, "4.1 Services (46.3%) & Industry (16.7%) Breakdown", "Which sub-industries and sub-services generate Afghanistan's GDP (NSIA & World Bank)."),
    (4, "Deep Economy, Budget & Trade", 2, "4.2 Agriculture (37.0%): Crops, Regions & Water Levels", "Which agricultural products earn the highest GDP/export returns, where they grow, and basin water stress."),
    (4, "Deep Economy, Budget & Trade", 3, "4.3 Government Budget & Tax Flow", "How domestic revenue (19.3% GDP) funds the state while capital spending stays at 1.3% GDP."),
    (4, "Deep Economy, Budget & Trade", 4, "4.4 Trade Corridors & Rerouting Scorecard", "How 97% of imports shifted to Iran & Central Asia and which exports survived vs. collapsed."),
    # Step 5 (3 sub-steps)
    (5, "Water, Energy & Mega-Projects", 1, "5.1 Water Crisis & 5 River Basins", "Freshwater loss (-4.9B m³/yr), Kabul's 4× overdraft, and the $630M/yr WASH disease toll."),
    (5, "Water, Energy & Mega-Projects", 2, "5.2 Qosh Tepa Canal & Regional Corridors", "Interactive scale check for Qosh Tepa plus TAPI, CASA-1000, and the Trans-Afghan Railway."),
    (5, "Water, Energy & Mega-Projects", 3, "5.3 Dams, Power & Investment Gaps", "Review existing/proposed dams and the five biggest capital shortfalls."),
    # Step 6 (3 sub-steps)
    (6, "10-Yr Data & 2-Yr Forecast Lab", 1, "6.1 10-Yr Statistical Model (2027–2028)", "Damped Holt, Post-2022 & OLS models with year-by-year math trace and explainer video."),
    (6, "10-Yr Data & 2-Yr Forecast Lab", 2, "6.2 Interactive 2027–2028 What-If Simulator", "Stress-test borders, drought, corridors, returnees & reforms with live wallet math."),
    (6, "10-Yr Data & 2-Yr Forecast Lab", 3, "6.3 Live World Bank API Peer Comparison", "Pull live regional benchmarks across Afghanistan and 6 neighbors from World Bank Open Data."),
    # Step 7 (3 sub-steps — Now fully guided sub-step by sub-step!)
    (7, "Decision Plan & Resource Hub", 1, "7.1 Active 2027–2028 Forecast & Wallet Brief", "Review your live simulated 2027–2028 outlook and personal wallet trajectory from Step 6."),
    (7, "Decision Plan & Resource Hub", 2, "7.2 Urgency × Feasibility Action Matrix", "Filter prioritized decisions by World Bank quadrant, time horizon, and your role."),
    (7, "Decision Plan & Resource Hub", 3, "7.3 Calculation Videos, Sources & Export", "Watch calculation explainer videos, inspect methodology guides, and download your executive brief."),
]

MAIN_STEPS = []
for row in JOURNEY:
    if not MAIN_STEPS or MAIN_STEPS[-1][0] != row[0]:
        MAIN_STEPS.append((row[0], row[1]))

ROLE_GUIDANCE = {
    "Policymaker / Ministry": {
        1: "Focus on why output (+3.0%) is outpaced by population (+6.6%)—turning growth into higher living standards requires job-creating investment.",
        2: "ADB (1.5% growth, 8.0% 2027 CPI) is much more cautious than World Bank. Stress-test budgets for the downside.",
        3: "31 of 34 provinces lost purchasing power. Fixing power outages and digital finance unlocks 4–6× informal firm productivity.",
        4: "Manufacturing (55.9% of Industry) and Horticulture (34% of Agri GDP) hold the biggest value-add upside, yet capital spending is 1.3% GDP and agriculture gets 1.1% of on-budget funds.",
        5: "Water insecurity costs 0.23 pp/yr in per-capita growth and $630M/yr in WASH illness. Canal/karez rehab yields 3–5× higher returns than new megaprojects.",
        6: "Test border reopening (+1.2 pp) vs. a 2027 drought (-2.8 pp) before finalizing FY2027–28 fiscal priorities.",
        7: "Move through 7.1 → 7.2 → 7.3 to lock your scenario, sequence Deliver & Scale vs. Prepare & De-Risk actions, and export your executive brief.",
    },
    "Donor / Humanitarian Agency": {
        1: "Grants dropped from 16.1% to 10.1% of GDP in two years, deepening household stress even after a good 2026 harvest.",
        2: "Triangulate IPC (19.2M winter hunger), OCHA (7.5M extreme overlapping needs, +30%), and WFP ($501M gap through May 2027).",
        3: "Access—not just wheat availability—drives hunger: casual laborers get 1.97 days/week and 92% of recent returnees face subsistence insecurity.",
        4: "Notice how 27 of 34 provinces remain in wheat deficit and off-budget aid still funds ~1/3 of public spending—clinic closures (440+) track aid drops directly.",
        5: "Closing the basic WASH gap ($164M/yr) costs almost the same as what donors already spend treating preventable WASH disease ($144M/yr).",
        6: "Simulate steeper aid cuts or extra returnees to size 2027–2028 emergency food, cash-for-work, and clinic budgets.",
        7: "Follow 7.1 → 7.2 → 7.3 to isolate high-feasibility third-party delivery programs and export an evidence-backed brief.",
    },
    "Private Investor / Trader": {
        1: "Private investment fell 15% to 8% of GDP—resilience comes from targeting import-substitution and storable value-add niches.",
        2: "Watch the 2027 inflation gap (WB 5.0% vs. ADB 8.0%) and H1 1405 trade imbalance ($6.66B imports vs. $598.5M exports).",
        3: "Formal firms generate 5.9× more sales per worker. Microfinance (+50% YoY) and QR/USSD digital payments are massively underserved.",
        4: "Manufacturing leads Industry (55.9%); in Agriculture, dried fruits ($667M), medicinal plants ($136.9M), saffron ($43M), cotton ($94M) and pharma APIs (+117%) beat exposed fresh produce (-88%).",
        5: "Factor water scarcity (Northern 380–870 m³; Kabul 4× overdraft) and 80% imported electricity into site selection—favor low-water crops and solar power.",
        6: "Stress-test your 2027–2028 margins against Iran/Central Asia corridor friction vs. a Pakistan border reopening.",
        7: "Use 7.1 → 7.2 → 7.3 to filter 'Build the Platform' investment plays and download your tailored strategy brief.",
    },
    "Researcher / General Public": {
        1: "Start with 1.1 to grasp the GDP vs. per-capita paradox, then try your own income in 1.2's Personal Wallet Calculator.",
        2: "Never rely on one headline number—compare 9 global organizations and see why GDP and population estimates differ.",
        3: "Look beneath macro totals at weekly flour wages, household debt, informal businesses, and banking trust.",
        4: "Explore which exact industries, services, and crops power Afghanistan's GDP, where they grow, and how much water each basin actually has.",
        5: "See why the World Bank's Nov 2026 Special Focus puts water at the center of Afghanistan's economic recovery.",
        6: "Inspect 10 years of real data (FY2017–2026), watch how the forecasting equations work, and run your own 2027–2028 simulations.",
        7: "Complete 7.1 → 7.2 → 7.3 to review your forecast, explore the action matrix, watch calculation explainer videos, and download everything.",
    },
}

# Session State Initialization
if "pos" not in st.session_state:
    st.session_state.pos = 0

SCENARIO_DEFAULTS = {
    "sc_anchor": "World Bank Baseline",
    "sc_border": "Closed (Baseline)",
    "sc_weather": "Normal Harvest (Baseline)",
    "sc_corridor": "Stable (Baseline)",
    "sc_returnees": 0.4,
    "sc_aid": "Gradual Decline (Baseline)",
    "sc_reform": "Status Quo (Baseline)",
    "wallet_base": 200.0,
    "wallet_unit": "USD ($)",
}
for k, v in SCENARIO_DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v


def set_pos(new_pos: int):
    st.session_state.pos = max(0, min(len(JOURNEY) - 1, int(new_pos)))


def jump_to_main_step(main_num: int):
    for i, item in enumerate(JOURNEY):
        if item[0] == main_num:
            st.session_state.pos = i
            return


def cite_links(*keys):
    parts = [f"[{SOURCES[k][0]}]({SOURCES[k][1]})" for k in keys if k in SOURCES]
    if parts:
        st.caption("Sources: " + " · ".join(parts))


def fmt_wallet(amount: float, unit_label: str) -> str:
    if unit_label == "USD ($)":
        return f"${amount:,.2f}"
    if unit_label == "AFN (؋)":
        return f"{amount:,.2f} AFN"
    return f"{amount:,.2f}"


def render_video_resource(video_key: str):
    v = LEARNING_VIDEOS[video_key]
    g_name, g_url = SOURCES[v["guide_key"]]
    st.markdown(f"**🎬 Video Explanation:** [{v['title']}]({v['url']})")
    st.caption(v["summary"])
    c_vid, c_doc = st.columns([1.45, 1.0])
    with c_vid:
        st.video(v["url"])
    with c_doc:
        st.markdown("**📘 Official Methodology & Reading**")
        st.markdown(f"- [{g_name}]({g_url})")
        st.markdown(f"- [Watch directly on YouTube]({v['url']})")
        st.markdown(f"- [World Bank ADU Nov 2026 Full PDF]({SOURCES['WB_ADU'][1]})")


def render_step_nav(position_tag: str):
    pos = st.session_state.pos
    total = len(JOURNEY)
    c1, c2, c3 = st.columns([1.45, 2.1, 1.45])
    with c1:
        if pos > 0:
            prev_label = JOURNEY[pos - 1][3]
            st.button(
                f"← {prev_label}",
                key=f"nav_prev_{position_tag}_{pos}",
                use_container_width=True,
                on_click=set_pos,
                args=(pos - 1,),
            )
    with c2:
        cur = JOURNEY[pos]
        st.markdown(
            f"<div style='text-align:center; padding-top:8px; font-size:0.88rem; font-weight:600; color:#114c3c;'>"
            f"Stop {pos + 1} of {total} · Step {cur[0]}.{cur[2]}</div>",
            unsafe_allow_html=True,
        )
    with c3:
        if pos < total - 1:
            next_label = JOURNEY[pos + 1][3]
            st.button(
                f"Next: {next_label} →",
                key=f"nav_next_{position_tag}_{pos}",
                type="primary",
                use_container_width=True,
                on_click=set_pos,
                args=(pos + 1,),
            )


# ---------------------------------------------------------------------------
# 5. SIDEBAR: CLEAN 7-STEP & SUB-STEP GUIDED NAVIGATOR
# ---------------------------------------------------------------------------
cur_pos = st.session_state.pos
cur_main, cur_main_title, cur_sub_num, cur_sub_title, cur_sub_desc = JOURNEY[cur_pos]
sub_indices = [i for i, row in enumerate(JOURNEY) if row[0] == cur_main]

with st.sidebar:
    st.markdown("## 🧭 Guided Decision Tour")
    role = st.selectbox(
        "Your decision lens",
        list(ROLE_GUIDANCE.keys()),
        help="Adapts strategic takeaways in every step and filters actions in Step 7.2.",
    )
    st.progress((cur_pos + 1) / len(JOURNEY))
    st.caption(f"Overall progress: **Stop {cur_pos + 1} of {len(JOURNEY)}** (Step {cur_main}.{cur_sub_num})")

    main_labels = [f"Step {num} · {title}" for num, title in MAIN_STEPS]
    chosen_main_label = st.radio(
        "Main Chapters (7 Steps):",
        main_labels,
        index=cur_main - 1,
    )
    chosen_main_num = main_labels.index(chosen_main_label) + 1
    if chosen_main_num != cur_main:
        jump_to_main_step(chosen_main_num)
        st.rerun()

    st.markdown(f"**Inside Step {cur_main} ({len(sub_indices)} sub-steps):**")
    sub_labels_sidebar = [JOURNEY[i][3] for i in sub_indices]
    cur_sub_pos_in_group = sub_indices.index(cur_pos)
    chosen_sub_sb = st.radio(
        "Sub-steps:",
        sub_labels_sidebar,
        index=cur_sub_pos_in_group,
        label_visibility="collapsed",
    )
    new_pos_sb = sub_indices[sub_labels_sidebar.index(chosen_sub_sb)]
    if new_pos_sb != cur_pos:
        set_pos(new_pos_sb)
        st.rerun()

    st.divider()
    st.markdown("**Verified Real-World Sources**")
    st.caption(
        "• **10-Yr History:** FY2017–FY2026\n"
        "• **2-Yr Forecast:** FY2027–FY2028\n"
        "• **Institutions:** WB, NSIA, ADB, UNDP, IPC, WFP, OCHA, UNHCR, FAO, OEC\n"
        "• **Live API:** World Bank Open Data (Step 6.3)\n"
        "• **Verified:** 31 Dec 2026"
    )
    with st.expander("Confidence Legend"):
        for k, icon in TRUST_ICON.items():
            st.markdown(f"{icon} **{k}:** {TRUST_WHY[k]}")

# ---------------------------------------------------------------------------
# 6. HERO BANNER, TOP STEPPER & SUB-STEP TRAIL
# ---------------------------------------------------------------------------
st.html(f"""
<div class="hero-card">
  <div class="hero-top">
    <span class="hero-pill">STEP {cur_main} OF 7 · SUB-STEP {cur_main}.{cur_sub_num} OF {cur_main}.{len(sub_indices)}</span>
    <span class="hero-pill">100% REAL-WORLD DATA · VERIFIED DEC 2026</span>
  </div>
  <h1>🇦🇫 Afghanistan Economy: Guided Real-World Data & Decision Dashboard</h1>
  <p>The economy grew <strong>+3.0%</strong> in FY2026, yet income per person fell <strong>-3.3%</strong>.
  Follow each step and sub-step to inspect sub-sector GDP, crop returns & basin water levels, live math & videos, and 2027–2028 predictions.</p>
</div>
""")

render_step_nav("top")

# Interactive Sub-Step Horizontal Selector inside the active Main Step
if len(sub_indices) > 1:
    sub_cols = st.columns(len(sub_indices))
    for col, j_idx in zip(sub_cols, sub_indices):
        label = JOURNEY[j_idx][3]
        is_active = (j_idx == cur_pos)
        col.button(
            f"● {label}" if is_active else label,
            key=f"subpill_{j_idx}",
            type="primary" if is_active else "secondary",
            use_container_width=True,
            on_click=set_pos,
            args=(j_idx,),
        )

st.html(f"""
<div class="step-header">
  <div class="step-kicker">Step {cur_main}: {cur_main_title} &nbsp;▸&nbsp; Sub-Step {cur_main}.{cur_sub_num}</div>
  <h3>{cur_sub_title}</h3>
  <p>{cur_sub_desc}</p>
</div>
<div class="role-banner">
  <strong>🎯 Decision Lens ({role}):</strong> {ROLE_GUIDANCE[role][cur_main]}
</div>
""")

# ===========================================================================
# STEP 1.1: HEADLINE PARADOX & 4 SHOCKS
# ===========================================================================
if (cur_main, cur_sub_num) == (1, 1):
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Real GDP Growth (FY26)", "3.0%", "-1.8 pp vs FY25")
    k2.metric("GDP per Person Growth", "-3.3%", "3rd straight fall ($342)", delta_color="normal")
    k3.metric("Winter Hunger (IPC 3+)", "19.2M", "+3.3M vs post-harvest", delta_color="inverse")
    k4.metric("Top 2 Trade Corridors", "97%", "Iran & Central Asia", delta_color="off")
    cite_links("WB_ADU", "IPC")

    with st.expander("🧮 How did we get -3.3% per person from +3.0% GDP growth? (Math + Video Explanation)"):
        st.markdown(
            "Think of the economy as **one pie** shared among everyone in the country. "
            "When population grows faster than the pie, each person's slice shrinks:"
        )
        st.markdown(
            "1. **Total Economy (Real GDP in constant 2015 USD — inflation removed):**\n"
            "   - FY2025: **$16,738M** → FY2026: **$17,246M** → Growth: `(17,246 − 16,738) ÷ 16,738 = +3.04%` *(reported **+3.0%**)*\n"
            "2. **Population Sharing the Pie (incl. >6M returnees since 2023–24):**\n"
            "   - FY2025: **47.3M** → FY2026: **50.4M** → Growth: `(50.4 − 47.3) ÷ 47.3 = +6.55%` *(reported **+6.6%**)*\n"
            "3. **Each Person's Slice (Real GDP ÷ Population):**\n"
            "   - FY2025: `$16,738M ÷ 47.3M = $353.87` → FY2026: `$17,246M ÷ 50.4M = $342.18` *(WB Table 1: `$353.6 → $342.1`)*\n"
            "   - Change per person: `($342.18 − $353.87) ÷ $353.87 = -3.30%`"
        )
        st.latex(r"g_{\text{per person}} = \frac{1 + g_{\text{GDP}}}{1 + g_{\text{Pop}}} - 1 = \frac{1.03035}{1.06554} - 1 = -3.30\%")
        st.divider()
        render_video_resource("gdp_per_capita")

    st.subheader("The Defining Paradox: Total Output vs. Output per Person (FY2017–FY2026)")
    base18_gdp = float(MACRO_HISTORY.loc[MACRO_HISTORY["Year"] == 2018, "RealGDP_2015USD_M"].iloc[0])
    base18_pc = float(MACRO_HISTORY.loc[MACRO_HISTORY["Year"] == 2018, "RealGDP_pc_USD"].iloc[0])
    idx_df = pd.DataFrame({
        "Year": MACRO_HISTORY["Year"],
        "Total Real GDP (2018 = 100)": (MACRO_HISTORY["RealGDP_2015USD_M"] / base18_gdp * 100).round(1),
        "Real GDP per Person (2018 = 100)": (MACRO_HISTORY["RealGDP_pc_USD"] / base18_pc * 100).round(1),
    }).melt("Year", var_name="Series", value_name="Index")

    chart_div = (
        alt.Chart(idx_df)
        .mark_line(point=True, strokeWidth=3)
        .encode(
            x=alt.X("Year:O", title="Fiscal Year"),
            y=alt.Y("Index:Q", title="Index (FY2018 = 100)", scale=alt.Scale(domain=[55, 112])),
            color=alt.Color("Series:N", scale=alt.Scale(range=["#1d7359", "#c0392b"]), legend=alt.Legend(orient="top")),
            tooltip=["Year", "Series", "Index"],
        )
        .properties(height=330)
    )
    rule_2021 = alt.Chart(pd.DataFrame({"Year": [2021]})).mark_rule(strokeDash=[5, 5], color="#666").encode(x="Year:O")
    st.altair_chart(chart_div + rule_2021, use_container_width=True)
    st.caption("Before 2021, total GDP and income per person moved together. Since 2022, +24% population expansion pushed per-capita income ~39% below 2019.")

    st.subheader("Why It Happened: Four Overlapping Shocks in FY2026")
    s1, s2, s3, s4 = st.columns(4)
    s1.error("**1. Pakistan Border Closure**\n\nClosed since Oct 2025. Exports fell 15.1%; fresh produce tonnage dropped 88–89%.")
    s2.warning("**2. Middle East Conflict**\n\nEscalation from Feb 2026 disrupted the Iran corridor, pushing urea fertilizer up +27% YoY.")
    s3.info("**3. Mass Refugee Returns**\n\n>6M returns since 2023–24 (~1.47M in 2026). Population grew 6.6% in FY26, diluting jobs & capital.")
    s4.error("**4. Declining Foreign Aid**\n\nExternal grants fell from 16.1% of GDP (FY24) to 10.1% (FY26), squeezing clinics & services.")

    a, b, c = st.columns(3)
    a.error("**Weakest Pressures**\n- Income per person (-3.3%)\n- Casual workdays (-14%) & flour power (-27%)\n- Private investment (-15% to 8% GDP)\n- Freshwater loss (-4.9B m³/yr)")
    b.warning("**Immediate Watchlist**\n- Winter hunger peaking at 19.2M\n- 2027 harvest vs. costly fertilizer\n- 97% import exposure on 2 routes\n- Falling aid & remittances")
    c.success("**Resilient Anchors**\n- 2026 farm rebound (+8% agri; 5.15M t wheat)\n- Domestic revenue (19.3% GDP)\n- Stable Afghani (~65 AFN/USD)\n- Microfinance outreach (+50% YoY)")

# ===========================================================================
# STEP 1.2: PERSONAL WALLET CALCULATOR
# ===========================================================================
elif (cur_main, cur_sub_num) == (1, 2):
    with st.container(border=True):
        wc1, wc2 = st.columns([1.4, 1.0])
        st.session_state.wallet_base = wc1.number_input(
            "Enter a single person's 2025 income (try 200, or any weekly/monthly income):",
            min_value=1.0,
            max_value=1_000_000.0,
            value=float(st.session_state.wallet_base),
            step=10.0,
            key="wallet_input_step12",
        )
        st.session_state.wallet_unit = wc2.selectbox(
            "Currency / unit:",
            ["USD ($)", "AFN (؋)", "Custom units"],
            index=["USD ($)", "AFN (؋)", "Custom units"].index(st.session_state.wallet_unit),
            key="wallet_unit_step12",
        )

        w0 = float(st.session_state.wallet_base)
        wu = st.session_state.wallet_unit
        w26_real = w0 * (1.0 - 0.033)
        w26_loss = w0 * 0.033
        w26_flat_cash = w0 / 1.07
        w26_cash_needed = w26_real * 1.07
        w26_labor = w0 * (1.0 - 0.27)
        w27_wb = w26_real * 1.006
        w28_wb = w27_wb * 1.008
        w27_drought = w26_real * (1.0 - 0.022)
        w27_reopen = w26_real * (1.0 + 0.017)

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("2025 Starting Income", fmt_wallet(w0, wu), "Baseline (100%)", delta_color="off")
        m2.metric("2026 Real Income (-3.3%)", fmt_wallet(w26_real, wu), f"{w26_real - w0:+.2f} real buying power")
        m3.metric("If Cash Stayed Flat (7% CPI)", fmt_wallet(w26_flat_cash, wu), f"{w26_flat_cash - w0:+.2f} (-6.5% real)")
        m4.metric("Daily Laborer Food Power (-27%)", fmt_wallet(w26_labor, wu), f"{w26_labor - w0:+.2f} (flour terms)")

        wallet_df = pd.DataFrame([
            {"Point": "2025 Start", "Real Value": round(w0, 2), "Group": "Historical"},
            {"Point": "2026 Actual (-3.3%)", "Real Value": round(w26_real, 2), "Group": "Historical"},
            {"Point": "2027 WB Base (+0.6%)", "Real Value": round(w27_wb, 2), "Group": "WB Baseline"},
            {"Point": "2028 WB Base (+0.8%)", "Real Value": round(w28_wb, 2), "Group": "WB Baseline"},
            {"Point": "2027 Drought (-2.2%)", "Real Value": round(w27_drought, 2), "Group": "Downside Risk"},
            {"Point": "2027 Reopen (+1.7%)", "Real Value": round(w27_reopen, 2), "Group": "Upside Risk"},
        ])
        w_bar = (
            alt.Chart(wallet_df)
            .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
            .encode(
                x=alt.X("Point:N", sort=None, title=""),
                y=alt.Y("Real Value:Q", title=f"Real Buying Power ({wu})", scale=alt.Scale(zero=False)),
                color=alt.Color(
                    "Group:N",
                    scale=alt.Scale(range=["#5d6d7e", "#1d7359", "#c0392b", "#2980b9"]),
                    legend=alt.Legend(orient="top"),
                ),
                tooltip=["Point", alt.Tooltip("Real Value:Q", format=",.2f")],
            )
            .properties(height=270)
        )
        st.altair_chart(w_bar, use_container_width=True)

    with st.expander(f"🔍 Step-by-Step Math for Your {fmt_wallet(w0, wu)} Income (Click to verify every number)"):
        st.markdown("**1. National Average Real Income Drop (`-3.3%` in FY2026):**")
        st.latex(
            rf"\text{{Loss}} = {w0:,.2f} \times 0.033 = {w26_loss:,.2f} \quad\Longrightarrow\quad "
            rf"\text{{2026 Real Value}} = {w0:,.2f} - {w26_loss:,.2f} = \mathbf{{{w26_real:,.2f}}}"
        )
        st.markdown(
            f"**2. Cash Illusion vs. 7.0% Inflation:**\n"
            f"- Even if cash pay rose `+3.5%` to **{fmt_wallet(w26_cash_needed, wu)}**, `7.0%` price inflation erodes it back to `{w26_cash_needed:,.2f} ÷ 1.07 =` **{fmt_wallet(w26_real, wu)}**.\n"
            f"- If cash stayed completely flat at **{fmt_wallet(w0, wu)}**, `7.0%` inflation cuts real buying power to `{w0:,.2f} ÷ 1.07 =` **{fmt_wallet(w26_flat_cash, wu)}** (`-6.5%`).\n"
            f"**3. Casual Daily Worker Shock (`-27%` Flour Power):** `{w0:,.2f} × (1 − 0.27) =` **{fmt_wallet(w26_labor, wu)}**.\n"
            f"**4. Compounding into 2027 & 2028 (synced with your Step 6.2 simulator):**"
        )
        st.dataframe(
            pd.DataFrame([
                {"Scenario / Year": "2026 Actual (-3.3%)", "Formula": f"{w0:,.2f} × (1 − 0.033)", "Real Value": fmt_wallet(w26_real, wu), "vs. 2025": f"{w26_real - w0:+.2f}"},
                {"Scenario / Year": "2027 WB Baseline (+0.6%)", "Formula": f"{w26_real:,.2f} × 1.006", "Real Value": fmt_wallet(w27_wb, wu), "vs. 2025": f"{w27_wb - w0:+.2f}"},
                {"Scenario / Year": "2028 WB Baseline (+0.8%)", "Formula": f"{w27_wb:,.2f} × 1.008", "Real Value": fmt_wallet(w28_wb, wu), "vs. 2025": f"{w28_wb - w0:+.2f}"},
                {"Scenario / Year": "2027 Severe Drought (-2.2%)", "Formula": f"{w26_real:,.2f} × (1 − 0.022)", "Real Value": fmt_wallet(w27_drought, wu), "vs. 2025": f"{w27_drought - w0:+.2f}"},
                {"Scenario / Year": "2027 Pakistan Border Reopens (+1.7%)", "Formula": f"{w26_real:,.2f} × 1.017", "Real Value": fmt_wallet(w27_reopen, wu), "vs. 2025": f"{w27_reopen - w0:+.2f}"},
            ]),
            hide_index=True,
            use_container_width=True,
        )

    with st.expander("🎬 Watch Video: Real vs. Nominal GDP & How Inflation Shrinks Buying Power"):
        render_video_resource("real_vs_nominal")
        st.divider()
        render_video_resource("inflation_power")

# ===========================================================================
# STEP 2.1: WORLD BANK VS ADB FORECAST SPLIT
# ===========================================================================
elif (cur_main, cur_sub_num) == (2, 1):
    c_left, c_right = st.columns([1.15, 1.0])
    with c_left:
        comp_metric = st.radio("Select macro forecast to compare:", ["Real GDP Growth (%)", "CPI Inflation (%)"], horizontal=True)
        if comp_metric == "Real GDP Growth (%)":
            comp_df = pd.DataFrame([
                {"Year": "2026", "Institution": "World Bank (Nov 2026)", "Value": 3.0},
                {"Year": "2027", "Institution": "World Bank (Nov 2026)", "Value": 3.3},
                {"Year": "2026", "Institution": "ADB (Dec 2026)", "Value": 1.5},
                {"Year": "2027", "Institution": "ADB (Dec 2026)", "Value": 2.2},
            ])
        else:
            comp_df = pd.DataFrame([
                {"Year": "2026", "Institution": "World Bank (Nov 2026)", "Value": 7.0},
                {"Year": "2027", "Institution": "World Bank (Nov 2026)", "Value": 5.0},
                {"Year": "2026", "Institution": "ADB (Dec 2026)", "Value": 3.6},
                {"Year": "2027", "Institution": "ADB (Dec 2026)", "Value": 8.0},
            ])
        bar = (
            alt.Chart(comp_df)
            .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
            .encode(
                x=alt.X("Year:N", title="Year"),
                xOffset="Institution:N",
                y=alt.Y("Value:Q", title=comp_metric),
                color=alt.Color("Institution:N", scale=alt.Scale(range=["#1d7359", "#d9822b"]), legend=alt.Legend(orient="top")),
                tooltip=["Year", "Institution", "Value"],
            )
            .properties(height=310)
        )
        st.altair_chart(bar, use_container_width=True)
        cite_links("WB_ADU", "ADB")

    with c_right:
        with st.container(border=True):
            st.markdown("#### Why Published Numbers Differ Across Institutions")
            st.markdown(
                "- **GDP Size:** Ministry of Economy / NSIA reports **$16B** (solar year 1403), while World Bank estimates **$17.9B** (FY24), **$20.3B** (FY25), and **$23.1B** (FY26) due to Afghani appreciation and updated deflators.\n"
                "- **Population Baseline:** MAIL wheat balance uses **37.2M**, NSIA uses **36.4M** (2025), UN DESA uses **43.8M**, while World Bank & IPC incorporate mass 2024–2026 returnees (**50.4–50.5M**).\n"
                "- **2027 Inflation Split:** World Bank expects inflation to cool (**7.0% → 5.0%**); ADB (Dec 2026) warns supply-chain and energy friction could lift inflation to **8.0%** in 2027.\n"
                "- **Humanitarian Need Scope:** OCHA's 2027 HNRP counts **16.3M** in need (targeting 10.1M under aid cuts), while IPC projects **19.2M** in winter acute food insecurity."
            )

# ===========================================================================
# STEP 2.2: 9-INSTITUTION REAL-WORLD REGISTRY
# ===========================================================================
elif (cur_main, cur_sub_num) == (2, 2):
    orgs = sorted(list({r[0] for r in ORG_FACTS}))
    topics = sorted(list({r[1] for r in ORG_FACTS}))
    f1, f2 = st.columns(2)
    pick_orgs = f1.multiselect("Filter by Organization", orgs, default=orgs)
    pick_topics = f2.multiselect("Filter by Theme", topics, default=topics)

    filtered = [
        {
            "Organization": r[0],
            "Theme": r[1],
            "Indicator": r[2],
            "Published Finding": r[3],
            "Period": r[4],
            "Confidence": f"{TRUST_ICON[r[5]]} {r[5]}",
            "Source Link": SOURCES[r[6]][1],
        }
        for r in ORG_FACTS
        if r[0] in pick_orgs and r[1] in pick_topics
    ]
    df_org = pd.DataFrame(filtered)
    st.dataframe(
        df_org,
        hide_index=True,
        use_container_width=True,
        column_config={"Source Link": st.column_config.LinkColumn("Source", display_text="Open report")},
    )
    st.download_button(
        "📥 Download Multi-Org Registry (CSV)",
        df_org.to_csv(index=False),
        "afghanistan_multi_org_evidence_2026.csv",
        mime="text/csv",
    )

# ===========================================================================
# STEP 3.1: FOOD SECURITY & WINTER HUNGER
# ===========================================================================
elif (cur_main, cur_sub_num) == (3, 1):
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("2026 Wheat Harvest", "5.15M tons", "+13.4% YoY (MAIL)")
    m2.metric("True Cereal Import Need", "~4.1–4.6M tons", ">40% of consumption (FAO/USDA)")
    m3.metric("Post-Harvest Hunger", "15.9M (32%)", "3.4M Emergency (Sep–Oct 26)")
    m4.metric("Winter Peak Projection", "19.2M (38%)", "5.1M Emergency (Nov 26–Apr 27)", delta_color="inverse")

    ipc_df = pd.DataFrame([
        {"Period": "Sep–Oct 2025 (Post-Harvest)", "Phase": "Phase 3 (Crisis)", "Millions": 10.9},
        {"Period": "Sep–Oct 2025 (Post-Harvest)", "Phase": "Phase 4 (Emergency)", "Millions": 2.9},
        {"Period": "Nov 25–Mar 26 (Lean)", "Phase": "Phase 3 (Crisis)", "Millions": 12.7},
        {"Period": "Nov 25–Mar 26 (Lean)", "Phase": "Phase 4 (Emergency)", "Millions": 4.7},
        {"Period": "Sep–Oct 2026 (Post-Harvest)", "Phase": "Phase 3 (Crisis)", "Millions": 12.5},
        {"Period": "Sep–Oct 2026 (Post-Harvest)", "Phase": "Phase 4 (Emergency)", "Millions": 3.4},
        {"Period": "Nov 26–Apr 27 (Projected Lean)", "Phase": "Phase 3 (Crisis)", "Millions": 14.1},
        {"Period": "Nov 26–Apr 27 (Projected Lean)", "Phase": "Phase 4 (Emergency)", "Millions": 5.1},
    ])
    ipc_chart = (
        alt.Chart(ipc_df)
        .mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5)
        .encode(
            x=alt.X("Period:N", sort=None, title="IPC Analysis Period"),
            y=alt.Y("Millions:Q", title="People in Acute Food Insecurity (Millions)"),
            color=alt.Color("Phase:N", scale=alt.Scale(range=["#e67e22", "#922b21"]), legend=alt.Legend(orient="top")),
            tooltip=["Period", "Phase", "Millions"],
        )
        .properties(height=320)
    )
    st.altair_chart(ipc_chart, use_container_width=True)
    st.info(
        "**Access, Not Just Harvest:** Afghanistan harvested 5.15M tons of wheat in 2026, yet 27 of 34 provinces remain in deficit, "
        "flour prices rose 10–20%, and households lack workdays to buy food. Seven areas face Emergency (Phase 4) this winter: "
        "**Badakhshan, Badghis, Daykundi, rural Ghazni, Ghor, Samangan, and Sar-e-Pul**."
    )
    cite_links("IPC", "WB_ADU", "WFP", "FAO")

# ===========================================================================
# STEP 3.2: CASUAL WAGES (-27%) & INFORMAL FIRMS
# ===========================================================================
elif (cur_main, cur_sub_num) == (3, 2):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Casual Workdays / Week", "1.97 days", "-14% vs Sep 2025")
    c2.metric("Weekly Pay in Wheat Flour", "20 kg", "-27% vs 28 kg a year ago")
    c3.metric("Returnees Unable to Meet Basic Needs", "92%", "UNDP (vs 74% national)")
    c4.metric("Formal vs. Informal Sales/Worker", "5.9×", "Controlled for sector & region")

    with st.expander("🧮 How is the -27% casual worker purchasing-power drop calculated? (Click to see math)"):
        st.markdown(
            "World Bank & WFP track weekly earnings across all 34 provinces in **kilograms of low-cost wheat flour** "
            "using three real-world market variables:"
        )
        st.latex(r"\text{Weekly Flour (kg)} = \frac{\text{Workdays per Week} \times \text{Unskilled Daily Wage (AFN)}}{\text{Price of 1 kg Wheat Flour (AFN)}}")
        st.markdown(
            "- **September 2025:** `~2.29 days/week × ~312.5 AFN/day ≈ 716 AFN/week` ÷ `~25.6 AFN/kg` ≈ **28 kg of flour**\n"
            "- **September 2026:** `1.97 days/week (-14%) × 300 AFN/day (-4%) = 591 AFN/week` ÷ `~29.6 AFN/kg (+13%)` ≈ **20 kg of flour**\n"
            "- **Exact 34-Province Drop:** **-27%** (~50% from fewer workdays, ~40% from higher flour prices, ~10% from lower daily wages)."
        )

    st.subheader("Formal vs. Informal Business Productivity Gap (World Bank 2025 Surveys)")
    firm_df = pd.DataFrame([
        {"Segment": "Informal (All, 3,411 firms)", "Median Workers": 1, "Median Annual Sales/Worker (AFN)": 84000, "Has Bank Account (%)": 3, "Power Outages (%)": 85},
        {"Segment": "Informal (5+ workers)", "Median Workers": 6, "Median Annual Sales/Worker (AFN)": 30000, "Has Bank Account (%)": 10, "Power Outages (%)": 85},
        {"Segment": "Formal Small (5–19)", "Median Workers": 10, "Median Annual Sales/Worker (AFN)": 333000, "Has Bank Account (%)": 69, "Power Outages (%)": 42},
        {"Segment": "Formal Medium (20–99)", "Median Workers": 30, "Median Annual Sales/Worker (AFN)": 417000, "Has Bank Account (%)": 59, "Power Outages (%)": 42},
        {"Segment": "Formal Large (100+)", "Median Workers": 180, "Median Annual Sales/Worker (AFN)": 273000, "Has Bank Account (%)": 72, "Power Outages (%)": 42},
    ])
    bar_f = (
        alt.Chart(firm_df)
        .mark_bar(color="#1d7359", cornerRadiusEnd=5)
        .encode(
            y=alt.Y("Segment:N", sort="-x", title=""),
            x=alt.X("Median Annual Sales/Worker (AFN):Q", title="Median Annual Sales per Worker (AFN)"),
            tooltip=["Segment", "Median Workers", "Median Annual Sales/Worker (AFN)", "Has Bank Account (%)"],
        )
        .properties(height=240)
    )
    st.altair_chart(bar_f, use_container_width=True)
    st.dataframe(firm_df, hide_index=True, use_container_width=True)
    cite_links("WB_ADU", "UNDP", "WFP")

# ===========================================================================
# STEP 3.3: BANKING, CASH DOMINANCE & MICROFINANCE
# ===========================================================================
elif (cur_main, cur_sub_num) == (3, 3):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Broad Money (M2, Aug 26)", "AFN 591B", "+0.1% YoY (cash +3.7%)")
    c2.metric("Banking Assets / NPLs", "$3.54B", "27% legacy NPLs")
    c3.metric("POS Terminals / 100k Adults", "1.9", "80× fewer than Pakistan (152)")
    c4.metric("Microfinance Active Clients", "72,000+", "+50% YoY (43% women)")

    pos_df = pd.DataFrame([
        {"Country": "Afghanistan", "ATMs per 100k": 1.4, "POS per 100k": 1.9},
        {"Country": "Pakistan", "ATMs per 100k": 13.0, "POS per 100k": 152.0},
        {"Country": "Tajikistan", "ATMs per 100k": 41.0, "POS per 100k": 130.0},
        {"Country": "Uzbekistan", "ATMs per 100k": 50.0, "POS per 100k": 1760.0},
        {"Country": "Iran", "ATMs per 100k": 84.0, "POS per 100k": 14900.0},
    ])
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**Regional Financial Access Gap (per 100,000 adults)**")
        st.dataframe(pos_df, hide_index=True, use_container_width=True)
    with col_b:
        with st.container(border=True):
            st.markdown("**Key Financial Sector Reality**")
            st.markdown(
                "- **Deepening Cash Dominance:** Currency in circulation rose 3.7% (AFN 396B) while bank deposits fell 7.2% YoY.\n"
                "- **Very Low Inclusion:** Under 10% of adults hold a bank account; only 3% of informal firms do.\n"
                "- **Card Infra Too Costly:** Matching Pakistan's POS density would cost $60–100M. **QR codes & USSD** on mobile rails are the viable low-cost leapfrog.\n"
                "- **Microfinance Bright Spot:** Expanded to 132 branches across 26 provinces ($77M Islamic portfolio), though 78% of clients remain urban."
            )
    cite_links("WB_ADU")

# ===========================================================================
# STEP 4.1: DEEP SECTORAL GDP BREAKDOWN (SERVICES 46.3% & INDUSTRY 16.7%)
# ===========================================================================
elif (cur_main, cur_sub_num) == (4, 1):
    a, b, c, d = st.columns(4)
    a.metric("Services Share (FY26)", "46.3% GDP", "FY26: -1.5% (~$10.7B)")
    b.metric("Agriculture Share (FY26)", "37.0% GDP", "FY26: +8.0% (~$8.5B)")
    c.metric("Industry Share (FY26)", "16.7% GDP", "FY26: +7.0% (~$3.9B)")
    d.metric("NSIA Constant GVA (Dec 25)", "1,031.9B AFN", "2016 constant prices")

    st.subheader("1. Inside Industry (16.7% of FY26 GDP) — Exact NSIA Sub-Sector Shares")
    col_i1, col_i2 = st.columns([1.05, 1.35])
    with col_i1:
        ind_chart = (
            alt.Chart(NSIA_INDUSTRY_SUB)
            .mark_bar(cornerRadiusEnd=6)
            .encode(
                y=alt.Y("Sub-Industry:N", sort="-x", title=""),
                x=alt.X("% of Industry:Q", title="Share of Industry Output (%)"),
                color=alt.Color("Sub-Industry:N", scale=alt.Scale(range=["#1d7359", "#2980b9", "#d9822b", "#7f8c8d"]), legend=None),
                tooltip=["Sub-Industry", "NSIA Real Output (AFN M)", "% of Industry", "% of Total GVA"],
            )
            .properties(height=230)
        )
        st.altair_chart(ind_chart, use_container_width=True)
        st.caption("NSIA constant-price Industry GVA = 165,012M AFN (Dec 2025). Manufacturing alone produces 55.9% of all industrial output.")
    with col_i2:
        st.dataframe(
            NSIA_INDUSTRY_SUB[["Sub-Industry", "NSIA Real Output (AFN M)", "% of Industry", "% of Total GVA", "Key Real-World Drivers (WB / NSIA)"]],
            hide_index=True,
            use_container_width=True,
        )

    st.subheader("2. Inside Services (46.3% of FY26 GDP) — Real-World Sub-Sector Evidence")
    st.info(
        "**Data Transparency Note:** NSIA's public constant-price release (Dec 2025) reports total Services at **467,701M AFN**, "
        "separating **Transport, Storage & Communications (51,941M AFN = 11.1% of Services / 5.0% of GVA)** and grouping the remaining "
        "**415,760M AFN** across Trade, Public Administration, Real Estate, Finance, Education & Health. Rather than inventing synthetic splits, "
        "the table below pairs NSIA's exact figures with World Bank ADU sub-sector measurements."
    )
    st.dataframe(SERVICES_SUB_EVIDENCE, hide_index=True, use_container_width=True)

    with st.expander("📈 View 9-Year Real Growth History by Macro Sector (FY2018–FY2026) & GDP Methodology"):
        sec_hist = MACRO_HISTORY.dropna(subset=["Agri_Gr"])[["Year", "Agri_Gr", "Ind_Gr", "Serv_Gr"]].rename(
            columns={"Agri_Gr": "Agriculture", "Ind_Gr": "Industry", "Serv_Gr": "Services"}
        ).melt("Year", var_name="Sector", value_name="Growth (%)")
        sec_chart = (
            alt.Chart(sec_hist)
            .mark_line(point=True, strokeWidth=2.6)
            .encode(
                x=alt.X("Year:O", title="Fiscal Year"),
                y=alt.Y("Growth (%):Q", title="Annual Real Growth (%)"),
                color=alt.Color("Sector:N", scale=alt.Scale(range=["#1d7359", "#2980b9", "#8e44ad"]), legend=alt.Legend(orient="top")),
                tooltip=["Year", "Sector", "Growth (%)"],
            )
            .properties(height=280)
        )
        st.altair_chart(sec_chart, use_container_width=True)
        st.markdown(
            f"**How NSIA & World Bank Calculate Sectoral GDP (Production Approach):** Value added is summed across Agriculture, Industry, and Services "
            f"(sales minus intermediate inputs), then net taxes on products are added to reach GDP at market prices. "
            f"Read official guides: [{SOURCES['IMF_GDP'][0]}]({SOURCES['IMF_GDP'][1]}) · [{SOURCES['IMF_AFG'][0]}]({SOURCES['IMF_AFG'][1]})."
        )
    cite_links("NSIA_TE", "WB_ADU", "WB_SPRING", "WB_FALL24", "IMF_AFG")

# ===========================================================================
# STEP 4.2: AGRICULTURE (37.0% GDP) — HIGHEST-RETURN CROPS, REGIONS & WATER
# ===========================================================================
elif (cur_main, cur_sub_num) == (4, 2):
    a1, a2, a3, a4 = st.columns(4)
    a1.metric("Agriculture GDP & Jobs", "37.0% GDP", "46% of all employment")
    a2.metric("Horticulture Return", "34% of Agri GDP", "$667M dried fruits (2025)")
    a3.metric("Medicinal Plants (H1 1405)", "$136.9M", "Spice seeds: 323× global RCA")
    a4.metric("Agri Water Footprint", "95% of withdrawals", "76.5% farms below global median")

    st.subheader("Which Agricultural Products Create the Highest Returns — Where They Grow & Water Levels")
    c_left, c_right = st.columns(2)
    with c_left:
        st.markdown("**Published H1 1405 Top Agricultural Export Earners (NSIA, US$ Million)**")
        ag_exp = pd.DataFrame([
            {"Item": "Dried & Fresh Fruit", "US$M (H1 1405)": 223.5, "Note": "Dried figs $96M, Raisins $69M"},
            {"Item": "Medicinal Plants & Spices", "US$M (H1 1405)": 136.9, "Note": "Saffron $43M, Hing, Cumin"},
            {"Item": "Carded Cotton (H1 FY26 WB)", "US$M (H1 1405)": 94.0, "Note": "Up >4× from $21M via Central Asia"},
            {"Item": "Oil Seeds & Seeds", "US$M (H1 1405)": 12.5, "Note": "Sesame, melon/cumin seeds"},
        ])
        ch_ag = (
            alt.Chart(ag_exp)
            .mark_bar(color="#1d7359", cornerRadiusEnd=6)
            .encode(
                y=alt.Y("Item:N", sort="-x", title=""),
                x=alt.X("US$M (H1 1405):Q", title="Export Value (US$ Million)"),
                tooltip=["Item", "US$M (H1 1405)", "Note"],
            )
            .properties(height=220)
        )
        st.altair_chart(ch_ag, use_container_width=True)
    with c_right:
        st.markdown("**Global Export Specialization (OEC RCA Index — Above 1 = Advantage)**")
        rca_df = pd.DataFrame([
            {"Product": "Spice Seeds (Cumin/Anise/etc.)", "RCA Index": 323},
            {"Product": "Knotted Carpets (Wool/Livestock)", "RCA Index": 204},
            {"Product": "Grapes (Fresh & Raisins)", "RCA Index": 197},
        ])
        ch_rca = (
            alt.Chart(rca_df)
            .mark_bar(color="#d9822b", cornerRadiusEnd=6)
            .encode(
                y=alt.Y("Product:N", sort="-x", title=""),
                x=alt.X("RCA Index:Q", title="Times World-Average Export Share"),
                tooltip=["Product", "RCA Index"],
            )
            .properties(height=220)
        )
        st.altair_chart(ch_rca, use_container_width=True)

    # Interactive filter by River Basin or Crop Product
    st.markdown("#### Crop-by-Crop Real-World Matrix: Return, Growing Provinces & Basin Water Level")
    pick_item = st.multiselect(
        "Filter agricultural products:",
        AGRI_ITEMS_WATER["Product / Sub-Sector"].tolist(),
        default=AGRI_ITEMS_WATER["Product / Sub-Sector"].tolist(),
    )
    filtered_ag = AGRI_ITEMS_WATER[AGRI_ITEMS_WATER["Product / Sub-Sector"].isin(pick_item)]
    st.dataframe(filtered_ag, hide_index=True, use_container_width=True)

    with st.expander("💧 Quick Water-Level Reference Across Afghanistan's 5 River Basins (m³/person/year)"):
        st.markdown(
            "Falkenmark international thresholds: **>1,700 m³** = No Stress · **1,000–1,700 m³** = Water Stress · **<1,000 m³** = Water Scarcity. "
            "Every basin except Panj-Amu is already stressed or scarce—so shifting dry-basin farms toward **low-water, storable high-value crops (saffron, medicinal plants, dried fruits, nuts)** "
            "and repairing existing canals/karezes yields the highest economic return per cubic meter of water."
        )
        st.dataframe(BASIN_WATER_DF, hide_index=True, use_container_width=True)
    cite_links("WB_ADU", "FAO_AG", "NSIA", "FAO")

# ===========================================================================
# STEP 4.3: GOVERNMENT BUDGET & TAX FLOW
# ===========================================================================
elif (cur_main, cur_sub_num) == (4, 3):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Domestic Revenue (FY26)", "19.3% GDP", "Above 16.7% peer median")
    c2.metric("Off-Budget Grants", "10.1% GDP", "Down from 16.1% in FY24")
    c3.metric("Dom. Capital Spending", "1.3% GDP", "< Half of 2.9% peer median")
    c4.metric("Fiscal Balance (excl. grants)", "-12.2% GDP", "Overall: -2.1% (no borrowing)")

    left, right = st.columns([1.2, 1])
    with left:
        st.markdown("**Government Money Flow (% of GDP, FY2026 Projection)**")
        st.graphviz_chart("""
        digraph {
            rankdir=LR; bgcolor=transparent;
            node [shape=box style="rounded,filled" fillcolor="#e6f4ee" fontname="Sans" fontsize=10];
            edge [color="#1d7359"];
            "Goods & Services Tax 4.0%" -> "Total Pool\n(31.5% GDP)";
            "Trade Taxes 3.6%" -> "Total Pool\n(31.5% GDP)";
            "Direct & Other Tax 4.1%" -> "Total Pool\n(31.5% GDP)";
            "Non-Tax Revenue 7.5%" -> "Total Pool\n(31.5% GDP)";
            "Off-Budget Grants 10.1%" -> "Total Pool\n(31.5% GDP)";
            "Cash Deficit 2.1%" -> "Total Pool\n(31.5% GDP)";
            "Total Pool\n(31.5% GDP)" -> "Wages 12.2%";
            "Total Pool\n(31.5% GDP)" -> "Donor-Funded (Off-Budget) 10.1%";
            "Total Pool\n(31.5% GDP)" -> "Goods & Services 4.6%";
            "Total Pool\n(31.5% GDP)" -> "Social Transfers 2.7%";
            "Total Pool\n(31.5% GDP)" -> "Capital Spending 1.3%";
            "Total Pool\n(31.5% GDP)" -> "Other 0.6%";
        }
        """)
    with right:
        st.markdown("**On-Budget Spending by Sector (FY26 to Sep, %)**")
        bud_df = pd.DataFrame([
            ("Security", 46.3), ("Education", 15.6), ("Infrastructure & Resources", 9.1),
            ("Governance", 8.6), ("Social Protection", 8.0), ("Economy & Private Sector", 7.2),
            ("Health", 2.2), ("Agriculture", 1.1), ("Other", 2.0),
        ], columns=["Sector", "Share (%)"])
        bud_chart = (
            alt.Chart(bud_df)
            .mark_bar(color="#114c3c", cornerRadiusEnd=5)
            .encode(
                y=alt.Y("Sector:N", sort="-x", title=""),
                x=alt.X("Share (%):Q", title="% of On-Budget Spending"),
                tooltip=["Sector", "Share (%)"],
            )
            .properties(height=280)
        )
        st.altair_chart(bud_chart, use_container_width=True)
    cite_links("WB_ADU", "WB_MON")

# ===========================================================================
# STEP 4.4: TRADE CORRIDORS & REROUTING SCORECARD
# ===========================================================================
elif (cur_main, cur_sub_num) == (4, 4):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("FY26 Exports (GNFS)", "$1.8B (7.6% GDP)", "-22% real volume")
    c2.metric("FY26 Imports (GNFS)", "$16.6B (72.1% GDP)", "Imports ~8× exports")
    c3.metric("Current Account Deficit", "-34.2% GDP", "~$7.9B gap")
    c4.metric("Iran + Central Asia Share", "97% of imports", "Pakistan fell 20.1% → 0.3%")

    col_l, col_r = st.columns(2)
    with col_l:
        st.markdown("**Rerouting Scorecard (% of Lost Pakistan Tonnage Replaced, Apr–Sep 2026)**")
        score_df = pd.DataFrame([
            ("Cement imports", 143, "Fully Replaced"),
            ("Finished medicines", 52, "Partial (API inputs +117%)"),
            ("Dried fruit exports", 41, "Partial"),
            ("Fresh fruit exports", 9, "Severe Loss"),
            ("Vegetable exports", 0, "Severe Loss (<0)"),
            ("Capital goods imports", 0, "Severe Loss (<0, Iran shock)"),
        ], columns=["Product", "% Replaced", "Status"])
        sc_chart = (
            alt.Chart(score_df)
            .mark_bar(cornerRadiusEnd=5)
            .encode(
                y=alt.Y("Product:N", sort="-x", title=""),
                x=alt.X("% Replaced:Q", title="% Replaced (100 = Full)"),
                color=alt.Color("Status:N", legend=alt.Legend(orient="bottom")),
                tooltip=["Product", "% Replaced", "Status"],
            )
            .properties(height=270)
        )
        rule100 = alt.Chart(pd.DataFrame({"x": [100]})).mark_rule(strokeDash=[4, 4], color="#222").encode(x="x:Q")
        st.altair_chart(sc_chart + rule100, use_container_width=True)
    with col_r:
        with st.container(border=True):
            st.markdown("**Key Trading Partners & Structural Export Shifts (2026 YTD)**")
            st.markdown(
                "- **Top Buyers:** India **41.2%**, Uzbekistan **9.5%**, Iran **8.9%**, China **8.2%**, UAE **7.5%**, Türkiye **6.7%**, Pakistan **4.8%**.\n"
                "- **Top Suppliers:** Iran **34.0%**, China **14.2%**, UAE **10.6%**, Uzbekistan **9.3%**, Kazakhstan **7.3%**, Turkmenistan **5.8%**, Russia **4.3%**.\n"
                "- **Storable Winners:** Dried figs (`$96M`), raisins (`$69M`), saffron (`$43M`), and carded cotton to Central Asia (`$94M`).\n"
                "- **Pharma Localization:** Finished medicine tonnage fell `-34%`, while API production inputs jumped **`+117%`** (`$7.5M → $16.2M`).\n"
                "- **Rural Shock:** ~`490,000 tons` of fresh produce lost export outlets in 6 months."
            )
    cite_links("WB_ADU", "WB_MON", "NSIA")

# ===========================================================================
# STEP 5.1: WATER SECURITY CRISIS & 5 RIVER BASINS
# ===========================================================================
elif (cur_main, cur_sub_num) == (5, 1):
    w1, w2, w3, w4 = st.columns(4)
    w1.metric("Freshwater Reserves Lost", "-4.9B m³/yr", "119B m³ lost since 2003")
    w2.metric("Water Governance (IWRM)", "12 / 100", "Lowest of 191 countries")
    w3.metric("WASH Disease Cost", "$630M / yr", "3.5% of GDP (7,100 deaths)")
    w4.metric("Drought GDP/Capita Drag", "-0.23 pp / yr", "Up to -0.50 pp in South")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**Renewable Surface Water by River Basin (m³/person/year, 2024)**")
        b_melt = BASIN_WATER_DF[["River Basin", "Low Estimate (m³/person/yr)", "High Estimate (m³/person/yr)"]].melt(
            "River Basin", var_name="Estimate", value_name="m³ per person/yr"
        )
        b_chart = (
            alt.Chart(b_melt)
            .mark_bar(cornerRadiusEnd=5)
            .encode(
                y=alt.Y("River Basin:N", sort="-x", title=""),
                yOffset="Estimate:N",
                x=alt.X("m³ per person/yr:Q", title="m³ / person / year"),
                color=alt.Color("Estimate:N", scale=alt.Scale(range=["#c0392b", "#1d7359"]), legend=alt.Legend(orient="top")),
                tooltip=["River Basin", "Estimate", "m³ per person/yr"],
            )
            .properties(height=270)
        )
        stress_line = alt.Chart(pd.DataFrame({"x": [1700]})).mark_rule(strokeDash=[4, 4], color="#d9822b").encode(x="x:Q")
        scarcity_line = alt.Chart(pd.DataFrame({"x": [1000]})).mark_rule(strokeDash=[4, 4], color="#922b21").encode(x="x:Q")
        st.altair_chart(b_chart + stress_line + scarcity_line, use_container_width=True)
        st.caption("Dashed lines: Red = 1,000 m³ Water Scarcity threshold; Amber = 1,700 m³ Water Stress threshold.")

    with col_b:
        st.markdown("**WASH Financing Gap vs. Preventable Disease Cost (US$M/yr, 2024 prices)**")
        wash_df = pd.DataFrame([
            {"Category": "Safely Managed WASH Need", "US$M/yr": 857, "Group": "Investment Need"},
            {"Category": "Annual Cost of WASH Disease", "US$M/yr": 630, "Group": "Cost of Inaction"},
            {"Category": "Universal Basic WASH Need", "US$M/yr": 164, "Group": "Investment Need"},
            {"Category": "Fiscal/Donor Disease Treatment", "US$M/yr": 144, "Group": "Cost of Inaction"},
            {"Category": "2024 WASH Aid (ODA)", "US$M/yr": 26, "Group": "Current Funding"},
        ])
        w_chart = (
            alt.Chart(wash_df)
            .mark_bar(cornerRadiusEnd=5)
            .encode(
                y=alt.Y("Category:N", sort="-x", title=""),
                x=alt.X("US$M/yr:Q", title="US$ Million per Year"),
                color=alt.Color("Group:N", scale=alt.Scale(range=["#c0392b", "#2980b9", "#1d7359"]), legend=alt.Legend(orient="top")),
                tooltip=["Category", "US$M/yr", "Group"],
            )
            .properties(height=270)
        )
        st.altair_chart(w_chart, use_container_width=True)

    st.dataframe(BASIN_WATER_DF, hide_index=True, use_container_width=True)
    cite_links("WB_ADU")

# ===========================================================================
# STEP 5.2: QOSH TEPA CANAL & REGIONAL CORRIDORS
# ===========================================================================
elif (cur_main, cur_sub_num) == (5, 2):
    st.subheader("Qosh Tepa Canal (Northern Afghanistan) — Interactive Scale Check")
    q1, q2, q3 = st.columns(3)
    q1.metric("Target Irrigated Land", "500–600k ha")
    q2.metric("Expected Jobs", "~200,000")
    q3.metric("Estimated Cost (with networks)", "Up to $1.5B")

    gain = st.radio(
        "Select published academic annual output estimate:",
        ["$400M (GDP estimate)", "$470M (Revenue low)", "$550M (Revenu)"]
