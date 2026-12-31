# Afghanistan Economy — 20-Year Real-World Data & Decision Dashboard (FY2017–FY2036)
# Past 10 Years (FY2017–2026) + Next 10 Years (FY2027–2036) | 10+ Verified Institutions
# Run: streamlit run app.py

from datetime import datetime
import altair as alt
import numpy as np
import pandas as pd
import requests
import streamlit as st

st.set_page_config(
    page_title="Afghanistan Economy — 20-Year Real-World Dashboard",
    page_icon="🇦🇫",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# 1. MODERN EDITORIAL CSS THEME (CLEAN, STATIC, PRESENTATION-GRADE)
# ---------------------------------------------------------------------------
st.html("""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }
.block-container { padding-top: 1.25rem; padding-bottom: 2.5rem; max-width: 1260px; }

.hero-box {
    background: linear-gradient(135deg, #06211c 0%, #0e4437 58%, #196b53 100%);
    color: #ffffff; border-radius: 20px; padding: 24px 30px; margin-bottom: 14px;
    box-shadow: 0 10px 28px rgba(6, 33, 28, 0.16);
}
.hero-meta { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 8px; }
.hero-tag {
    background: rgba(255,255,255,0.14); border: 1px solid rgba(255,255,255,0.24);
    color: #e6f6ef; padding: 4px 12px; border-radius: 999px; font-size: 0.74rem;
    font-weight: 600; letter-spacing: 0.04em; text-transform: uppercase;
}
.hero-box h1 { color: #ffffff; margin: 0; font-size: 1.78rem; font-weight: 800; line-height: 1.22; }
.hero-box p { margin: 8px 0 0; color: #d8efe4; font-size: 0.97rem; line-height: 1.48; max-width: 980px; }

.step-card {
    background: #f5faf7; border: 1px solid #d1e3da; border-left: 5px solid #196b53;
    border-radius: 14px; padding: 15px 20px; margin: 10px 0 12px;
}
.step-kicker { font-size: 0.74rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: #196b53; }
.step-card h2 { margin: 2px 0 4px; color: #082821; font-size: 1.22rem; font-weight: 700; }
.step-card p { margin: 0; color: #314b44; font-size: 0.93rem; }

.lens-strip {
    background: #fffaf0; border: 1px solid #f2d9a6; border-left: 4px solid #d97706;
    border-radius: 10px; padding: 10px 15px; margin-bottom: 16px; font-size: 0.9rem; color: #4d330c;
}
.calc-card {
    background: #f8fafc; border: 1px solid #cbd5e1; border-left: 4px solid #0f766e;
    border-radius: 12px; padding: 12px 16px; margin: 12px 0 6px;
}
.calc-title { font-size: 0.84rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; color: #0f766e; }
.chart-title { font-size: 1.02rem; font-weight: 700; color: #0b2f28; margin: 0 0 2px; }
.chart-sub { font-size: 0.85rem; color: #4b635c; margin: 0 0 10px; }

[data-testid="stMetric"] {
    border: 1px solid rgba(140, 175, 162, 0.35); border-radius: 14px;
    padding: 13px 16px; background: rgba(255,255,255,0.04);
    box-shadow: 0 2px 6px rgba(8, 40, 33, 0.04);
}
[data-testid="stMetricLabel"] { font-weight: 600; font-size: 0.82rem; }
[data-testid="stMetricValue"] { color: #0f766e; font-weight: 800; }
</style>""")

# ---------------------------------------------------------------------------
# 2. STATIC PUBLICATION-GRADE CHART HELPER (NO SCROLL-ZOOM CLUTTER)
# ---------------------------------------------------------------------------
PALETTE = {
    "teal": "#0f766e", "forest": "#14532d", "amber": "#d97706",
    "crimson": "#dc2626", "blue": "#2563eb", "slate": "#475569",
}

def render_static_chart(chart: alt.Chart, height: int = 320):
    styled = (
        chart.properties(height=height)
        .configure_view(stroke=None)
        .configure_axis(
            gridColor="#e2ece8", gridDash=[2, 2], domainColor="#cbd5e1", tickColor="#cbd5e1",
            labelColor="#334155", titleColor="#0f172a", labelFont="Inter, sans-serif",
            titleFont="Inter, sans-serif", labelFontSize=11, titleFontSize=12, titlePadding=10,
        )
        .configure_legend(orient="top", title=None, labelFont="Inter, sans-serif", labelFontSize=11, labelColor="#1e293b")
    )
    st.altair_chart(styled, use_container_width=True)

# ---------------------------------------------------------------------------
# 3. VERIFIED SOURCES, EXPLAINER VIDEOS & REAL-WORLD DATASETS (DEC 2026)
# ---------------------------------------------------------------------------
SOURCES = {
    "WB_ADU": ("World Bank ADU (Nov 2026)", "https://thedocs.worldbank.org/en/doc/f2bc573d321cea645142da37660c6d78-0280012026/original/Fall-ADU-November-2026-Full-Final.pdf"),
    "WB_SPRING": ("World Bank Spring ADU (May 2026)", "https://thedocs.worldbank.org/en/doc/e8eeba3d8d46fccafe273e30dff8f595-0310012026/original/Spring-ADU-May-26-2026-Final.pdf"),
    "WB_MON": ("World Bank Economic Monitor (Sep 2026)", "https://thedocs.worldbank.org/en/doc/9ea018094cdbacd22a0e583eb16c2e48-0310012026/original/Afghanistan-Economic-Monitor-September-2026.pdf"),
    "WB_WDI": ("World Bank Open Data (WDI)", "https://data.worldbank.org/country/afghanistan"),
    "ADB_DEC": ("Asian Development Bank ADO (Dec 2026)", "https://www.adb.org/where-we-work/afghanistan/economy"),
    "ADB_APR": ("Asian Development Bank ADO (Apr 2026 PDF)", "https://www.adb.org/sites/default/files/publication/1135881/afg-ado-april-2026.pdf"),
    "UNDP": ("UNDP Socioeconomic Review (May 2026)", "https://www.undp.org/afghanistan/afghanistan-socioeconomic-review"),
    "IPC": ("IPC Acute Food Insecurity (Sep/Oct 2026)", "https://www.ipcinfo.org/ipc-country-analysis/details-map/en/c/1165462/"),
    "WFP": ("WFP Emergency & VAM (Dec 2026)", "https://www.wfp.org/emergencies/afghanistan"),
    "OCHA": ("UN OCHA HNRP 2027 (Dec 2026)", "https://humanitarianaction.info/plan/1703"),
    "UNHCR": ("UNHCR / IOM Data Portal (Nov 2026)", "https://data.unhcr.org/en/situations/afghanistan"),
    "UN_DESA": ("UN DESA World Population Prospects 2024", "https://population.un.org/wpp/assets/Files/WPP2024_Summary-of-Results.pdf"),
    "FAO": ("FAO GIEWS & AQUASTAT (2026)", "https://www.fao.org/giews/countrybrief/country.jsp?code=AFG"),
    "FAO_AG": ("FAO / MAIL Agriculture Priority Program", "https://faolex.fao.org/docs/pdf/afg167994.pdf"),
    "NSIA_TE": ("NSIA GDP by Activity (via Trading Economics)", "https://tradingeconomics.com/afghanistan/gdp"),
    "NSIA": ("NSIA H1 1405 Trade (via Pajhwok, Oct 2026)", "https://pajhwok.com/2026/10/27/afghanistan-exports-598-5m-in-1st-6-months-of-the-year/"),
    "IMF_GDP": ("IMF Back to Basics: Measuring GDP", "https://www.imf.org/en/publications/fandd/issues/series/back-to-basics/gross-domestic-product-gdp"),
    "IMF_AFG": ("IMF DSBB: Afghanistan National Accounts", "https://dsbb.imf.org/egdds/dqaf-base/country/AFG/category/NAG00"),
    "FED_INF": ("St. Louis Fed: Money & Inflation Guide", "https://www.stlouisfed.org/education/feducation-video-series/money-and-inflation-explained"),
    "FPP_BOOK": ("Hyndman & Athanasopoulos: Forecasting Textbook", "https://otexts.com/fpp2/"),
}

VIDEOS = {
    "gdp_pc": ("Real GDP Per Capita & Standard of Living (MRU)", "https://www.youtube.com/watch?v=aWtoAwsStqM", "IMF_GDP",
               "Why dividing inflation-adjusted GDP by population is the true yardstick of living standards—and how growing GDP can still leave people poorer."),
    "real_nom": ("Real vs. Nominal GDP & Constant Prices (St. Louis Fed)", "https://www.youtube.com/watch?v=TW_zfbbOu9k", "IMF_GDP",
                 "Step-by-step explanation of stripping out price inflation to measure real economic output."),
    "inflation": ("Inflation & Purchasing Power Explained (MRU)", "https://www.youtube.com/watch?v=RYf362ZyhKs", "FED_INF",
                  "How price inflation erodes flat wages (why 200 in flat cash buys only 186.92 under 7% inflation)."),
    "holt": ("Exponential Smoothing: Holt-Linear & Damped Trend (Prof. P. Jahangiry)", "https://www.youtube.com/watch?v=NOgF1k16_oM", "FPP_BOOK",
             "Walks through the exact Level (L), Trend (T), and Damping (φ) formulas used to project future years from historical series."),
}

TRUST_ICON = {"Stronger": "🟢", "Moderate": "🟡", "Forecast": "🟠"}
TRUST_WHY = {
    "Stronger": "Recorded transactions (customs, MoF accounts, border counts). Can still miss informal flows.",
    "Moderate": "Survey, satellite (GRACE), or national-accounts estimate. True value may vary slightly.",
    "Forecast": "Forward projection sensitive to rainfall/El Niño, border routes, aid, and returns.",
}

# PAST 10 YEARS REAL-WORLD DATA (FY2017 WDI + FY2018–FY2026 World Bank Nov 2026 ADU Annex Tables 3–6)
MACRO_COLS = [
    "Year", "Period_Type", "RealGDP_Growth", "GDP_pc_Growth", "RealGDP_2015USD_M", "NomGDP_USD_M",
    "Pop_M", "RealGDP_pc_USD", "CPI_Avg", "Agri_Gr", "Ind_Gr", "Serv_Gr",
    "DomRev_GDP", "Grants_GDP", "CapExp_GDP", "CurrAcct_GDP", "TradeBal_GDP", "ExRate_AFN",
]
HIST_10YR = pd.DataFrame([
    (2017, "Historical",   2.6,  -0.3, 20082, 18883, 35.7, 563.0,   5.0,  None, None, None, None, None, None,  None,  None, None),
    (2018, "Historical",   1.2,  -1.7, 20323, 18053, 36.7, 553.0,   0.6,  -4.4, 11.1,  1.9, 14.0, 44.1,  9.5, -21.8, -41.9, 73.5),
    (2019, "Historical",   3.9,   0.9, 21118, 18799, 37.9, 558.0,   2.3,  17.5,  4.8, -1.4, 14.2, 38.8,  9.5, -18.7, -35.1, 78.2),
    (2020, "Historical",  -2.4,  -5.4, 20622, 19956, 39.1, 527.8,   5.6,   5.9, -4.6, -5.9, 11.3, 38.1, 10.4, -21.6, -39.1, 76.9),
    (2021, "Historical", -20.7, -22.6, 16345, 14266, 40.0, 408.6,   7.8,  -9.8,-12.8,-30.1, 11.1, 25.4,  4.1, -15.8, -34.8, 87.7),
    (2022, "Historical",  -6.2,  -7.6, 15325, 14502, 40.6, 377.7,  10.6,  -6.6, -5.7, -6.5, 15.1, 25.5,  0.8, -18.8, -42.2, 88.5),
    (2023, "Historical",   2.3,   0.1, 15673, 17476, 41.5, 378.1,  -7.7,   2.2,  1.8,  1.5, 15.6, 18.3,  1.3, -17.6, -44.6, 77.3),
    (2024, "Historical",   1.9,  -1.0, 15966, 17940, 42.6, 374.4,  -4.3,   2.6,  1.9,  0.5, 19.2, 16.1,  1.8, -28.3, -62.9, 70.3),
    (2025, "Estimate",     4.8,  -5.6, 16738, 20301, 47.3, 353.6,   3.6,  -5.0, 10.0, 10.3, 20.3, 13.3,  1.3, -36.1, -68.9, 67.8),
    (2026, "Estimate",     3.0,  -3.3, 17246, 23080, 50.4, 342.1,   7.0,   8.0,  7.0, -1.5, 19.3, 10.1,  1.3, -34.2, -64.4, 65.0),
], columns=MACRO_COLS)

WB_OFFICIAL = pd.DataFrame([
    (2027, "WB Official", 3.3, 0.6, 17811, 24755, 51.8, 344.0, 5.0),
    (2028, "WB Official", 3.5, 0.8, 18429, 25792, 53.1, 346.9, 5.0),
], columns=["Year", "Period_Type", "RealGDP_Growth", "GDP_pc_Growth", "RealGDP_2015USD_M", "NomGDP_USD_M", "Pop_M", "RealGDP_pc_USD", "CPI_Avg"])

# PUBLISHED UN DESA WORLD POPULATION PROSPECTS 2024 ANNUAL GROWTH RATES (FY2027–FY2036)
UN_DESA_POP_GR = {
    2027: 2.78, 2028: 2.51,
    2029: 2.652, 2030: 2.668, 2031: 2.605, 2032: 2.515,
    2033: 2.493, 2034: 2.318, 2035: 2.281, 2036: 2.279,
}
FAO_TRWR_MM3 = 65330.0  # FAO AQUASTAT long-term annual renewable freshwater (65,330 Mm³/yr)

NSIA_INDUSTRY = pd.DataFrame([
    ("Manufacturing", 92212, 55.9, 8.9, "Food/beverages, carpets, cement, soap, local pharma formulation (API inputs +117% Apr–Sep 2026)."),
    ("Mining & Quarrying", 25141, 15.2, 2.4, "Coal (Pakistan exports stopped FY26), gold, gemstones, lead & zinc; domestic demand offset coal drop."),
    ("Utilities (Power, Gas, Water)", 24938, 15.1, 2.4, "Hydropower = 71.7% of domestic generation; ~80% of total electricity imported; solar expanding."),
    ("Construction", 22721, 13.8, 2.2, "Led Industry's +7.0% FY26 rebound via returnee housing & public works (cement imports +17.2% to 3.39M t)."),
], columns=["Sub-Industry", "NSIA Real GVA (AFN M)", "% of Industry", "% of Total GVA", "Real-World Drivers (NSIA & WB)"])

SERVICES_SUB = pd.DataFrame([
    ("Wholesale & Retail Trade", "~19% non-farm (+17.9% FY23/24)", "🔴 Pressured", "Import distribution ($16.6B) & bazaars; 60% of informal firms resell goods. Squeezed by rerouting costs.", "WB ADU 2024–26"),
    ("Government & Public Admin", "Wage bill = 12.2% nominal GDP", "🟡 Cash-capped", "Security 46.3%, Education 15.6%, Governance 8.6% of on-budget spend; paid digitally via banks.", "WB ADU Nov 2026"),
    ("Transport, Storage & Comm.", "51,941M AFN (11.1% Services / 5.0% GVA)", "🔴 Contracted", "Trucking, air cargo (+65% air exports to $183M) & telecom; hit by border closure & freight spikes.", "NSIA Dec 25 & WB"),
    ("Real Estate & Hospitality", "Part of 415,760M AFN other Services", "🟡 High rents", ">6M returnees pushed urban rents up (+5.5% YoY ADB), lifting non-food inflation (+7.4% Sep 26).", "WB, ADB & NSIA"),
    ("Education & Health Services", "On-budget: Edu 15.6%, Health 2.2%", "🔴 Contracting", "Health -15.2%, Education -9.0% (ADB FY25); aid cuts hit 440+ clinics (UNDP).", "ADB Apr 26 & UNDP"),
    ("Finance & Microfinance", "$3.54B bank assets (<10% banked)", "🟡 Microfin +50%", "Bank profits down 90% on provisioning (ADB); Islamic microfinance grew +50% YoY to 72k+ clients.", "WB, ADB & DAB"),
], columns=["Service Sub-Sector", "Published Scale / Share", "FY26 Trend", "Real-World Evidence", "Source"])

AGRI_WATER = pd.DataFrame([
    ("Wheat & Cereals (Staple)", "5.15M t in 2026 (+13.4%; 4.52M t irrigated @ 3.4 t/ha). Drove ~90% of FY26 GDP growth (+2.6 of 3.0 pp).",
     "Helmand (0.95M t = 18%), Kunduz, Farah, Takhar, Kandahar, Baghlan, Nimroz (7 surplus; 27 deficit).",
     "Helmand & Panj-Amu", "Helmand 790–1,100 | Panj-Amu 2,590–3,030", "🔴 High Risk in South/West (solar wells -3m/yr; -0.41 pp/yr drought drag)", "MAIL 1405, WB, FAO"),
    ("Horticulture: Dried & Fresh Fruits", "34% of Agri GDP (~6.7% total GDP, >2M jobs). Dried fruit $667M (2025); H1 1405 $223.5M (figs $96M, raisins $69M); Grapes 197× RCA.",
     "Kandahar, Helmand, Herat, Kabul, Parwan, Kapisa, Nangarhar, Farah, Balkh.",
     "Helmand, Kabul, Harirud", "Kabul 430–1,080 | Harirud 620–1,600", "🔴 Severe Stress (Kabul 4× overdraft; fresh exports -88% → dry/process)", "FAO/MAIL, WB, NSIA, OEC"),
    ("Medicinal Plants & Spices (Saffron)", "Highest return per kg & drop of water. H1 1405 $136.9M (NSIA); Saffron $43M (WB). Spice seeds = 323× global RCA.",
     "Herat (saffron hub), Badghis, Balkh, Samangan, Takhar, Baghlan.",
     "Harirud & Northern", "Northern 380–870 | Harirud 620–1,600", "🟡 Best Water-Smart Fit (low water, storable, air-freight viable in dry basins)", "NSIA, WB, OEC"),
    ("Livestock & Dairy (Wool/Carpets)", "15% of Agri GDP (~3.8% total GDP, ~$684M, 1.1M livelihoods). Supplies carpets (204× RCA) & meat exports.",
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

BASIN_WATER = pd.DataFrame([
    ("Panj-Amu (Northeast)", 2590, 3030, "🟢 >1,700 (No stress)", "Badakhshan, Takhar, Kunduz, Baghlan", "Irrigated wheat, rice, cotton, Qosh Tepa source; rapid glacier retreat"),
    ("Harirud-Murghab (West)", 620, 1600, "🟠 Stress / Scarcity", "Herat, Badghis, Ghor", "Saffron, grapes, pistachios, Salma & Pashdan dams; rapid GRACE drying"),
    ("Helmand (South & SW)", 790, 1100, "🟠 Stress / Scarcity", "Helmand, Kandahar, Farah, Nimroz, Zabul, Ghazni", "18% national wheat, grapes, cotton; worst drought GDP drag (-0.41 pp/yr)"),
    ("Kabul / Indus (East & Central)", 430, 1080, "🟠 Stress / Scarcity", "Kabul, Nangarhar, Parwan, Kapisa, Logar, Kunar", "Citrus, grapes, veg, pine nuts; Kabul aquifer 4× overdraft (-25m to -90m)"),
    ("Northern Basin", 380, 870, "🔴 Scarcity (<1,000)", "Balkh, Jawzjan, Faryab, Sar-e-Pul, Samangan", "Rainfed wheat, melons, almonds, livestock; Qosh Tepa target; high hunger"),
], columns=["River Basin", "Low (m³/person/yr)", "High (m³/person/yr)", "Falkenmark Status", "Key Provinces", "Crops & Water Reality"])

ORG_REGISTRY = [
    ("World Bank", "Macro", "Real GDP Growth", "3.0% (FY26) → 3.3% (FY27) → 3.5% (FY28)", "FY26–28", "Moderate", "WB_ADU"),
    ("World Bank", "Macro", "Real GDP per Capita", "-3.3% (FY26), 3rd straight decline ($342 in 2015 USD)", "FY26", "Moderate", "WB_ADU"),
    ("World Bank", "Prices", "Average CPI Inflation", "7.0% (FY26), easing to 5.0% (FY27–28)", "FY26–28", "Moderate", "WB_ADU"),
    ("Asian Development Bank", "Macro", "Real GDP Growth", "1.5% (2026) → 2.2% (2027) — cautious due to El Niño & trade", "2026–27", "Forecast", "ADB_DEC"),
    ("Asian Development Bank", "Prices & Energy", "CPI & Oil Outlook", "CPI 3.6% (2026) → 8.0% (2027); Brent $97 (2026) / $85 (2027)", "2026–27", "Forecast", "ADB_DEC"),
    ("UNDP", "Poverty", "Subsistence Insecurity", "74% nationally (~28M) & 92% of recent returnees cannot meet basic needs", "2025–26", "Moderate", "UNDP"),
    ("UNDP", "Jobs & Health", "Jobs, Clinics & Water", "3% formal jobs & 78% casual labor in return areas; 440+ clinics hit; water access 59%→44%", "2025–26", "Moderate", "UNDP"),
    ("IPC", "Food", "Acute Hunger (Phase 3+)", "15.9M (32%) post-harvest → 19.2M (38%) Nov 2026–Apr 2027 (5.1M Emergency)", "2026–27", "Forecast", "IPC"),
    ("WFP", "Labor & Aid", "Wages & Funding Gap", "1.97 workdays/wk (-14%); pay buys 20 kg flour (-27%); $501M gap through May 2027", "2026–27", "Moderate", "WFP"),
    ("UN OCHA", "Humanitarian", "HNRP 2027 Appeal", "16.3M People in Need (10.1M targeted, 7.3M prioritized); $1.64B appeal ($1.28B priority)", "2027", "Forecast", "OCHA"),
    ("UNHCR / IOM", "Demographics", "Cross-Border Returns", "1,468,120 returns in 2026 (to Nov 28, incl. 701,400 deportations); 2.64M refugees abroad", "2026", "Stronger", "UNHCR"),
    ("UN DESA", "10-Yr Demographics", "WPP 2024 Population Path", "Annual growth 2.65% (2029) tapering to 2.28% (2036), adding ~11.2M people in 2028–36", "2027–36", "Forecast", "UN_DESA"),
    ("FAO / USDA / MAIL", "Agriculture", "Wheat & Horticulture", "5.15M t wheat (+13.4%); horticulture = 34% agri GDP; ~4.1–4.6M t cereal imports", "2026/27", "Moderate", "FAO"),
    ("NSIA", "Sectors & Trade", "GVA by Activity & Trade", "Manufacturing 92.2B AFN (55.9% Industry); H1 1405 exports $598.5M vs imports $6,656.6M", "1403–05", "Stronger", "NSIA_TE"),
    ("World Bank (Water)", "Water", "Depletion & WASH Cost", "-4.9B m³/yr lost since 2003; IWRM 12/100; WASH disease $630M/yr (3.5% GDP)", "2003–26", "Moderate", "WB_ADU"),
]

LIVE_IND = {
    "GDP per person (US$)": ("NY.GDP.PCAP.CD", True), "Economic growth (%)": ("NY.GDP.MKTP.KD.ZG", True),
    "Inflation (%)": ("FP.CPI.TOTL.ZG", False), "Foreign direct investment (% of GDP)": ("BX.KLT.DINV.WD.GD.ZS", True),
    "Electricity access (%)": ("EG.ELC.ACCS.ZS", True), "Basic drinking water (%)": ("SH.H2O.BASW.ZS", True),
    "Life expectancy (years)": ("SP.DYN.LE00.IN", True), "Child deaths per 1,000": ("SH.DYN.MORT", False),
    "Internet users (%)": ("IT.NET.USER.ZS", True), "Women in labor force (%)": ("SL.TLF.CACT.FE.ZS", True),
}
PEERS = {"AFG": "Afghanistan", "PAK": "Pakistan", "UZB": "Uzbekistan", "TJK": "Tajikistan", "IRN": "Iran", "BGD": "Bangladesh", "NPL": "Nepal"}

DECISION_ACTIONS = [
    ("Winter food & nutrition surge", "Humanitarian", "Immediate (Winter 26–27)", "Deliver & Scale",
     "19.2M projected in IPC 3+ (5.1M Emergency); WFP $501M gap; OCHA $1.64B 2027 appeal.",
     "Target emergency food/cash & nutrition clinics in 7 Phase-4 provinces (Badakhshan, Badghis, Daykundi, rural Ghazni, Ghor, Samangan, Sar-e-Pul).",
     "Donor / Humanitarian Agency", "IPC Phase 3+/4 share & clinic admissions"),
    ("Cash-for-work canal & karez repair", "Jobs & Water", "Immediate (2026–2028)", "Deliver & Scale",
     "Casual work down 14% (1.97 days/wk); 1/3 irrigable land idle due to maintenance.",
     "Fund labor-intensive rehab of existing canals, karezes & watersheds in high-return provinces (3–5× benefit-cost vs new builds).",
     "Donor / Humanitarian Agency", "Casual workdays/week & irrigated ha"),
    ("Protect 2027–28 harvests & El Niño buffer", "Agriculture", "Near-Term (2027)", "Deliver & Scale",
     "Urea +27% YoY; very strong El Niño (ADB Dec 26); drought cuts GDP growth from 3.3% to 0.5%.",
     "Ensure fertilizer affordability, sustain seed support to 2.3M smallholders, and keep Central Asia grain corridors fluid.",
     "Policymaker / Ministry", "Annual wheat output (M tons) & urea price"),
    ("Kabul water-loss & recharge pilot", "Water Security", "Near-Term (2027–29)", "Deliver & Scale",
     "Kabul pumps 4× recharge (127M vs 33M m³/yr); informal settlements spend 15–30% of income on water.",
     "Launch aquifer recharge pilots, borehole registries, licensed water kiosks & finish stalled MTP1 water lots.",
     "Policymaker / Ministry", "Kabul water table & non-revenue water %"),
    ("Diversify & de-risk trade corridors", "Trade & Logistics", "Medium-Term (2027–30)", "Prepare & De-Risk",
     "97% of imports rely on Iran & Central Asia; corridor disruption cuts growth to 1.2%.",
     "Facilitate Hairatan/Torghundi rail transit, hold wheat/fuel/fertilizer reserves, and pursue Pakistan border reopening.",
     "Private Investor / Trader", "Top-2 corridor import share & transit days"),
    ("Shift exports to storable, water-smart crops", "Private Sector", "Medium-Term (2027–32)", "Build the Platform",
     "Fresh produce fell -88%, while dried figs ($96M), saffron ($43M), medicinal plants ($136.9M) & cotton ($94M) grew.",
     "Invest in drying/cold storage, spice/saffron processing in dry northern/western basins, and local pharma (+117% APIs).",
     "Private Investor / Trader", "Processed agro, saffron & dried-fruit exports ($M)"),
    ("Expand digital payments & microfinance", "Finance", "Medium-Term (2027–32)", "Build the Platform",
     "<10% adult accounts; 1.9 POS/100k adults; Islamic microfinance grew +50% YoY to 72k+ clients.",
     "Scale low-cost QR/USSD mobile rails, support microfinance windows, and help top-10% informal firms formalize.",
     "Private Investor / Trader", "Active microfinance clients & QR volume"),
    ("Restore women's education & workforce access", "Human Capital", "Immediate → 2036", "Prepare & De-Risk",
     "HCI+ score 80/325 (lowest globally); women's exclusion shrinks long-run labor force & health/WASH delivery.",
     "Restore girls' schooling & women's employment; sustain women-led local WASH/health delivery channels.",
     "Policymaker / Ministry", "Female labor participation & schooling years"),
    ("Broaden direct tax & lift capital budget", "Fiscal Policy", "Medium-Term (2027–32)", "Prepare & De-Risk",
     "Domestic revenue strong (19.3% GDP), but capital spend is 1.3% GDP vs 2.9% peer median.",
     "Expand digital direct/property taxes and raise capital spending toward water, power, and roads.",
     "Policymaker / Ministry", "Capital spending (% GDP) & direct tax share"),
    ("Transboundary water treaties & major dams", "Strategic Infra", "Long-Term (2029–36)", "Appraise for Later",
     "Qosh Tepa & large dams carry high O&M cost & downstream risks (0.7–6% Uzbekistan GDP risk).",
     "Require independent feasibility, O&M financing, and basin-level water treaties before major capital commitments.",
     "Researcher / General Public", "Basin agreements & verified O&M funding"),
]

# ---------------------------------------------------------------------------
# 4. 10-YEAR FORWARD ENGINE (FY2027–FY2036) — 100% REAL-WORLD CALIBRATED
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


def build_10yr_pathways():
    specs = {
        "Status-Quo Baseline (WB Steady-State)": {2027: 3.3, 2028: 3.5, "lt": 3.5},
        "Climate & Corridor Stress (Downside)":  {2027: 2.2, 2028: 2.1, "lt": 2.1},
        "Reform, Trade & Water Recovery (Upside)": {2027: 4.5, 2028: 4.8, "lt": 5.2},
    }
    all_rows = []
    for pname, sp in specs.items():
        rgdp, pop, prev_pc = 17246.0, 50.4, 342.1
        for yr in range(2027, 2037):
            g = sp.get(yr, sp["lt"])
            pgr = UN_DESA_POP_GR[yr]
            rgdp = rgdp * (1.0 + g / 100.0)
            pop = pop * (1.0 + pgr / 100.0)
            pc = rgdp / pop
            pc_gr = (pc / prev_pc - 1.0) * 100.0
            prev_pc = pc
            all_rows.append({
                "Year": yr, "Pathway": pname,
                "Horizon": "Official Window (2027–28)" if yr <= 2028 else "Structural Extension (2029–36)",
                "RealGDP_Growth": round(g, 2), "Pop_Growth": round(pgr, 2),
                "Pop_M": round(pop, 2), "RealGDP_2015USD_M": round(rgdp, 0),
                "RealGDP_pc_USD": round(pc, 1), "GDP_pc_Growth": round(pc_gr, 2),
                "Water_m3_pc": round(FAO_TRWR_MM3 / pop, 0),
            })
    return pd.DataFrame(all_rows)


def simulate_custom_10yr(border, weather, corridor, extra_ret_m, aid, reform, anchor="World Bank Baseline"):
    base_27, base_28, base_lt = (2.2, 2.5, 2.6) if anchor == "ADB Cautious (2.2%)" else (3.3, 3.5, 3.5)
    base_cpi = 8.0 if anchor == "ADB Cautious (2.2%)" else 5.0
    b_adj = {"Closed (Baseline)": (0.0, 0.0, 0.0), "Partial Reopen": (0.6, 0.6, 0.5), "Full Reopen": (1.2, 1.0, 0.8)}[border]
    w_adj = {"Recurring Drought (-0.5 to -2.8 pp)": (-2.8, -0.8, -0.6), "Normal Weather (Baseline)": (0.0, 0.0, 0.0), "Irrigation Rehab + Good Rain": (0.8, 0.6, 0.5)}[weather]
    c_adj = {"Stable (Baseline)": (0.0, 0.0, 0.0), "Periodic Friction": (-1.0, -0.6, -0.4), "Severe Disruption": (-2.1, -1.3, -0.8)}[corridor]
    a_adj = {"Steep Aid Cut": (-0.9, -0.8, -0.4), "Gradual Decline (Baseline)": (0.0, 0.0, 0.0), "Stabilized Aid": (0.5, 0.4, 0.2)}[aid]
    r_adj = {"Status Quo (Baseline)": (0.0, 0.0, 0.0), "Canal Rehab + SME Finance": (0.4, 0.8, 0.9), "Full Reform (+Women's Work & Water)": (0.7, 1.3, 1.7)}[reform]

    rgdp, pop, prev_pc = 17246.0, 50.4, 342.1
    rows = []
    for yr in range(2027, 2037):
        idx_t = 0 if yr == 2027 else (1 if yr == 2028 else 2)
        bg = base_27 if yr == 2027 else (base_28 if yr == 2028 else base_lt)
        ret_add = extra_ret_m if yr <= 2029 else extra_ret_m * 0.25
        pgr = UN_DESA_POP_GR[yr] + (ret_add / pop) * 100.0
        ret_gdp = 0.44 * ((ret_add / pop) * 100.0)
        g = bg + b_adj[idx_t] + w_adj[idx_t] + c_adj[idx_t] + a_adj[idx_t] + r_adj[idx_t] + ret_gdp
        rgdp = rgdp * (1.0 + g / 100.0)
        pop = pop * (1.0 + pgr / 100.0)
        pc = rgdp / pop
        pc_gr = (pc / prev_pc - 1.0) * 100.0
        prev_pc = pc
        cpi = max(1.0, base_cpi - (0.8 if border == "Full Reopen" else 0.0) + (2.0 if "Drought" in weather and yr == 2027 else 0.0) + (2.0 if corridor == "Severe Disruption" and yr <= 2028 else 0.0))
        rows.append({
            "Year": yr, "RealGDP_Growth": round(g, 2), "Pop_Growth": round(pgr, 2),
            "Pop_M": round(pop, 2), "RealGDP_2015USD_M": round(rgdp, 0),
            "RealGDP_pc_USD": round(pc, 1), "GDP_pc_Growth": round(pc_gr, 2),
            "CPI_Est": round(cpi, 1), "Water_m3_pc": round(FAO_TRWR_MM3 / pop, 0),
        })
    return pd.DataFrame(rows)

# ---------------------------------------------------------------------------
# 5. GUIDED 7-STEP / 19-SUB-STEP NAVIGATION ARCHITECTURE
# ---------------------------------------------------------------------------
JOURNEY = [
    (1, "The Big Picture (Past 10 Yrs)", 1, "1.1 Headline Paradox & 10-Yr Record", "Why total GDP grew (+3.0%) in FY2026 while real income per person fell (-3.3%)."),
    (1, "The Big Picture (Past 10 Yrs)", 2, "1.2 Personal Wallet Calculator & Math", "See how -3.3%, 7% inflation, and -27% labor losses affect one person's wallet—with full written steps & video."),
    (2, "Multi-Org Reality Check", 1, "2.1 World Bank vs. ADB Split", "Compare World Bank (Nov 2026) and Asian Development Bank (Dec 2026) forecasts side by side."),
    (2, "Multi-Org Reality Check", 2, "2.2 10-Institution Real-World Registry", "Cross-check WB, ADB, UNDP, IPC, WFP, OCHA, UNHCR, UN DESA, FAO & NSIA."),
    (3, "People, Jobs & Finance", 1, "3.1 Food Security & Winter Hunger", "Why a strong 5.15M ton wheat harvest still leaves 19.2M facing winter hunger (IPC/WFP/OCHA)."),
    (3, "People, Jobs & Finance", 2, "3.2 Casual Wages (-27%) & Informal Firms", "Written formula for flour purchasing power plus the 5.9× formal-vs.-informal productivity gap."),
    (3, "People, Jobs & Finance", 3, "3.3 Banking, Cash & Microfinance", "Cash dominance, 1.9 POS/100k adults, banking profit drop (-90%), and +50% microfinance growth."),
    (4, "Sectors, Crops, Budget & Trade", 1, "4.1 Services (46.3%) & Industry (16.7%)", "Exact NSIA sub-industry GDP shares and World Bank/ADB sub-service evidence."),
    (4, "Sectors, Crops, Budget & Trade", 2, "4.2 Agriculture (37.0%): Crops & Water", "Which crops yield the highest GDP/export returns, where they grow, and river-basin water levels."),
    (4, "Sectors, Crops, Budget & Trade", 3, "4.3 Government Budget & Tax Flow", "Domestic revenue (19.3% GDP) vs. low capital spend (1.3% GDP) and falling off-budget grants."),
    (4, "Sectors, Crops, Budget & Trade", 4, "4.4 Trade Corridors & Rerouting", "97% import reliance on Iran & Central Asia, fresh-produce collapse (-88%), and storable winners."),
    (5, "Water Crisis & Infrastructure", 1, "5.1 5 River Basins & Water Curve to 2036", "GRACE -4.9B m³/yr depletion, Kabul 4× overdraft, WASH $630M/yr cost, and Falkenmark scarcity curve."),
    (5, "Water Crisis & Infrastructure", 2, "5.2 Qosh Tepa, Dams & Investment Gaps", "Scale check for Qosh Tepa, TAPI, CASA-1000, major dams, and the 5 biggest capital gaps."),
    (6, "20-Yr Outlook (2017–2036)", 1, "6.1 Past 10 Yrs → Next 10 Yrs Pathways", "Full 20-year Real GDP, Per-Capita Income & Water outlook (3 real-world calibrated pathways + written math & video)."),
    (6, "20-Yr Outlook (2017–2036)", 2, "6.2 Interactive 10-Yr Scenario & Wallet", "Stress-test borders, drought, corridors, returnees & reforms through 2036 with live written calculations."),
    (6, "20-Yr Outlook (2017–2036)", 3, "6.3 Live World Bank API Regional Peers", "Live benchmark against Pakistan, Uzbekistan, Tajikistan, Iran, Bangladesh & Nepal."),
    (7, "Decision Plan & Video Hub", 1, "7.1 Active 10-Yr Forecast & Wallet Brief", "Summary of your custom 2027–2036 macro outlook and personal wallet trajectory."),
    (7, "Decision Plan & Video Hub", 2, "7.2 Urgency × Feasibility Action Matrix", "Prioritized decisions sequenced by World Bank quadrant, horizon, and decision lens."),
    (7, "Decision Plan & Video Hub", 3, "7.3 Calculation Videos, Sources & Export", "Playable calculation videos, full official reference directory & one-click CSV/Markdown exports."),
]
MAIN_STEPS = list(dict.fromkeys((r[0], r[1]) for r in JOURNEY))

ROLE_TIPS = {
    "Policymaker / Ministry": {
        1: "Total GDP (+3.0%) is outpaced by population (+6.6%)—only investment-led job creation can reverse 3 straight years of falling per-capita income.",
        2: "ADB (1.5% growth, 8.0% 2027 CPI) warns of El Niño and energy risks—budget conservatively for the downside.",
        3: "Fixing grid outages and digital payments unlocks 4–6× higher productivity among informal firms.",
        4: "Manufacturing (55.9% of Industry) & Horticulture (34% of Agri GDP) lead value-add, yet capital spend is 1.3% GDP and agriculture gets 1.1% on-budget.",
        5: "Water scarcity will push national availability near 1,000 m³/person by 2036. Canal/karez rehab yields 3–5× higher returns than new builds.",
        6: "Compare the 10-year pathways: status-quo 3.5% growth takes until 2036 just to recover FY2024 income ($374); reform + open trade accelerates recovery.",
        7: "Sequence Deliver & Scale actions first (7.2), verify methodology videos, and export your executive brief (7.3).",
    },
    "Donor / Humanitarian Agency": {
        1: "Aid dropped from 16.1% to 10.1% of GDP in two years, amplifying household distress despite a 5.15M ton wheat harvest.",
        2: "Triangulate IPC (19.2M winter hunger), OCHA ($1.64B 2027 appeal, 16.3M in need), and WFP ($501M immediate gap).",
        3: "Casual workers average 1.97 days/wk (-27% flour power) and 92% of recent returnees cannot meet basic needs.",
        4: "27 of 34 provinces have wheat deficits and 440+ clinics were hit by aid cuts—basic services remain heavily off-budget.",
        5: "Universal basic WASH ($164M/yr) costs nearly the same as the $144M/yr donors already spend treating preventable WASH disease.",
        6: "Use the 10-year population (+11M by 2036) & climate downside curves to plan multi-year resilience vs. emergency cycles.",
        7: "Filter high-feasibility third-party delivery programs in 7.2 and export your brief in 7.3.",
    },
    "Private Investor / Trader": {
        1: "Private investment fell to 8% of GDP—resilience comes from import-substitution and storable value-add sectors.",
        2: "Watch the 2027 CPI divergence (WB 5.0% vs. ADB 8.0%) and H1 1405 trade gap ($6.66B imports vs. $598.5M exports).",
        3: "Formal firms generate 5.9× higher sales per worker; Islamic microfinance (+50% YoY) and QR/USSD payments are underserved.",
        4: "Manufacturing leads Industry (55.9%); in Agriculture, dried fruits ($667M), medicinal plants ($136.9M), saffron ($43M), cotton ($94M) & pharma APIs (+117%) beat exposed fresh produce (-88%).",
        5: "Site new ventures around basin water security (Northern 380–870 m³ vs Panj-Amu 2,590–3,030 m³) and solar power.",
        6: "Stress-test 10-year consumer demand under Pakistan border reopening vs. corridor disruption in 6.2.",
        7: "Filter 'Build the Platform' private-sector plays in 7.2 and download your custom strategy brief in 7.3.",
    },
    "Researcher / General Public": {
        1: "Start with the 10-year historical record (1.1), then test any income in the Personal Wallet Calculator (1.2).",
        2: "Compare 10 verified global organizations and see why published GDP and population numbers differ.",
        3: "Look beneath macro GDP at flour wages, household debt, informal businesses, and banking trust.",
        4: "Inspect exact sub-industries, services, top-return crops, growing provinces, and river-basin water levels.",
        5: "Explore how climate drying and population growth push Afghanistan toward water scarcity over the next decade.",
        6: "Examine the full 20-year arc (FY2017–FY2036)—clearly separating real history, official forecasts, and evidence-calibrated 10-year pathways.",
        7: "Review your summary (7.1), explore the action matrix (7.2), and watch the calculation videos or export datasets (7.3).",
    },
}

DEFAULTS = {
    "pos": 0, "sc_anchor": "World Bank Baseline", "sc_border": "Closed (Baseline)",
    "sc_weather": "Normal Weather (Baseline)", "sc_corridor": "Stable (Baseline)",
    "sc_extra_ret": 0.0, "sc_aid": "Gradual Decline (Baseline)",
    "sc_reform": "Status Quo (Baseline)", "wallet_base": 200.0, "wallet_unit": "USD ($)",
}
for k, v in DEFAULTS.items():
    st.session_state.setdefault(k, v)

def set_pos(p): st.session_state.pos = max(0, min(len(JOURNEY) - 1, int(p)))
def jump_main(m): st.session_state.pos = next(i for i, r in enumerate(JOURNEY) if r[0] == m)
def cite(*keys): st.caption("Sources: " + " · ".join(f"[{SOURCES[k][0]}]({SOURCES[k][1]})" for k in keys if k in SOURCES))
def fmt_w(amt, u): return f"${amt:,.2f}" if u == "USD ($)" else (f"{amt:,.2f} AFN" if u == "AFN (؋)" else f"{amt:,.2f}")

def show_video_card(vkey):
    title, url, gkey, summary = VIDEOS[vkey]
    gname, gurl = SOURCES[gkey]
    with st.container(border=True):
        st.markdown(f"**🎬 Explainer Video:** [{title}]({url})")
        st.caption(summary)
        c1, c2 = st.columns([1.4, 1.0])
        with c1: st.video(url)
        with c2:
            st.markdown(f"**📘 Official Methodology & Guides**\n- [{gname}]({gurl})\n- [Watch directly on YouTube]({url})\n- [World Bank ADU Nov 2026 PDF]({SOURCES['WB_ADU'][1]})")

def nav_bar(tag):
    p, n = st.session_state.pos, len(JOURNEY)
    c1, c2, c3 = st.columns([1.5, 2.0, 1.5])
    if p > 0:
        c1.button(f"← {JOURNEY[p - 1][3]}", key=f"prev_{tag}_{p}", use_container_width=True, on_click=set_pos, args=(p - 1,))
    c2.markdown(f"<div style='text-align:center;padding-top:8px;font-size:.86rem;font-weight:700;color:#0e4437;'>Stop {p + 1} of {n} · Step {JOURNEY[p][0]}.{JOURNEY[p][2]}</div>", unsafe_allow_html=True)
    if p < n - 1:
        c3.button(f"Next: {JOURNEY[p + 1][3]} →", key=f"next_{tag}_{p}", type="primary", use_container_width=True, on_click=set_pos, args=(p + 1,))

# ---------------------------------------------------------------------------
# 6. SIDEBAR, HERO BANNER & SUB-STEP SELECTOR
# ---------------------------------------------------------------------------
cur_pos = st.session_state.pos
cur_main, cur_mtitle, cur_sub, cur_stitle, cur_sdesc = JOURNEY[cur_pos]
sub_idxs = [i for i, r in enumerate(JOURNEY) if r[0] == cur_main]

with st.sidebar:
    st.markdown("## 🧭 20-Year Guided Tour")
    role = st.selectbox("Your decision lens", list(ROLE_TIPS.keys()))
    st.progress((cur_pos + 1) / len(JOURNEY))
    st.caption(f"Progress: **Stop {cur_pos + 1} of {len(JOURNEY)}** (Step {cur_main}.{cur_sub})")

    mlabs = [f"Step {n} · {t}" for n, t in MAIN_STEPS]
    cm = mlabs.index(st.radio("Main Steps (7):", mlabs, index=cur_main - 1)) + 1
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
    st.caption("• **Past 10 Yrs:** FY2017–2026 (Real Data)\n• **Official Proj:** FY2027–2028 (WB/ADB)\n• **Next-Decade Pathways:** FY2029–2036 (UN DESA + WB Elasticities)\n• **Verified:** 31 Dec 2026")
    with st.expander("Data Confidence Legend"):
        for k, ic in TRUST_ICON.items():
            st.markdown(f"{ic} **{k}:** {TRUST_WHY[k]}")

st.html(f"""<div class="hero-box">
  <div class="hero-meta">
    <span class="hero-tag">Step {cur_main} of 7 · Sub-Step {cur_main}.{cur_sub}</span>
    <span class="hero-tag">20-Year Span: FY2017 – FY2036</span>
    <span class="hero-tag">100% Real-World Sources · Verified Dec 2026</span>
  </div>
  <h1>🇦🇫 Afghanistan Economy: Past 10 Years & Next 10 Years Decision Dashboard</h1>
  <p>Total GDP grew <strong>+3.0%</strong> in FY2026, yet real income per person fell <strong>-3.3%</strong>. Explore clean static visuals, visible step-by-step calculations, sub-sector & crop water geography, explainer videos, and a data-driven 2027–2036 outlook.</p>
</div>""")

nav_bar("top")
if len(sub_idxs) > 1:
    for col, ji in zip(st.columns(len(sub_idxs)), sub_idxs):
        col.button(f"● {JOURNEY[ji][3]}" if ji == cur_pos else JOURNEY[ji][3], key=f"sp_{ji}", type="primary" if ji == cur_pos else "secondary", use_container_width=True, on_click=set_pos, args=(ji,))

st.html(f"""<div class="step-card"><div class="step-kicker">Step {cur_main}: {cur_mtitle} ▸ Sub-Step {cur_main}.{cur_sub}</div><h2>{cur_stitle}</h2><p>{cur_sdesc}</p></div>
<div class="lens-strip"><strong>🎯 Decision Lens ({role}):</strong> {ROLE_TIPS[role][cur_main]}</div>""")

# ---------------------------------------------------------------------------
# 7. ALL 19 GUIDED SUB-STEPS
# ---------------------------------------------------------------------------
key = (cur_main, cur_sub)

if key == (1, 1):
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Real GDP Growth (FY26)", "3.0%", "-1.8 pp vs FY25")
    k2.metric("Real GDP / Person (FY26)", "-3.3%", "$342 (3rd straight fall)")
    k3.metric("Winter Hunger (IPC 3+)", "19.2M", "+3.3M vs post-harvest", delta_color="inverse")
    k4.metric("Top 2 Trade Corridors", "97%", "Iran & Central Asia", delta_color="off")

    with st.container(border=True):
        st.html("<div class='chart-title'>10-Year Divergence: Total Real GDP vs. Real Income per Person (FY2017–FY2026)</div><div class='chart-sub'>Indexed to FY2018 = 100 (Constant 2015 USD). After 2022, total output recovered +12.5% while per-person income kept falling as >6M refugees returned.</div>")
        b_gdp = float(HIST_10YR.loc[HIST_10YR["Year"] == 2018, "RealGDP_2015USD_M"].iloc[0])
        b_pc = float(HIST_10YR.loc[HIST_10YR["Year"] == 2018, "RealGDP_pc_USD"].iloc[0])
        idx_df = pd.DataFrame({
            "Year": HIST_10YR["Year"],
            "Total Real GDP (2018=100)": (HIST_10YR["RealGDP_2015USD_M"] / b_gdp * 100).round(1),
            "Real GDP per Person (2018=100)": (HIST_10YR["RealGDP_pc_USD"] / b_pc * 100).round(1),
        }).melt("Year", var_name="Series", value_name="Index")
        end_pts = idx_df[idx_df["Year"] == 2026]
        lines = alt.Chart(idx_df).mark_line(point=alt.OverlayMarkDef(size=55), strokeWidth=3).encode(
            x=alt.X("Year:O", title="Fiscal Year"),
            y=alt.Y("Index:Q", title="Index (FY2018 = 100)", scale=alt.Scale(domain=[55, 112])),
            color=alt.Color("Series:N", scale=alt.Scale(range=[PALETTE["teal"], PALETTE["crimson"]])),
        )
        labels = alt.Chart(end_pts).mark_text(align="left", dx=8, fontWeight="bold", fontSize=12).encode(
            x="Year:O", y="Index:Q", text=alt.Text("Index:Q", format=".1f"),
            color=alt.Color("Series:N", scale=alt.Scale(range=[PALETTE["teal"], PALETTE["crimson"]]), legend=None),
        )
        rule = alt.Chart(pd.DataFrame({"Year": [2021]})).mark_rule(strokeDash=[5, 4], color="#64748b").encode(x="Year:O")
        render_static_chart(lines + labels + rule, height=320)
        cite("WB_ADU", "WB_WDI")

    st.html("<div class='calc-card'><div class='calc-title'>📐 How It Is Calculated: Why +3.0% GDP Growth Produces -3.3% Per Person</div></div>")
    st.markdown(
        "1. **Measure Total Real Output (inflation already removed, Constant 2015 USD):** FY2025 = **$16,738M** → FY2026 = **$17,246M** → `(17,246 − 16,738) ÷ 16,738 =` **`+3.04%`** *(reported **+3.0%**)*.\n"
        "2. **Measure Total Population (incl. >6M returnees since 2023–24):** FY2025 = **47.3M** → FY2026 = **50.4M** → `(50.4 − 47.3) ÷ 47.3 =` **`+6.55%`** *(reported **+6.6%**)*.\n"
        "3. **Divide the Economic Pie by the People:** FY2025 slice = `$16,738M ÷ 47.3M = $353.87` → FY2026 slice = `$17,246M ÷ 50.4M = $342.18` *(World Bank Table 1 reports `$353.6 → $342.1` using unrounded figures)*.\n"
        "4. **Compute the Exact Per-Person Change:**"
    )
    st.latex(r"g_{\text{per person}} = \frac{1 + g_{\text{GDP}}}{1 + g_{\text{Pop}}} - 1 = \frac{1.03035}{1.06554} - 1 = \mathbf{-3.30\%}")
    show_video_card("gdp_pc")

    st.subheader("Four Overlapping Shocks Behind FY2026")
    s1, s2, s3, s4 = st.columns(4)
    s1.error("**1. Pakistan Border Closed**\nClosed Oct 2025. Exports -15.1%; fresh fruit & veg tonnage -88% to -89%.")
    s2.warning("**2. Middle East Conflict**\nFeb 2026 escalation hit Iran transit; urea fertilizer jumped +27% YoY.")
    s3.info("**3. Mass Refugee Returns**\n1.47M returns in 2026 (>6M since 2023–24). Population grew +6.6%.")
    s4.error("**4. Declining Foreign Aid**\nExternal grants fell 16.1% → 10.1% of GDP (FY24–26); 440+ clinics hit.")

elif key == (1, 2):
    with st.container(border=True):
        c1, c2 = st.columns([1.4, 1.0])
        st.session_state.wallet_base = c1.number_input("Enter one person's 2025 income (example: 200):", 1.0, 1_000_000.0, float(st.session_state.wallet_base), 10.0, key="w_12")
        st.session_state.wallet_unit = c2.selectbox("Currency / unit:", ["USD ($)", "AFN (؋)", "Custom units"], index=["USD ($)", "AFN (؋)", "Custom units"].index(st.session_state.wallet_unit), key="wu_12")
        w0, wu = float(st.session_state.wallet_base), st.session_state.wallet_unit
        w26, wloss, wflat, wneed, wlab = w0 * 0.967, w0 * 0.033, w0 / 1.07, w0 * 0.967 * 1.07, w0 * 0.73
        w27_wb, w28_wb, w36_wb = w26 * 1.006, w26 * 1.006 * 1.008, w0 * (379.0 / 353.6)

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("2025 Starting Income", fmt_w(w0, wu), "Baseline (100%)", delta_color="off")
        m2.metric("2026 Real Value (-3.3%)", fmt_w(w26, wu), f"{w26 - w0:+.2f} buying power")
        m3.metric("Flat Cash under 7% CPI", fmt_w(wflat, wu), f"{wflat - w0:+.2f} (-6.5% real)")
        m4.metric("Daily Laborer (-27%)", fmt_w(wlab, wu), f"{wlab - w0:+.2f} (flour terms)")

        wdf = pd.DataFrame([
            ("2025 Start", round(w0, 2), "Real Base"), ("2026 (-3.3%)", round(w26, 2), "National Avg"),
            ("2026 Flat Cash (7% CPI)", round(wflat, 2), "Inflation Hit"), ("2026 Laborer (-27%)", round(wlab, 2), "Labor Shock"),
            ("2028 WB Base", round(w28_wb, 2), "Official Forecast"), ("2036 Status-Quo", round(w36_wb, 2), "10-Yr Pathway"),
        ], columns=["Benchmark", "Value", "Type"])
        bars = alt.Chart(wdf).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=44).encode(
            x=alt.X("Benchmark:N", sort=None, title=""),
            y=alt.Y("Value:Q", title=f"Real Buying Power ({wu})", scale=alt.Scale(zero=False)),
            color=alt.Color("Type:N", scale=alt.Scale(range=[PALETTE["slate"], PALETTE["teal"], PALETTE["amber"], PALETTE["crimson"], PALETTE["blue"], PALETTE["forest"]]), legend=None),
        )
        txt = alt.Chart(wdf).mark_text(dy=-8, fontWeight="bold", fontSize=11, color="#0f172a").encode(x=alt.X("Benchmark:N", sort=None), y="Value:Q", text=alt.Text("Value:Q", format=",.2f"))
        render_static_chart(bars + txt, height=270)

    st.html(f"<div class='calc-card'><div class='calc-title'>📐 Exact Step-by-Step Calculation for {fmt_w(w0, wu)}</div></div>")
    st.latex(rf"\text{{Step 1 (Real Drop): }}\; {w0:,.2f} \times 0.033 = {wloss:,.2f} \;\Longrightarrow\; {w0:,.2f} - {wloss:,.2f} = \mathbf{{{w26:,.2f}}}")
    st.markdown(
        f"- **Step 2 (Cash vs. 7.0% Inflation):** Because `-3.3%` is **inflation-adjusted**, even if cash pay rose `+3.5%` to **{fmt_w(wneed, wu)}**, `7.0%` price inflation erodes it back to `{wneed:,.2f} ÷ 1.07 =` **{fmt_w(w26, wu)}**. If cash pay stayed flat at **{fmt_w(w0, wu)}**, buying power falls to `{w0:,.2f} ÷ 1.07 =` **{fmt_w(wflat, wu)}** (`-6.5%`).\n"
        f"- **Step 3 (Casual Daily Laborer, `-27%` Flour Power):** Fewer days (`-14%`), lower wage (`-4%`), and pricier flour (`+13%`) cut food buying power to `{w0:,.2f} × (1 − 0.27) =` **{fmt_w(wlab, wu)}**.\n"
        f"- **Step 4 (Compounding to 2027 & 2028 WB Baseline):** `2027 = {w26:,.2f} × 1.006 =` **{fmt_w(w27_wb, wu)}** → `2028 = {w27_wb:,.2f} × 1.008 =` **{fmt_w(w28_wb, wu)}** (still `{w28_wb - w0:+.2f}` below 2025)."
    )
    c_v1, c_v2 = st.columns(2)
    with c_v1: show_video_card("real_nom")
    with c_v2: show_video_card("inflation")

elif key == (2, 1):
    cl, cr = st.columns([1.2, 1.0])
    with cl:
        with st.container(border=True):
            cm = st.radio("Select indicator:", ["Real GDP Growth (%)", "CPI Inflation (%)"], horizontal=True)
            cdf = pd.DataFrame(
                [("2026", "World Bank (Nov 2026)", 3.0), ("2027", "World Bank (Nov 2026)", 3.3), ("2026", "ADB (Dec 2026)", 1.5), ("2027", "ADB (Dec 2026)", 2.2)]
                if cm == "Real GDP Growth (%)"
                else [("2026", "World Bank (Nov 2026)", 7.0), ("2027", "World Bank (Nov 2026)", 5.0), ("2026", "ADB (Dec 2026)", 3.6), ("2027", "ADB (Dec 2026)", 8.0)],
                columns=["Year", "Institution", "Value"],
            )
            b = alt.Chart(cdf).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=48).encode(
                x="Year:N", xOffset="Institution:N", y=alt.Y("Value:Q", title=cm),
                color=alt.Color("Institution:N", scale=alt.Scale(range=[PALETTE["teal"], PALETTE["amber"]])),
            )
            t = alt.Chart(cdf).mark_text(dy=-8, fontWeight="bold", fontSize=12).encode(x="Year:N", xOffset="Institution:N", y="Value:Q", text=alt.Text("Value:Q", format=".1f"))
            render_static_chart(b + t, height=300)
            cite("WB_ADU", "ADB_DEC")
    with cr:
        with st.container(border=True):
            st.markdown("#### Why Published Institutional Numbers Differ")
            st.markdown(
                "- **Growth Gap (2026–2027):** World Bank sees **3.0% → 3.3%** driven by the 2026 farm rebound (+8% agri). ADB (Dec 2026) is far more cautious (**1.5% → 2.2%**), highlighting a **very strong 2026–27 El Niño**, elevated Brent oil (**$97/bbl** in 2026, **$85** in 2027), and trade friction.\n"
                "- **Inflation Split (2027):** World Bank projects inflation easing **7.0% → 5.0%**, whereas ADB warns supply-chain and El Niño food/energy shocks could push inflation up to **8.0%** in 2027.\n"
                "- **GDP Size:** Ministry of Economy/NSIA reports **$16B** (solar 1403); World Bank estimates **$17.9B** (FY24), **$20.3B** (FY25), **$23.1B** (FY26).\n"
                "- **Population Base:** MAIL wheat balance uses **37.2M**, NSIA **36.4M**, UN DESA **45.0M** (2026), while World Bank & IPC add mass 2024–26 returnees (**50.4–50.5M**)."
            )

elif key == (2, 2):
    orgs, topics = sorted({r[0] for r in ORG_REGISTRY}), sorted({r[1] for r in ORG_REGISTRY})
    f1, f2 = st.columns(2)
    po, pt = f1.multiselect("Filter Organization", orgs, default=orgs), f2.multiselect("Filter Theme", topics, default=topics)
    dfo = pd.DataFrame([{"Organization": r[0], "Theme": r[1], "Indicator": r[2], "Published Finding": r[3], "Period": r[4], "Confidence": f"{TRUST_ICON[r[5]]} {r[5]}", "Source": SOURCES[r[6]][1]} for r in ORG_REGISTRY if r[0] in po and r[1] in pt])
    st.dataframe(dfo, hide_index=True, use_container_width=True, column_config={"Source": st.column_config.LinkColumn("Report", display_text="Open source")})
    st.download_button("📥 Download 10-Institution Registry (CSV)", dfo.to_csv(index=False), "afghanistan_multi_org_2026.csv", mime="text/csv")

elif key == (3, 1):
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("2026 Wheat Harvest", "5.15M tons", "+13.4% YoY (MAIL)")
    m2.metric("Cereal Import Need", "~4.1–4.6M tons", ">40% of consumption (FAO)")
    m3.metric("Winter Hunger (IPC 3+)", "19.2M (38%)", "5.1M Emergency (Nov 26–Apr 27)", delta_color="inverse")
    m4.metric("OCHA 2027 HNRP Need", "16.3M people", "$1.64B appeal (10.1M targeted)", delta_color="off")
    with st.container(border=True):
        st.html("<div class='chart-title'>Acute Food Insecurity Caseload (IPC Phase 3 Crisis & Phase 4 Emergency, Millions)</div><div class='chart-sub'>Even after the strongest wheat harvest in years, winter hunger is projected to climb to 19.2M because households lack income to buy flour.</div>")
        idf = pd.DataFrame([
            ("Sep–Oct 25", "Phase 3 (Crisis)", 10.9), ("Sep–Oct 25", "Phase 4 (Emergency)", 2.9),
            ("Nov 25–Mar 26", "Phase 3 (Crisis)", 12.7), ("Nov 25–Mar 26", "Phase 4 (Emergency)", 4.7),
            ("Sep–Oct 26", "Phase 3 (Crisis)", 12.5), ("Sep–Oct 26", "Phase 4 (Emergency)", 3.4),
            ("Nov 26–Apr 27 (Proj)", "Phase 3 (Crisis)", 14.1), ("Nov 26–Apr 27 (Proj)", "Phase 4 (Emergency)", 5.1),
        ], columns=["Period", "Phase", "Millions"])
        totals = idf.groupby("Period", sort=False)["Millions"].sum().reset_index()
        bars = alt.Chart(idf).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=56).encode(
            x=alt.X("Period:N", sort=None, title=""), y=alt.Y("Millions:Q", title="People (Millions)"),
            color=alt.Color("Phase:N", scale=alt.Scale(range=[PALETTE["amber"], "#991b1b"])),
        )
        t_lbl = alt.Chart(totals).mark_text(dy=-8, fontWeight="bold", fontSize=12, color="#0f172a").encode(x=alt.X("Period:N", sort=None), y="Millions:Q", text=alt.Text("Millions:Q", format=".1f"))
        render_static_chart(bars + t_lbl, height=310)
    st.info("**Seven Emergency (Phase 4) Areas This Winter:** Badakhshan, Badghis, Daykundi, rural Ghazni, Ghor, Samangan, and Sar-e-Pul. 27 of 34 provinces remain in net wheat deficit.")
    cite("IPC", "WB_ADU", "WFP", "OCHA", "FAO")

elif key == (3, 2):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Casual Workdays / Wk", "1.97 days", "-14% vs Sep 2025")
    c2.metric("Weekly Pay in Flour", "20 kg", "-27% vs 28 kg a year ago")
    c3.metric("Returnee Basic-Needs Gap", "92%", "UNDP (vs 74% national)")
    c4.metric("Formal / Informal Sales", "5.9×", "Per worker (sector-adjusted)")

    st.html("<div class='calc-card'><div class='calc-title'>📐 How the -27% Casual Worker Purchasing-Power Drop Is Calculated</div></div>")
    st.latex(r"\text{Weekly Flour (kg)} = \frac{\text{Workdays per Week} \times \text{Unskilled Daily Wage (AFN)}}{\text{Price of 1 kg Low-Cost Wheat Flour (AFN)}}")
    st.markdown(
        "- **September 2025:** `~2.29 days/week × ~312.5 AFN/day ≈ 716 AFN/week` ÷ `~25.6 AFN/kg` ≈ **28 kg wheat flour**\n"
        "- **September 2026:** `1.97 days/week (-14%) × 300 AFN/day (-4%) = 591 AFN/week` ÷ `~29.6 AFN/kg (+13%)` ≈ **20 kg wheat flour**\n"
        "- **Decomposition across 34 provinces:** **-27%** overall drop — ~**50%** caused by fewer workdays, ~**40%** by higher flour prices, and ~**10%** by lower daily wages."
    )

    with st.container(border=True):
        st.html("<div class='chart-title'>Formal vs. Informal Business Sales per Worker (World Bank 2025 Enterprise & Informal Surveys)</div><div class='chart-sub'>Informal firms (3,411 surveyed) lose productivity as unpaid family members are added; 85% suffered power outages and only 3% have a bank account.</div>")
        fdf = pd.DataFrame([
            ("Informal (5+ workers)", 6, 30000, 10, 85), ("Informal (All, 3,411)", 1, 84000, 3, 85),
            ("Formal Large (100+)", 180, 273000, 72, 42), ("Formal Small (5–19)", 10, 333000, 69, 42),
            ("Formal Medium (20–99)", 30, 417000, 59, 42),
        ], columns=["Segment", "Median Workers", "Sales/Worker (AFN)", "Bank Account (%)", "Power Outages (%)"])
        b = alt.Chart(fdf).mark_bar(color=PALETTE["teal"], cornerRadiusEnd=6, size=26).encode(y=alt.Y("Segment:N", sort="-x", title=""), x=alt.X("Sales/Worker (AFN):Q", title="Median Annual Sales per Worker (AFN)"))
        t = alt.Chart(fdf).mark_text(align="left", dx=6, fontWeight="bold", fontSize=11).encode(y=alt.Y("Segment:N", sort="-x"), x="Sales/Worker (AFN):Q", text=alt.Text("Sales/Worker (AFN):Q", format=",.0f"))
        render_static_chart(b + t, height=240)
    st.dataframe(fdf, hide_index=True, use_container_width=True)
    cite("WB_ADU", "UNDP", "WFP")

elif key == (3, 3):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Broad Money (M2, Aug 26)", "AFN 591B", "+0.1% YoY (cash +3.7%)")
    c2.metric("Banking Assets / NPLs", "$3.54B", "27% NPLs; profit -90% (ADB)")
    c3.metric("POS / 100k Adults", "1.9", "80× fewer than Pakistan (152)")
    c4.metric("Microfinance Clients", "72,000+", "+50% YoY (43% women)")
    ca, cb = st.columns(2)
    with ca:
        st.markdown("**Regional Financial Access Gap (per 100,000 adults)**")
        st.dataframe(pd.DataFrame([("Afghanistan", 1.4, 1.9), ("Pakistan", 13.0, 152.0), ("Tajikistan", 41.0, 130.0), ("Uzbekistan", 50.0, 1760.0), ("Iran", 84.0, 14900.0)], columns=["Country", "ATMs / 100k", "POS / 100k"]), hide_index=True, use_container_width=True)
    with cb:
        with st.container(border=True):
            st.markdown("**Key Financial Sector Facts**\n- Currency in circulation rose **+3.7%** (`AFN 396B`) while bank deposits fell **-7.2%**.\n- Under **10%** of adults & **3%** of informal firms hold a bank account.\n- Matching Pakistan's POS terminal density would cost **$60–100M**; **QR codes & USSD** on mobile rails are the viable low-cost leapfrog.\n- Islamic microfinance expanded to **132 branches** in **26 provinces** (`$77M` portfolio; 78% urban).")
    cite("WB_ADU", "ADB_APR")

elif key == (4, 1):
    a, b, c, d = st.columns(4)
    a.metric("Services (FY26)", "46.3% GDP", "FY26: -1.5% (~$10.7B)")
    b.metric("Agriculture (FY26)", "37.0% GDP", "FY26: +8.0% (~$8.5B)")
    c.metric("Industry (FY26)", "16.7% GDP", "FY26: +7.0% (~$3.9B)")
    d.metric("NSIA Constant GVA (Dec 25)", "1,031.9B AFN", "2016 constant prices")

    with st.container(border=True):
        st.html("<div class='chart-title'>Inside Industry (16.7% of GDP): Exact NSIA Constant-Price Sub-Sector Shares</div><div class='chart-sub'>Manufacturing generates 55.9% of all industrial output (92.2B AFN), led by food processing, carpets, cement, and surging pharma formulation.</div>")
        ci1, ci2 = st.columns([1.05, 1.35])
        with ci1:
            ib = alt.Chart(NSIA_INDUSTRY).mark_bar(cornerRadiusEnd=6, size=28).encode(
                y=alt.Y("Sub-Industry:N", sort="-x", title=""), x=alt.X("% of Industry:Q", title="Share of Industry (%)"),
                color=alt.Color("Sub-Industry:N", scale=alt.Scale(range=[PALETTE["teal"], PALETTE["blue"], PALETTE["amber"], PALETTE["slate"]]), legend=None),
            )
            it = alt.Chart(NSIA_INDUSTRY).mark_text(align="left", dx=6, fontWeight="bold", fontSize=11).encode(y=alt.Y("Sub-Industry:N", sort="-x"), x="% of Industry:Q", text=alt.Text("% of Industry:Q", format=".1f"))
            render_static_chart(ib + it, height=220)
        with ci2:
            st.dataframe(NSIA_INDUSTRY, hide_index=True, use_container_width=True)

    st.subheader("Inside Services (46.3% of GDP) — Verified NSIA, World Bank & ADB Evidence")
    st.info("**Zero Synthetic Splits:** NSIA's public constant-price release (Dec 2025) reports Services at **467,701M AFN**, breaking out **Transport, Storage & Comm. (51,941M AFN = 11.1% of Services / 5.0% of Total GVA)** and grouping the other **415,760M AFN**. The table pairs NSIA totals with World Bank & ADB sub-sector data.")
    st.dataframe(SERVICES_SUB, hide_index=True, use_container_width=True)

    st.html("<div class='calc-card'><div class='calc-title'>📐 How Sectoral GDP Is Calculated (Production / Value-Added Approach)</div></div>")
    st.markdown(
        f"NSIA & World Bank sum **Gross Value Added (Output minus Intermediate Inputs)** across Agriculture, Industry, and Services, then add Net Taxes on Products to obtain GDP at market prices. "
        f"Official guides: [{SOURCES['IMF_GDP'][0]}]({SOURCES['IMF_GDP'][1]}) · [{SOURCES['IMF_AFG'][0]}]({SOURCES['IMF_AFG'][1]})."
    )
    cite("NSIA_TE", "WB_ADU", "ADB_APR")

elif key == (4, 2):
    a1, a2, a3, a4 = st.columns(4)
    a1.metric("Agriculture GDP & Jobs", "37.0% GDP", "46% of all employment")
    a2.metric("Horticulture Return", "34% Agri GDP", "$667M dried fruit (2025)")
    a3.metric("Medicinal Plants (H1 1405)", "$136.9M", "Spice seeds: 323× global RCA")
    a4.metric("Agri Water Share", "95% withdrawals", "76.5% farms below median eff.")

    cl, cr = st.columns(2)
    with cl:
        with st.container(border=True):
            st.html("<div class='chart-title'>Top Agricultural Export Earners (NSIA H1 1405 & WB H1 FY26, US$M)</div><div class='chart-sub'>Storable dried fruits, medicinal plants/saffron, and carded cotton proved resilient after the Pakistan border closed.</div>")
            ae = pd.DataFrame([("Dried & Fresh Fruit", 223.5), ("Medicinal Plants & Spices", 136.9), ("Carded Cotton (WB)", 94.0), ("Oil & Crop Seeds", 12.5)], columns=["Item", "US$M"])
            b = alt.Chart(ae).mark_bar(color=PALETTE["teal"], cornerRadiusEnd=6, size=26).encode(y=alt.Y("Item:N", sort="-x", title=""), x="US$M:Q")
            t = alt.Chart(ae).mark_text(align="left", dx=6, fontWeight="bold", fontSize=11).encode(y=alt.Y("Item:N", sort="-x"), x="US$M:Q", text=alt.Text("US$M:Q", format="$.1f"))
            render_static_chart(b + t, height=210)
    with cr:
        with st.container(border=True):
            st.html("<div class='chart-title'>Global Export Specialization (OEC RCA Index)</div><div class='chart-sub'>Values above 1 indicate specialization; 323 means 323× the world-average export share.</div>")
            rca = pd.DataFrame([("Spice Seeds (Cumin/Anise)", 323), ("Knotted Carpets (Wool)", 204), ("Grapes (Fresh & Raisins)", 197)], columns=["Product", "RCA"])
            b = alt.Chart(rca).mark_bar(color=PALETTE["amber"], cornerRadiusEnd=6, size=28).encode(y=alt.Y("Product:N", sort="-x", title=""), x=alt.X("RCA:Q", title="Times World Average"))
            t = alt.Chart(rca).mark_text(align="left", dx=6, fontWeight="bold", fontSize=11).encode(y=alt.Y("Product:N", sort="-x"), x="RCA:Q", text="RCA:Q")
            render_static_chart(b + t, height=210)

    st.subheader("Crop-by-Crop Matrix: GDP Return, Growing Provinces & Basin Water Level")
    pi = st.multiselect("Filter agricultural products:", AGRI_WATER["Product / Sub-Sector"].tolist(), default=AGRI_WATER["Product / Sub-Sector"].tolist())
    st.dataframe(AGRI_WATER[AGRI_WATER["Product / Sub-Sector"].isin(pi)], hide_index=True, use_container_width=True)
    cite("WB_ADU", "FAO_AG", "NSIA", "FAO")

elif key == (4, 3):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Domestic Revenue", "19.3% GDP", "Above 16.7% peer median")
    c2.metric("Off-Budget Grants", "10.1% GDP", "Down from 16.1% FY24")
    c3.metric("Dom. Capital Spend", "1.3% GDP", "< Half 2.9% peer median")
    c4.metric("Balance (excl. grants)", "-12.2% GDP", "Overall: -2.1% (no borrowing)")
    l, r = st.columns([1.2, 1.0])
    with l:
        with st.container(border=True):
            st.html("<div class='chart-title'>Government Money Flow (% of GDP, FY2026 Projection)</div>")
            st.graphviz_chart("""digraph{rankdir=LR;bgcolor=transparent;node[shape=box style="rounded,filled" fillcolor="#edf7f3" fontname="Sans" fontsize=10];edge[color="#0f766e"];
            "Goods & Services Tax 4.0%"->"Budget Pool (31.5% GDP)";"Trade Taxes 3.6%"->"Budget Pool (31.5% GDP)";"Direct & Other Tax 4.1%"->"Budget Pool (31.5% GDP)";
            "Non-Tax 7.5%"->"Budget Pool (31.5% GDP)";"Off-Budget Grants 10.1%"->"Budget Pool (31.5% GDP)";"Cash Deficit 2.1%"->"Budget Pool (31.5% GDP)";
            "Budget Pool (31.5% GDP)"->"Wages 12.2%";"Budget Pool (31.5% GDP)"->"Off-Budget Donor 10.1%";"Budget Pool (31.5% GDP)"->"Goods & Services 4.6%";
            "Budget Pool (31.5% GDP)"->"Social Transfers 2.7%";"Budget Pool (31.5% GDP)"->"Capital 1.3%";"Budget Pool (31.5% GDP)"->"Other 0.6%";}""")
    with r:
        with st.container(border=True):
            st.html("<div class='chart-title'>On-Budget Spending by Sector (FY26 to Sep, %)</div>")
            bd = pd.DataFrame([("Security", 46.3), ("Education", 15.6), ("Infrastructure & Res.", 9.1), ("Governance", 8.6), ("Social Protection", 8.0), ("Economy & Private", 7.2), ("Health", 2.2), ("Agriculture", 1.1), ("Other", 2.0)], columns=["Sector", "Share"])
            b = alt.Chart(bd).mark_bar(color=PALETTE["forest"], cornerRadiusEnd=5, size=20).encode(y=alt.Y("Sector:N", sort="-x", title=""), x=alt.X("Share:Q", title="% of On-Budget"))
            t = alt.Chart(bd).mark_text(align="left", dx=5, fontWeight="bold", fontSize=11).encode(y=alt.Y("Sector:N", sort="-x"), x="Share:Q", text=alt.Text("Share:Q", format=".1f"))
            render_static_chart(b + t, height=280)
    cite("WB_ADU", "WB_MON")

elif key == (4, 4):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("FY26 Exports", "$1.8B (7.6% GDP)", "-22% real volume")
    c2.metric("FY26 Imports", "$16.6B (72.1% GDP)", "Imports ~8× exports")
    c3.metric("Current Account", "-34.2% GDP", "~$7.9B deficit")
    c4.metric("Iran + Central Asia", "97% imports", "Pakistan fell 20.1% → 0.3%")
    cl, cr = st.columns(2)
    with cl:
        with st.container(border=True):
            st.html("<div class='chart-title'>Rerouting Scorecard (% of Lost Pakistan Tonnage Replaced, Apr–Sep 2026)</div><div class='chart-sub'>100 = fully replaced on alternative routes. Bulky cement & fertilizer adapted; fresh produce & vehicle parts did not.</div>")
            sc = pd.DataFrame([("Cement imports", 143, "Replaced"), ("Finished medicines", 52, "Partial (+117% APIs)"), ("Dried fruit exports", 41, "Partial"), ("Fresh fruit exports", 9, "Severe Loss"), ("Vegetable exports", 0, "Severe Loss"), ("Capital goods imports", 0, "Iran Shock")], columns=["Product", "Pct", "Status"])
            b = alt.Chart(sc).mark_bar(cornerRadiusEnd=5, size=24).encode(y=alt.Y("Product:N", sort="-x", title=""), x=alt.X("Pct:Q", title="% Replaced"), color=alt.Color("Status:N", scale=alt.Scale(range=[PALETTE["teal"], PALETTE["blue"], PALETTE["amber"], PALETTE["crimson"]])))
            t = alt.Chart(sc).mark_text(align="left", dx=5, fontWeight="bold", fontSize=11).encode(y=alt.Y("Product:N", sort="-x"), x="Pct:Q", text="Pct:Q")
            r100 = alt.Chart(pd.DataFrame({"x": [100]})).mark_rule(strokeDash=[4, 4], color="#1e293b").encode(x="x:Q")
            render_static_chart(b + t + r100, height=260)
    with cr:
        with st.container(border=True):
            st.markdown("**Top Partners & Export Shifts (2026 YTD)**\n- **Buyers:** India **41.2%**, Uzbekistan **9.5%**, Iran **8.9%**, China **8.2%**, UAE **7.5%**, Türkiye **6.7%**, Pakistan **4.8%**.\n- **Suppliers:** Iran **34.0%**, China **14.2%**, UAE **10.6%**, Uzbekistan **9.3%**, Kazakhstan **7.3%**, Turkmenistan **5.8%**, Russia **4.3%**.\n- **Resilient Winners:** Dried figs (`$96M`), raisins (`$69M`), saffron (`$43M`), cotton (`$94M`), pharma APIs (`+117%`).\n- **Rural Shock:** ~`490,000 tons` of fresh produce lost export markets in 6 months.")
    cite("WB_ADU", "WB_MON", "NSIA")

elif key == (5, 1):
    w1, w2, w3, w4 = st.columns(4)
    w1.metric("Freshwater Lost", "-4.9B m³/yr", "119B m³ since 2003 (GRACE)")
    w2.metric("Water Governance (IWRM)", "12 / 100", "Lowest of 191 countries")
    w3.metric("WASH Disease Cost", "$630M / yr", "3.5% GDP (7,100 deaths)")
    w4.metric("Drought GDP Drag", "-0.23 pp / yr", "Up to -0.50 pp in South")

    ca, cb = st.columns(2)
    with ca:
        with st.container(border=True):
            st.html("<div class='chart-title'>Renewable Surface Water by Basin (m³/person/year)</div><div class='chart-sub'>Red dashed = 1,000 m³ Scarcity · Amber dashed = 1,700 m³ Stress. 4 of 5 basins are already stressed or scarce.</div>")
            bm = BASIN_WATER[["River Basin", "Low (m³/person/yr)", "High (m³/person/yr)"]].melt("River Basin", var_name="Estimate", value_name="m3")
            bc = alt.Chart(bm).mark_bar(cornerRadiusEnd=4, size=14).encode(y=alt.Y("River Basin:N", sort="-x", title=""), yOffset="Estimate:N", x=alt.X("m3:Q", title="m³ / person / year"), color=alt.Color("Estimate:N", scale=alt.Scale(range=[PALETTE["crimson"], PALETTE["teal"]])))
            r1 = alt.Chart(pd.DataFrame({"x": [1700]})).mark_rule(strokeDash=[4, 4], color=PALETTE["amber"]).encode(x="x:Q")
            r2 = alt.Chart(pd.DataFrame({"x": [1000]})).mark_rule(strokeDash=[4, 4], color=PALETTE["crimson"]).encode(x="x:Q")
            render_static_chart(bc + r1 + r2, height=260)
    with cb:
        with st.container(border=True):
            st.html("<div class='chart-title'>20-Year Freshwater per Person Curve (FY2017–FY2036)</div><div class='chart-sub'>FAO AQUASTAT (65,330 Mm³/yr) ÷ WB/UN DESA population. Rapidly approaches the 1,000 m³ scarcity line by 2036.</div>")
            pw = build_10yr_pathways()
            w_hist = pd.DataFrame({"Year": HIST_10YR["Year"], "m3": (FAO_TRWR_MM3 / HIST_10YR["Pop_M"]).round(0), "Span": "Past 10 Yrs (2017–26)"})
            w_fut = pw[pw["Pathway"].str.startswith("Status-Quo")][["Year", "Water_m3_pc"]].rename(columns={"Water_m3_pc": "m3"}).assign(Span="Next 10 Yrs (UN DESA)")
            w_all = pd.concat([w_hist, w_fut], ignore_index=True)
            wl = alt.Chart(w_all).mark_line(point=True, strokeWidth=3).encode(
                x="Year:O", y=alt.Y("m3:Q", title="m³ / person / year", scale=alt.Scale(domain=[850, 1950])),
                color=alt.Color("Span:N", scale=alt.Scale(range=[PALETTE["blue"], PALETTE["crimson"]])),
                strokeDash=alt.condition(alt.datum.Span == "Past 10 Yrs (2017–26)", alt.value([1, 0]), alt.value([5, 4])),
            )
            sc_r = alt.Chart(pd.DataFrame({"y": [1000]})).mark_rule(strokeDash=[4, 4], color=PALETTE["crimson"]).encode(y="y:Q")
            st_r = alt.Chart(pd.DataFrame({"y": [1700]})).mark_rule(strokeDash=[4, 4], color=PALETTE["amber"]).encode(y="y:Q")
            render_static_chart(wl + sc_r + st_r, height=260)

    st.dataframe(BASIN_WATER, hide_index=True, use_container_width=True)
    cite("WB_ADU", "FAO", "UN_DESA")

elif key == (5, 2):
    with st.container(border=True):
        st.markdown("#### Qosh Tepa Canal — Interactive Scale Check")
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

    c_d, c_g = st.columns(2)
    with c_d:
        st.markdown("**Major Dams & Regional Corridors**")
        st.dataframe(pd.DataFrame([
            ("Salma Dam (Herat)", "Complete (2016)", "42 MW · ~75k ha"),
            ("Kamal Khan (Nimroz)", "Inaugurated 2021", "~9 MW · up to 174k ha"),
            ("Pashdan & Shah wa Arus", "Inaugurated / Complete", "2 MW & 1.2 MW"),
            ("Kunar River Dams", "Proposed", ">2,000 MW (transboundary risk)"),
            ("TAPI Gas / CASA-1000", "In Progress", "Gas target 2027 · Power Mar 2028"),
            ("Trans-Afghan Railway", "Proposed (~$4.8B)", "Est. 8–15M t Russian cargo/yr"),
        ], columns=["Project", "Status", "Scale / Impact"]), hide_index=True, use_container_width=True)
    with c_g:
        st.markdown("**Five Critical Capital Investment Gaps**")
        st.dataframe(pd.DataFrame([
            ("Electricity", "~80% imported (hydro = 71.7% domestic)", "Solar/hydro rehab & grid"),
            ("Private Business", "Private investment fell to 8% GDP", "Credit, power, stable trade"),
            ("Capital Goods", "Imports plunged -63% (Apr–Sep 26)", "Factory & cold-chain gear"),
            ("Agriculture Budget", "1.1% on-budget vs 37% GDP & 46% jobs", "Canals, karezes & seeds"),
            ("Water Storage", "48 m³/person (40× less than Central Asia)", "Desilt & rehab reservoirs"),
        ], columns=["Sector", "Verified Gap", "Priority Investment"]), hide_index=True, use_container_width=True)
    cite("WB_ADU", "WB_MON")

elif key == (6, 1):
    pw = build_10yr_pathways()
    sq_36 = pw[(pw["Pathway"].str.startswith("Status-Quo")) & (pw["Year"] == 2036)].iloc[0]
    dn_36 = pw[(pw["Pathway"].str.startswith("Climate")) & (pw["Year"] == 2036)].iloc[0]
    up_36 = pw[(pw["Pathway"].str.startswith("Reform")) & (pw["Year"] == 2036)].iloc[0]

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("2026 Real GDP / Person", "$342", "Down from $558 in 2019", delta_color="off")
    k2.metric("2036 Status-Quo (WB 3.5%)", f"${sq_36['RealGDP_pc_USD']:.0f}", f"Pop {sq_36['Pop_M']:.1f}M · Barely matches 2024")
    k3.metric("2036 Climate/Corridor Stress", f"${dn_36['RealGDP_pc_USD']:.0f}", f"{dn_36['RealGDP_pc_USD'] - 342.1:+.0f} vs 2026")
    k4.metric("2036 Reform + Trade Recovery", f"${up_36['RealGDP_pc_USD']:.0f}", f"+${up_36['RealGDP_pc_USD'] - 342.1:.0f} vs 2026")

    metric_20 = st.radio("View 20-Year Trajectory (FY2017–FY2036):", ["Real GDP per Person (Constant 2015 US$)", "Total Real GDP (Constant 2015 US$ Billion)", "Annual Real GDP Growth (%)"], horizontal=True)

    with st.container(border=True):
        if metric_20 == "Real GDP per Person (Constant 2015 US$)":
            h_df = HIST_10YR[["Year", "RealGDP_pc_USD"]].rename(columns={"RealGDP_pc_USD": "Val"}).assign(Pathway="Past 10 Yrs Real Data (2017–26)")
            f_df = pw[["Year", "Pathway", "RealGDP_pc_USD"]].rename(columns={"RealGDP_pc_USD": "Val"})
            bridges = pd.DataFrame([{"Year": 2026, "Pathway": p, "Val": 342.1} for p in pw["Pathway"].unique()])
            plot_df = pd.concat([h_df, bridges, f_df], ignore_index=True)
            y_title, fmt_s = "Real GDP per Person (Constant 2015 US$)", "$.0f"
        elif metric_20 == "Total Real GDP (Constant 2015 US$ Billion)":
            h_df = HIST_10YR[["Year"]].assign(Val=(HIST_10YR["RealGDP_2015USD_M"] / 1000.0).round(2), Pathway="Past 10 Yrs Real Data (2017–26)")
            f_df = pw[["Year", "Pathway"]].assign(Val=(pw["RealGDP_2015USD_M"] / 1000.0).round(2))
            bridges = pd.DataFrame([{"Year": 2026, "Pathway": p, "Val": 17.25} for p in pw["Pathway"].unique()])
            plot_df = pd.concat([h_df, bridges, f_df], ignore_index=True)
            y_title, fmt_s = "Total Real GDP (2015 US$ Billion)", "$.1f"
        else:
            h_df = HIST_10YR[["Year", "RealGDP_Growth"]].rename(columns={"RealGDP_Growth": "Val"}).assign(Pathway="Past 10 Yrs Real Data (2017–26)")
            f_df = pw[["Year", "Pathway", "RealGDP_Growth"]].rename(columns={"RealGDP_Growth": "Val"})
            bridges = pd.DataFrame([{"Year": 2026, "Pathway": p, "Val": 3.0} for p in pw["Pathway"].unique()])
            plot_df = pd.concat([h_df, bridges, f_df], ignore_index=True)
            y_title, fmt_s = "Annual Real GDP Growth (%)", ".1f"

        st.html(f"<div class='chart-title'>20-Year Economic Arc (FY2017–FY2036): {metric_20}</div><div class='chart-sub'>Solid slate = Past 10 yrs real data · Divider at FY2026 · Dashed lines = FY2027–28 Official Forecasts + FY2029–36 Real-World Calibrated Pathways.</div>")
        colors = [PALETTE["slate"], PALETTE["teal"], PALETTE["crimson"], PALETTE["blue"]]
        dom = ["Past 10 Yrs Real Data (2017–26)", "Status-Quo Baseline (WB Steady-State)", "Climate & Corridor Stress (Downside)", "Reform, Trade & Water Recovery (Upside)"]
        lines = alt.Chart(plot_df).mark_line(point=alt.OverlayMarkDef(size=45), strokeWidth=2.8).encode(
            x=alt.X("Year:O", title="Fiscal Year (FY2017–FY2036)"),
            y=alt.Y("Val:Q", title=y_title, scale=alt.Scale(zero=False)),
            color=alt.Color("Pathway:N", scale=alt.Scale(domain=dom, range=colors)),
            strokeDash=alt.condition(alt.datum.Pathway == "Past 10 Yrs Real Data (2017–26)", alt.value([1, 0]), alt.value([5, 4])),
        )
        ends = plot_df[plot_df["Year"] == 2036]
        elbl = alt.Chart(ends).mark_text(align="left", dx=6, fontWeight="bold", fontSize=11).encode(
            x="Year:O", y="Val:Q", text=alt.Text("Val:Q", format=fmt_s),
            color=alt.Color("Pathway:N", scale=alt.Scale(domain=dom, range=colors), legend=None),
        )
        div26 = alt.Chart(pd.DataFrame({"Year": [2026]})).mark_rule(strokeDash=[4, 4], color="#334155").encode(x="Year:O")
        div28 = alt.Chart(pd.DataFrame({"Year": [2028]})).mark_rule(strokeDash=[2, 4], color="#94a3b8").encode(x="Year:O")
        render_static_chart(lines + elbl + div26 + div28, height=350)

    st.html("<div class='calc-card'><div class='calc-title'>📐 How the Next 10 Years (FY2027–FY2036) Are Calculated — Zero Synthetic Data</div></div>")
    st.markdown(
        "**Transparency Rule:** Official institutional point forecasts stop at **2027 (ADB)** and **2028 (World Bank)**. To extend transparently through **FY2036** without synthetic data, we combine **published UN DESA WPP 2024 annual population growth rates (`2.65%` in 2029 tapering to `2.28%` in 2036)** with **World Bank Nov 2026 ADU structural parameters**:\n"
        "1. **Step 1 — Compound Real GDP:** Starting from FY2026 Real GDP (**$17,246M**), *Status-Quo* compounds at World Bank's steady-state (`3.3%` FY27 → `3.5%/yr` with stagnant TFP & `0.3%` net investment, WB pp. 13, 39); *Climate/Corridor Stress* compounds at ADB's cautious `2.2%` FY27 → `2.1%/yr` (reflecting WB `-0.23 pp/yr` drought drag + trade friction); *Reform Recovery* starts at `4.5%` FY27 (Pakistan border reopen, WB Fig. 34) → `5.2%/yr` via irrigation, private investment & women's inclusion.\n"
        "2. **Step 2 — Compound Population (UN DESA WPP 2024):** Starting from WB's returnee-adjusted FY2026 base (**50.4M → 51.8M → 53.1M** in FY2028), population reaches **64.3M by FY2036**.\n"
        "3. **Step 3 — Compute Real Income per Person & Freshwater per Person Each Year:**"
    )
    st.latex(r"\text{Real GDP}_t = \text{Real GDP}_{t-1}(1 + g_t), \qquad \text{GDP/Person}_t = \frac{\text{Real GDP}_t}{\text{Pop}_t}, \qquad \text{Water/Person}_t = \frac{65,330\text{ Mm}^3}{\text{Pop}_t}")

    with st.expander("📋 Inspect & Download Full 10-Year Pathways Table (FY2027–FY2036)"):
        st.dataframe(pw, hide_index=True, use_container_width=True)
        st.download_button("📥 Download 10-Yr Pathways (CSV)", pw.to_csv(index=False), "afghanistan_10yr_pathways_2027_2036.csv", mime="text/csv")
    show_video_card("holt")
    cite("WB_ADU", "ADB_DEC", "UN_DESA", "FAO", "FPP_BOOK")

elif key == (6, 2):
    p1, p2, p3 = st.columns(3)
    o_an = ["World Bank Baseline", "ADB Cautious (2.2%)"]
    o_bo = ["Closed (Baseline)", "Partial Reopen", "Full Reopen"]
    o_we = ["Recurring Drought (-0.5 to -2.8 pp)", "Normal Weather (Baseline)", "Irrigation Rehab + Good Rain"]
    o_co = ["Stable (Baseline)", "Periodic Friction", "Severe Disruption"]
    o_ai = ["Steep Aid Cut", "Gradual Decline (Baseline)", "Stabilized Aid"]
    o_re = ["Status Quo (Baseline)", "Canal Rehab + SME Finance", "Full Reform (+Women's Work & Water)"]
    st.session_state.sc_anchor = p1.selectbox("Anchor", o_an, index=o_an.index(st.session_state.sc_anchor))
    st.session_state.sc_border = p2.selectbox("Pakistan Border", o_bo, index=o_bo.index(st.session_state.sc_border))
    st.session_state.sc_weather = p3.selectbox("Weather & Harvest", o_we, index=o_we.index(st.session_state.sc_weather))
    p4, p5, p6 = st.columns(3)
    st.session_state.sc_corridor = p4.selectbox("Iran / North Corridors", o_co, index=o_co.index(st.session_state.sc_corridor))
    st.session_state.sc_extra_ret = p5.slider("Extra Returnees / Yr (M above baseline)", 0.0, 1.5, float(st.session_state.sc_extra_ret), 0.1)
    st.session_state.sc_aid = p6.selectbox("External Aid", o_ai, index=o_ai.index(st.session_state.sc_aid))
    st.session_state.sc_reform = st.radio("Domestic Reforms:", o_re, index=o_re.index(st.session_state.sc_reform), horizontal=True)

    sdf = simulate_custom_10yr(st.session_state.sc_border, st.session_state.sc_weather, st.session_state.sc_corridor, st.session_state.sc_extra_ret, st.session_state.sc_aid, st.session_state.sc_reform, st.session_state.sc_anchor)
    y27, y31, y36 = sdf.iloc[0], sdf.iloc[4], sdf.iloc[9]

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("2027 GDP / Per-Capita", f"{y27['RealGDP_Growth']:.1f}%", f"Per capita: {y27['GDP_pc_Growth']:+.1f}% (${y27['RealGDP_pc_USD']:.0f})")
    k2.metric("2031 Real GDP / Person", f"${y31['RealGDP_pc_USD']:.0f}", f"Pop: {y31['Pop_M']:.1f}M")
    k3.metric("2036 Real GDP / Person", f"${y36['RealGDP_pc_USD']:.0f}", f"{y36['RealGDP_pc_USD'] - 342.1:+.0f} vs 2026 ($342)")
    k4.metric("2036 Water / Person", f"{y36['Water_m3_pc']:,.0f} m³", "Scarcity line: 1,000 m³", delta_color="off")

    with st.container(border=True):
        st.html("<div class='chart-title'>Your Custom 10-Year Real GDP per Person Path vs. Status-Quo Baseline (FY2017–FY2036)</div>")
        pw_sq = build_10yr_pathways()
        sq_df = pw_sq[pw_sq["Pathway"].str.startswith("Status-Quo")][["Year", "RealGDP_pc_USD"]].assign(Series="Status-Quo Baseline")
        comb = pd.concat([
            HIST_10YR[["Year", "RealGDP_pc_USD"]].assign(Series="Past 10 Yrs (2017–26)"),
            pd.DataFrame([{"Year": 2026, "RealGDP_pc_USD": 342.1, "Series": "Status-Quo Baseline"}]), sq_df,
            pd.DataFrame([{"Year": 2026, "RealGDP_pc_USD": 342.1, "Series": "Your Custom Scenario"}]), sdf[["Year", "RealGDP_pc_USD"]].assign(Series="Your Custom Scenario"),
        ], ignore_index=True)
        cl = alt.Chart(comb).mark_line(point=True, strokeWidth=3).encode(
            x="Year:O", y=alt.Y("RealGDP_pc_USD:Q", title="Real GDP / Person (2015 US$)", scale=alt.Scale(zero=False)),
            color=alt.Color("Series:N", scale=alt.Scale(domain=["Past 10 Yrs (2017–26)", "Status-Quo Baseline", "Your Custom Scenario"], range=[PALETTE["slate"], PALETTE["teal"], PALETTE["amber"]])),
            strokeDash=alt.condition(alt.datum.Series == "Past 10 Yrs (2017–26)", alt.value([1, 0]), alt.value([5, 4])),
        )
        render_static_chart(cl + alt.Chart(pd.DataFrame({"Year": [2026]})).mark_rule(strokeDash=[4, 4], color="#334155").encode(x="Year:O"), height=300)

    st.markdown("#### 💵 Live 10-Year Impact on One Person's Wallet")
    pw1, pw2 = st.columns([1.15, 2.85])
    st.session_state.wallet_base = pw1.number_input(f"2025 Starting Income ({st.session_state.wallet_unit}):", 1.0, 1_000_000.0, float(st.session_state.wallet_base), 10.0, key="w_62")
    w0, wu = float(st.session_state.wallet_base), st.session_state.wallet_unit
    w26 = w0 * 0.967
    w31 = w26 * (y31["RealGDP_pc_USD"] / 342.1)
    w36 = w26 * (y36["RealGDP_pc_USD"] / 342.1)
    wm1, wm2, wm3, wm4 = pw2.columns(4)
    wm1.metric("2025 Start", fmt_w(w0, wu))
    wm2.metric("2026 (-3.3%)", fmt_w(w26, wu), f"{w26 - w0:+.2f}")
    wm3.metric("2031 (5 Yrs Out)", fmt_w(w31, wu), f"{w31 - w0:+.2f} vs 2025")
    wm4.metric("2036 (10 Yrs Out)", fmt_w(w36, wu), f"{w36 - w0:+.2f} vs 2025")

    st.html("<div class='calc-card'><div class='calc-title'>📐 Exact Written Calculation for Your Active 2027–2036 Simulation</div></div>")
    st.markdown(
        f"- **2026 → 2036 Real GDP:** `$17,246M` compounds to **`${y36['RealGDP_2015USD_M']:,.0f}M`** (2015 USD) while population grows from `50.4M` to **`{y36['Pop_M']:.2f}M`**.\n"
        f"- **2036 Per-Person Slice:** `${y36['RealGDP_2015USD_M']:,.0f}M ÷ {y36['Pop_M']:.2f}M =` **`${y36['RealGDP_pc_USD']:.1f}`**.\n"
        f"- **Your Personal Wallet Ratio:** `{w26:,.2f} × (${y36['RealGDP_pc_USD']:.1f} ÷ $342.1) =` **`{fmt_w(w36, wu)}`** (`{w36 - w0:+.2f}` vs 2025)."
    )
    with st.expander("📋 View Year-by-Year Custom Table (FY2027–FY2036)"):
        st.dataframe(sdf, hide_index=True, use_container_width=True)

elif key == (6, 3):
    if st.button("🔄 Refresh Live World Bank Open Data API"):
        fetch_wb_live.clear()
    rows, series, stamp = [], {}, None
    with st.spinner("Connecting to World Bank Open Data API…"):
        for lbl, (code, hb) in LIVE_IND.items():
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
            with st.container(border=True):
                st.html(f"<div class='chart-title'>Live World Bank Open Data: {pi}</div>")
                render_static_chart(alt.Chart(dp).mark_line(point=True, strokeWidth=2.6).encode(x="Year:O", y=alt.Y("Value:Q", title=pi), color="Country:N"), height=300)
    else:
        st.warning("Live World Bank API is currently unreachable. All other steps remain fully active with verified 2026 datasets.")

elif key == (7, 1):
    sdf = simulate_custom_10yr(st.session_state.sc_border, st.session_state.sc_weather, st.session_state.sc_corridor, st.session_state.sc_extra_ret, st.session_state.sc_aid, st.session_state.sc_reform, st.session_state.sc_anchor)
    y27, y31, y36 = sdf.iloc[0], sdf.iloc[4], sdf.iloc[9]
    w0, wu = float(st.session_state.wallet_base), st.session_state.wallet_unit
    w26, w31, w36 = w0 * 0.967, w0 * 0.967 * (y31["RealGDP_pc_USD"] / 342.1), w0 * 0.967 * (y36["RealGDP_pc_USD"] / 342.1)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("2027 GDP Growth", f"{y27['RealGDP_Growth']:.1f}%", f"Per capita: {y27['GDP_pc_Growth']:+.1f}%")
    m2.metric("2036 Real GDP", f"${y36['RealGDP_2015USD_M']/1000:.1f}B", f"Pop: {y36['Pop_M']:.1f}M")
    m3.metric("2036 Real GDP / Person", f"${y36['RealGDP_pc_USD']:.0f}", f"{y36['RealGDP_pc_USD'] - 342.1:+.0f} vs 2026")
    m4.metric("2036 Water / Person", f"{y36['Water_m3_pc']:,.0f} m³", "Scarcity threshold: 1,000 m³", delta_color="off")

    with st.container(border=True):
        st.markdown("#### 💵 Your 10-Year Personal Wallet Trajectory")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("2025 Start", fmt_w(w0, wu))
        c2.metric("2026 Actual (-3.3%)", fmt_w(w26, wu), f"{w26 - w0:+.2f}")
        c3.metric("2031 (5 Yrs Out)", fmt_w(w31, wu), f"{w31 - w0:+.2f} vs 2025")
        c4.metric("2036 (10 Yrs Out)", fmt_w(w36, wu), f"{w36 - w0:+.2f} vs 2025")
        st.caption(f"Step 6.2 Settings: Anchor=**{st.session_state.sc_anchor}** · Border=**{st.session_state.sc_border}** · Weather=**{st.session_state.sc_weather}** · Corridors=**{st.session_state.sc_corridor}** · Extra Returnees=**+{st.session_state.sc_extra_ret:.1f}M/yr** · Aid=**{st.session_state.sc_aid}** · Reform=**{st.session_state.sc_reform}**")
    st.info("👉 Click **Next: 7.2 Urgency × Feasibility Action Matrix** to select data-driven priorities.")

elif key == (7, 2):
    f1, f2, f3 = st.columns(3)
    pq = f1.selectbox("World Bank Sequencing Quadrant", ["All", "Deliver & Scale", "Prepare & De-Risk", "Build the Platform", "Appraise for Later"])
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
    st.download_button("📊 Download Action Matrix (CSV)", sh.to_csv(index=False), "afghanistan_action_matrix_2027_2036.csv", mime="text/csv")

elif key == (7, 3):
    sdf = simulate_custom_10yr(st.session_state.sc_border, st.session_state.sc_weather, st.session_state.sc_corridor, st.session_state.sc_extra_ret, st.session_state.sc_aid, st.session_state.sc_reform, st.session_state.sc_anchor)
    y27, y36 = sdf.iloc[0], sdf.iloc[9]
    w0, wu = float(st.session_state.wallet_base), st.session_state.wallet_unit
    w26, w36 = w0 * 0.967, w0 * 0.967 * (y36["RealGDP_pc_USD"] / 342.1)

    st.subheader("1. Calculation Video Library (Watch & Verify)")
    vmap = {"GDP per Capita (-3.3%)": "gdp_pc", "Real vs. Nominal GDP": "real_nom", "Inflation & Wallet Power": "inflation", "Damped Trend Forecasting": "holt"}
    vc = st.segmented_control("Choose a calculation topic:", list(vmap), default="GDP per Capita (-3.3%)")
    show_video_card(vmap[vc or "GDP per Capita (-3.3%)"])

    st.subheader("2. Complete Official Source & Methodology Directory")
    st.dataframe(pd.DataFrame([{"Reference": n, "URL": u} for n, u in SOURCES.values()]), hide_index=True, use_container_width=True, column_config={"URL": st.column_config.LinkColumn("Open Source", display_text="Open link")})

    st.subheader("3. Download Executive Brief & Real-World Datasets")
    pall = pd.DataFrame(DECISION_ACTIONS, columns=["Priority", "Domain", "Horizon", "Quadrant", "Evidence", "Recommended Decision", "Primary Lead", "KPI"])
    pw_all = build_10yr_pathways()
    brief = (
        f"# Afghanistan Economy — 20-Year Real-World Decision Brief (FY2017–FY2036)\nGenerated: {datetime.now().strftime('%d %b %Y %H:%M')} | Lens: {role}\n\n"
        f"## Past 10 Years Summary (FY2017–FY2026)\n"
        f"- FY2026 Real GDP grew +3.0% ($17.25B in 2015 USD), while population grew +6.6% to 50.4M, lowering Real GDP per person by -3.3% to $342.\n"
        f"- Sector Shares: Services 46.3%, Agriculture 37.0%, Industry 16.7% (Manufacturing = 55.9% of Industry GVA, NSIA Dec 2025).\n"
        f"- Top Agri Export Earners: Horticulture (34% of Agri GDP, $667M dried fruit), Medicinal Plants ($136.9M H1 1405), Saffron ($43M), Cotton ($94M).\n"
        f"- Humanitarian & Water: 19.2M projected winter hunger (IPC), 16.3M OCHA 2027 need ($1.64B appeal), -4.9B m3/yr freshwater loss (WB).\n\n"
        f"## Next 10 Years Custom Simulation (FY2027–FY2036)\n"
        f"- FY2027: Real GDP {y27['RealGDP_Growth']:.1f}%, Per-Capita {y27['GDP_pc_Growth']:+.1f}% (${y27['RealGDP_pc_USD']:.0f})\n"
        f"- FY2036: Real GDP ${y36['RealGDP_2015USD_M']/1000:.1f}B, Pop {y36['Pop_M']:.1f}M, Per-Capita ${y36['RealGDP_pc_USD']:.0f}, Water {y36['Water_m3_pc']:,.0f} m3/person\n"
        f"- Personal Wallet ({wu}): {fmt_w(w0, wu)} (2025) -> {fmt_w(w26, wu)} (2026) -> {fmt_w(w36, wu)} (2036)\n\n"
        f"## Prioritized Decisions\n" + "\n".join(f"- [{r['Quadrant']} | {r['Horizon']}] {r['Priority']}: {r['Recommended Decision']} (KPI: {r['KPI']})" for _, r in pall.iterrows())
    )
    d1, d2, d3 = st.columns(3)
    d1.download_button("📄 Executive Brief (.md)", brief, "afghanistan_20yr_brief.md", mime="text/markdown", use_container_width=True)
    d2.download_button("📈 10-Yr Pathways 2027–36 (.csv)", pw_all.to_csv(index=False), "afghanistan_10yr_pathways.csv", mime="text/csv", use_container_width=True)
    d3.download_button("🌾 Agri & Water Matrix (.csv)", AGRI_WATER.to_csv(index=False), "afghanistan_agri_water.csv", mime="text/csv", use_container_width=True)

st.divider()
nav_bar("bottom")
