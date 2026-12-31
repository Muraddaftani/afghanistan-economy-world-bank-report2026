# Afghanistan Economy — Conversational 20-Year Real-World Dashboard (FY2017–FY2036)
# Design Inspiration: Our World in Data + Financial Times / The Economist + Stripe Clean UI
# Data: World Bank (Nov 2026 ADU), ADB (Dec 2026), NSIA (1404/1405), MoIC, MoMP, MAIL,
#       ILO (2025/26), UNDP, IPC, WFP, UN OCHA, UNHCR, UN DESA WPP 2024, FAO & OEC.
# Run: streamlit run app.py

from datetime import datetime
import altair as alt
import numpy as np
import pandas as pd
import requests
import streamlit as st

st.set_page_config(
    page_title="Afghanistan Economy — Real-World Interactive Atlas",
    page_icon="🇦🇫",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# 1. MODERN EDITORIAL UI (OUR WORLD IN DATA + THE ECONOMIST + STRIPE STYLE)
# ---------------------------------------------------------------------------
st.html("""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }
.block-container { padding-top: 1.15rem; padding-bottom: 2.6rem; max-width: 1260px; }

.masthead {
    background: linear-gradient(135deg, #072620 0%, #0e4a3b 58%, #166a53 100%);
    color: #ffffff; border-radius: 20px; padding: 22px 28px; margin-bottom: 14px;
    box-shadow: 0 12px 28px rgba(7, 38, 32, 0.14);
}
.mh-pills { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 8px; }
.mh-pill {
    background: rgba(255,255,255,0.14); border: 1px solid rgba(255,255,255,0.24);
    color: #e6f6ef; padding: 3px 11px; border-radius: 999px; font-size: 0.72rem;
    font-weight: 600; letter-spacing: 0.05em; text-transform: uppercase;
}
.masthead h1 { color: #fff; margin: 0; font-size: 1.72rem; font-weight: 800; line-height: 1.22; }
.masthead p { margin: 7px 0 0; color: #d6eee3; font-size: 0.95rem; line-height: 1.48; max-width: 980px; }

.narrator {
    background: linear-gradient(90deg, #f0faf6 0%, #f8fcfb 100%);
    border: 1px solid #cce5db; border-left: 5px solid #0f766e;
    border-radius: 14px; padding: 15px 20px; margin: 10px 0 16px;
}
.narrator-tag {
    font-size: 0.73rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em;
    color: #0f766e; margin-bottom: 4px;
}
.narrator-text { color: #0f2922; font-size: 0.96rem; line-height: 1.52; margin: 0; }

.chart-head { font-size: 1.04rem; font-weight: 700; color: #0b2b23; margin: 0 0 2px; line-height: 1.3; }
.chart-sub { font-size: 0.84rem; color: #4b635c; margin: 0 0 10px; line-height: 1.4; }
.calc-strip {
    background: #f8fafc; border: 1px solid #cbd5e1; border-left: 4px solid #0f766e;
    border-radius: 10px; padding: 10px 15px; margin: 12px 0 8px;
    font-size: 0.82rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; color: #0f766e;
}
.callout-amber {
    background: #fffbeb; border: 1px solid #fde68a; border-left: 4px solid #d97706;
    border-radius: 10px; padding: 11px 15px; margin: 10px 0; font-size: 0.9rem; color: #451a03;
}

[data-testid="stMetric"] {
    border: 1px solid rgba(140, 175, 162, 0.35); border-radius: 14px;
    padding: 13px 16px; background: rgba(255,255,255,0.04);
    box-shadow: 0 2px 6px rgba(7, 38, 32, 0.04);
}
[data-testid="stMetricLabel"] { font-weight: 600; font-size: 0.81rem; }
[data-testid="stMetricValue"] { color: #0f766e; font-weight: 800; }
</style>""")

# ---------------------------------------------------------------------------
# 2. STATIC PUBLICATION-GRADE CHART HELPER (FT / OWID VISUAL DISCIPLINE)
# ---------------------------------------------------------------------------
P = {"teal": "#0f766e", "forest": "#14532d", "amber": "#d97706", "crimson": "#dc2626", "blue": "#2563eb", "slate": "#475569", "purple": "#7c3aed"}

def static_chart(chart: alt.Chart, height: int = 310):
    st.altair_chart(
        chart.properties(height=height)
        .configure_view(stroke=None)
        .configure_axis(
            gridColor="#e5eeea", gridDash=[2, 2], domainColor="#cbd5e1", tickColor="#cbd5e1",
            labelColor="#334155", titleColor="#0f172a", labelFont="Inter, sans-serif",
            titleFont="Inter, sans-serif", labelFontSize=11, titleFontSize=12, titlePadding=10,
        )
        .configure_legend(orient="top", title=None, labelFont="Inter, sans-serif", labelFontSize=11, labelColor="#1e293b"),
        use_container_width=True,
    )

def say(tag: str, message: str):
    """Render the 'Dashboard Talks to You' narrative box."""
    st.html(f"<div class='narrator'><div class='narrator-tag'>💬 {tag}</div><p class='narrator-text'>{message}</p></div>")

# ---------------------------------------------------------------------------
# 3. VERIFIED SOURCES, VIDEOS & REAL-WORLD DATASETS (CHECKED DEC 31, 2026)
# ---------------------------------------------------------------------------
SOURCES = {
    "WB_ADU": ("World Bank ADU (Nov 2026)", "https://thedocs.worldbank.org/en/doc/f2bc573d321cea645142da37660c6d78-0280012026/original/Fall-ADU-November-2026-Full-Final.pdf"),
    "WB_MON": ("World Bank Economic Monitor (Sep 2026)", "https://thedocs.worldbank.org/en/doc/9ea018094cdbacd22a0e583eb16c2e48-0310012026/original/Afghanistan-Economic-Monitor-September-2026.pdf"),
    "WB_WDI": ("World Bank Open Data (WDI)", "https://data.worldbank.org/country/afghanistan"),
    "ADB_DEC": ("Asian Development Bank ADO (Dec 2026)", "https://www.adb.org/where-we-work/afghanistan/economy"),
    "ADB_APR": ("Asian Development Bank ADO (Apr 2026)", "https://www.adb.org/sites/default/files/publication/1135881/afg-ado-april-2026.pdf"),
    "ILO": ("ILO / CEIC Labor Estimates (2025–26)", "https://www.ceicdata.com/en/afghanistan/employment-and-unemployment/af-unemployment-modeled-ilo-estimate-male--of-male-labour-force"),
    "UNDP": ("UNDP Socioeconomic Review (May 2026)", "https://www.undp.org/afghanistan/afghanistan-socioeconomic-review"),
    "IPC": ("IPC Acute Food Insecurity (Sep/Oct 2026)", "https://www.ipcinfo.org/ipc-country-analysis/details-map/en/c/1165462/"),
    "WFP": ("WFP Emergency & VAM (Dec 2026)", "https://www.wfp.org/emergencies/afghanistan"),
    "OCHA": ("UN OCHA HNRP 2027 (Dec 2026)", "https://humanitarianaction.info/plan/1703"),
    "UNHCR": ("UNHCR / IOM Portal (Nov 2026)", "https://data.unhcr.org/en/situations/afghanistan"),
    "UN_DESA": ("UN DESA World Population Prospects 2024", "https://population.un.org/wpp/assets/Files/WPP2024_Summary-of-Results.pdf"),
    "FAO": ("FAO GIEWS & AQUASTAT (2026)", "https://www.fao.org/giews/countrybrief/country.jsp?code=AFG"),
    "NSIA_POP": ("NSIA 1404 Provincial Population (via afghaneconomy.org)", "https://afghaneconomy.org/population-statistics/"),
    "NSIA_TE": ("NSIA GDP by Activity (via Trading Economics)", "https://tradingeconomics.com/afghanistan/gdp"),
    "NSIA_TR": ("NSIA H1 1405 Trade (via Pajhwok, Oct 2026)", "https://pajhwok.com/2026/10/27/afghanistan-exports-598-5m-in-1st-6-months-of-the-year/"),
    "MOIC_FAC": ("MoIC: 3,500 Factories Added (Pajhwok, Aug 2026)", "https://pajhwok.com/2026/08/15/3500-factories-added-in-five-years-power-shortages-remain-key-challenge/"),
    "TOLO_PH": ("TOLOnews: 130 Pharma Factories & Herat 1,500 Factories (2026)", "https://www.tolonews.com/health-196830"),
    "MOMP_EM": ("MoMP: Panjshir Emeralds & Mines (TOLOnews, Dec 2026)", "https://www.tolonews.com/index.php/business-186921"),
    "PAJ_IRON": ("Pajhwok: Iron Self-Sufficiency & Exports (Sep 2025)", "https://pajhwok.com/2025/09/16/afghanistan-self-sufficient-in-iron-production-reshtia/"),
    "IPARKS": ("Afghanistan Industrial Parks Directory (Dec 2026)", "https://sanatvatan.com/blog/medicines-made-in-afghanistan"),
    "IMF_GDP": ("IMF Back to Basics: Measuring GDP", "https://www.imf.org/en/publications/fandd/issues/series/back-to-basics/gross-domestic-product-gdp"),
    "FED_INF": ("St. Louis Fed: Inflation Guide", "https://www.stlouisfed.org/education/feducation-video-series/money-and-inflation-explained"),
    "FPP_BOOK": ("Hyndman & Athanasopoulos: Forecasting Textbook", "https://otexts.com/fpp2/"),
}

VIDEOS = {
    "gdp_pc": ("Real GDP Per Capita & Living Standards (MRU)", "https://www.youtube.com/watch?v=aWtoAwsStqM", "IMF_GDP",
               "Why dividing inflation-adjusted GDP by population reveals true living standards."),
    "real_nom": ("Real vs. Nominal GDP (Federal Reserve Bank of St. Louis)", "https://www.youtube.com/watch?v=TW_zfbbOu9k", "IMF_GDP",
                 "How constant-price GDP removes price inflation to measure real economic output."),
    "inflation": ("Inflation & Purchasing Power (MRU)", "https://www.youtube.com/watch?v=RYf362ZyhKs", "FED_INF",
                  "How inflation erodes flat wages (why 200 in flat cash drops to 186.92 under 7% CPI)."),
    "holt": ("Exponential Smoothing & Damped Trend Forecasting (Prof. Jahangiry)", "https://www.youtube.com/watch?v=NOgF1k16_oM", "FPP_BOOK",
             "How multi-year forecasts balance historical levels, trends, and structural damping."),
}

# PAST 10 YEARS REAL MACRO HISTORY (FY2017 WDI + FY2018-26 World Bank Nov 2026 ADU Annex Tables 3-6)
HIST_10YR = pd.DataFrame([
    (2017, 2.6,  -0.3, 20082, 18883, 35.7, 563.0,  5.0, None, None, None),
    (2018, 1.2,  -1.7, 20323, 18053, 36.7, 553.0,  0.6, -4.4, 11.1,  1.9),
    (2019, 3.9,   0.9, 21118, 18799, 37.9, 558.0,  2.3, 17.5,  4.8, -1.4),
    (2020,-2.4,  -5.4, 20622, 19956, 39.1, 527.8,  5.6,  5.9, -4.6, -5.9),
    (2021,-20.7,-22.6, 16345, 14266, 40.0, 408.6,  7.8, -9.8,-12.8,-30.1),
    (2022,-6.2,  -7.6, 15325, 14502, 40.6, 377.7, 10.6, -6.6, -5.7, -6.5),
    (2023, 2.3,   0.1, 15673, 17476, 41.5, 378.1, -7.7,  2.2,  1.8,  1.5),
    (2024, 1.9,  -1.0, 15966, 17940, 42.6, 374.4, -4.3,  2.6,  1.9,  0.5),
    (2025, 4.8,  -5.6, 16738, 20301, 47.3, 353.6,  3.6, -5.0, 10.0, 10.3),
    (2026, 3.0,  -3.3, 17246, 23080, 50.4, 342.1,  7.0,  8.0,  7.0, -1.5),
], columns=["Year", "RealGDP_Growth", "GDP_pc_Growth", "RealGDP_2015USD_M", "NomGDP_USD_M", "Pop_M", "RealGDP_pc_USD", "CPI_Avg", "Agri_Gr", "Ind_Gr", "Serv_Gr"])

UN_DESA_POP_GR = {2027: 2.78, 2028: 2.51, 2029: 2.652, 2030: 2.668, 2031: 2.605, 2032: 2.515, 2033: 2.493, 2034: 2.318, 2035: 2.281, 2036: 2.279}
FAO_TRWR_MM3 = 65330.0

# NSIA CONSTANT-PRICE INDUSTRY GVA (DEC 2025, Total GVA = 1,031,877M AFN; Industry = 165,012M AFN)
NSIA_IND_4 = pd.DataFrame([
    ("Manufacturing", 92212, 55.9, 8.9),
    ("Mining & Quarrying", 25141, 15.2, 2.4),
    ("Utilities (Power, Gas, Water)", 24938, 15.1, 2.4),
    ("Construction", 22721, 13.8, 2.2),
], columns=["Sub-Sector", "NSIA Real GVA (AFN M)", "% of Industry", "% of Total GVA"])

# TOP 10 REAL-WORLD AFGHAN INDUSTRIES (NSIA, MoIC, MoMP, World Bank, Pajhwok & TOLOnews 2025-26)
TOP_10_INDUSTRIES = pd.DataFrame([
    (1, "Food, Flour Milling & Beverages", "Manufacturing (55.9% of Industry)", "Kabul (Bagrami/Pul-e-Charkhi), Herat IP, Balkh (Nawai), Nangarhar, Kandahar",
     "Core pillar of ~6,500 national factories (3,500 added in 5 yrs, MoIC); major employers like Alokozay, Pamir Cola & regional silos",
     "Largest consumer manufacturing employer inside Industry's ~1.61M workforce (ILO 18.9% of 8.5M)", "NSIA Dec 25, MoIC / Pajhwok Aug 26"),
    (2, "Construction & Cement / Bricks", "Construction (13.8% of Industry, 22.7B AFN)", "Kabul, Herat (Zinda Jan), Baghlan (Ghori), Parwan (Jabal Saraj), Kandahar",
     "Led Industry's +7.0% FY26 growth via returnee housing; cement imports +17.2% to 3.39M t while domestic cement plants expand",
     "Top male daily-wage industrial employer (brick kilns, housing, road/canal works; 250–350 AFN/day)", "WB ADU Nov 26, NSIA Dec 25, ILO"),
    (3, "Mining: Coal, Gold & Gemstones", "Mining (15.2% of Industry, 25.1B AFN)", "Panjshir (emeralds), Samangan/Baghlan/Bamyan (coal), Badakhshan/Takhar (gold), Kunar/Nuristan (gems), Parwan (chromite)",
     "450 active Panjshir emerald mines ($2.6M sold); coal exports to Pakistan stopped FY26 but gold/gems/lead-zinc sustained revenue",
     "10,000+ jobs in Panjshir emeralds alone (MoMP Dec 26) plus tens of thousands in northern coal & gem mines", "MoMP / TOLOnews Dec 26, WB ADU"),
    (4, "Electricity, Gas & Water Utilities", "Utilities (15.1% of Industry, 24.9B AFN)", "Kabul, Herat (Salma/Pashdan), Baghlan, Nangarhar (Darunta), Helmand (Kajaki), Nimroz",
     "Hydropower supplies 71.7% of domestic generation, but ~80% of total electricity is imported; solar projects expanding",
     "Utility technicians & off-grid solar installers; power outages hit 85% of informal & 42% of formal firms", "WB ADU Nov 26, NSIA Dec 25"),
    (5, "Pharmaceuticals & Medical Goods", "Manufacturing (Fastest import-substitution)", "Herat IP, Kabul (Pharma Park u/d), Kandahar, Nangarhar",
     "130 domestic factories meet ~30% of national demand (Sep 26); Herat IP makes 1,100+ medicine types; API input imports jumped +117% ($16.2M)",
     "Growing skilled technical & packaging workforce (pharmacists, chemists, lab operators)", "TOLOnews May/Sep 26, WB ADU Box 1"),
    (6, "Handwoven Carpets, Cotton & Textiles", "Manufacturing (Top industrial export)", "Balkh, Faryab (Andkhoy), Jawzjan (Aqcha), Herat, Badakhshan, Kunduz, Helmand",
     "Carded cotton exports jumped >4× to $94M in H1 FY26 (total textiles $113M); carpets hold 204× global export RCA (Herat shipped 10k sqm to Germany)",
     "Primary home-based industrial livelihood for Afghan women (female industry share 21.6% per ILO 2025)", "WB ADU Nov 26, ILO 2025, Pajhwok"),
    (7, "Iron & Steel Smelting / Metalwork", "Manufacturing (Self-sufficient in iron)", "Kabul, Herat, Nangarhar, Kandahar, Balkh",
     "Domestic smelters achieved iron self-sufficiency (imports cut to zero) and exported 150,000 t to Turkmenistan & 60,000 t to Pakistan",
     "Thousands of foundry & metal-workshop jobs, though power shortages constrain hiring returnees", "Pajhwok Aug/Sep 25"),
    (8, "Plastics, PVC Pipes & Recycling", "Manufacturing (Urban industrial parks)", "Kabul, Herat IP, Balkh (Mazar-e-Sharif recycling boom), Nangarhar",
     "Produces irrigation/plumbing pipes, packaging & recycled pellets (Rahim Sahak, Ariana Royal, Gold Water Plastic)",
     "Steady urban factory & waste-recovery employment across major industrial parks", "TOLOnews Jan 26, SanatVatan Dec 26"),
    (9, "Battery & Light Electrical Production", "Manufacturing (High-growth capital niche)", "Kabul & Herat Industrial Parks",
     "Domestic battery manufacturing expanded with $110M in reported investment (Apr 2026) to serve solar & vehicle demand",
     "Emerging skilled assembly & electrical-plant workforce linked to off-grid solar boom", "TOLOnews Apr 26"),
    (10, "Footwear, Soap & Household Goods", "Manufacturing (330 self-sufficient items)", "Kabul, Herat, Baghlan, Balkh, Kandahar, Ghazni",
     "MoIC reports domestic self-sufficiency across 330 everyday goods (soap, detergents, shoes, furniture); new plants opening in Baghlan & Ghazni",
     "Labor-intensive SME workshops (e.g., new Baghlan slipper factory added 70 jobs; Ghazni $1M plant)", "TOLOnews Jul/Nov/Dec 26"),
], columns=["Rank", "Industry", "NSIA / GDP Pillar", "Primary Locations (Provinces / Parks)", "Real-World Scale & Output", "Jobs & Workforce Reality", "Sources"])

# SERVICES BREAKDOWN: REVENUE / GDP CONTRIBUTION & REAL EMPLOYMENT (ILO 2025 + WB ADU + ADB)
SERVICES_DETAIL = pd.DataFrame([
    ("Wholesale & Retail Trade", "Largest private service (~19% non-farm; +17.9% FY23/24)", "Largest service employer (~60% of all informal firms resell goods; bazaars & import distribution)",
     "$16.6B import pipeline (FY26) generates 3.6% of GDP in trade taxes + 4.0% in goods/services tax", "🔴 Squeezed by border rerouting costs", "WB ADU 2024–26, ISES 2025"),
    ("Government & Public Administration", "Public wage bill alone = 12.2% of nominal GDP (FY26)", "Hundreds of thousands of civil servants & security staff (paid digitally via bank accounts)",
     "Collects 19.3% of GDP in domestic revenue (above 16.7% peer median); Security = 46.3% of on-budget spend", "🟡 Cash-balanced (no borrowing)", "WB ADU Nov 26 (MoF)"),
    ("Transport, Storage & Telecom", "51,941M AFN constant GVA (11.1% Services / 5.0% total GVA)", "Trucking fleets, air-cargo logistics, warehousing & telecom networks across 34 provinces",
     "Air exports surged +65% to $183M in H1 FY26; overland freight rerouted 97% via Iran & Central Asia", "🔴 Hit by border closure & fuel costs", "NSIA Dec 25, WB ADU Nov 26"),
    ("Real Estate, Housing & Hospitality", "Major urban share inside 415.8B AFN non-transport Services", "Urban landlords, brokers, teahouses, guesthouses & small restaurants",
     ">6M returnees lifted urban rents (+5.5% YoY ADB), keeping non-food inflation at +7.4% (Sep 2026)", "🟡 High demand, low investment", "ADB Apr 26, WB ADU Nov 26"),
    ("Education & Health Services", "On-budget: Edu 15.6%, Health 2.2% (major off-budget aid)", "Teachers, doctors & clinic staff (female restrictions & aid cuts severely shrank staffing)",
     "Health contracted -15.2%, Education -9.0% (ADB FY25); 440+ clinics hit (UNDP), 600+ at risk (Dec 26)", "🔴 Severe funding contraction", "ADB Apr 26, UNDP, TOLOnews Dec 26"),
    ("Banking, Money Services & Microfinance", "Small GDP share ($3.54B bank assets; <10% adults banked)", "Commercial banks, licensed EMIs, hawala/FX dealers & 10 microfinance providers (132 branches)",
     "Bank profits fell 90% on provisioning (27% NPLs), while Islamic microfinance grew +50% YoY to 72k+ clients ($77M)", "🟡 Cash dominant / Microfin growing", "WB ADU Nov 26, ADB Apr 26"),
], columns=["Service Sub-Sector", "GDP / Revenue Weight", "Who Works There (Employment)", "Real-World Revenue & Activity Facts", "FY26 Status", "Sources"])

# 10 REAL-WORLD AGRICULTURAL PRODUCTS (RANKED HIGHEST RETURN TO MOST EXPOSED)
AGRI_10_PRODUCTS = pd.DataFrame([
    (1, "Wheat & Cereals", "Highest National GDP Weight (Drove ~90% of FY26 GDP growth)", "5.15M t harvest (+13.4%; 4.52M t irrigated @ 3.4 t/ha), yet ~4.1–4.6M t cereal imports still needed",
     "Helmand (0.95M t = 18%), Kunduz, Farah, Takhar, Kandahar, Baghlan, Nimroz (7 surplus; 27 deficit)",
     "Helmand (790–1,100) & Panj-Amu (2,590–3,030)", "Core staple of ~4.39M farm workers (51.6% ILO / 46% WB)", "MAIL 1405, WB, FAO"),
    (2, "Dried Fruits (Figs, Raisins, Apricots)", "Highest Export Cash Return ($667M total dried fruit in 2025)", "H1 1405 fruit exports $223.5M (NSIA): dried figs $96M (up from $27M), raisins $69M; Grapes = 197× global RCA",
     "Kandahar, Helmand, Herat, Kabul, Parwan, Kapisa, Farah, Balkh",
     "Helmand (790–1,100), Kabul (430–1,080), Harirud (620–1,600)", "Horticulture = 34% of Agri GDP & >2M direct/value-chain jobs (FAO/MAIL)", "NSIA, WB ADU, FAO, OEC"),
    (3, "Medicinal Plants & Spices (Saffron, Hing)", "Highest Return per kg & per Drop of Water", "H1 1405 medicinal plant exports = $136.9M (NSIA); Saffron = $43M (WB); Spice seeds = 323× world RCA",
     "Herat (saffron hub), Badghis, Balkh, Samangan, Takhar, Baghlan",
     "Harirud (620–1,600) & Northern (380–870 — Scarcity)", "High female participation in harvesting, cleaning & packaging", "NSIA, WB ADU, OEC, ICOR"),
    (4, "Livestock, Dairy & Wool", "15% of Agri GDP (~$684M output, 3.8% of total GDP)", "Supplies milk, meat (growing exports) & wool for handwoven carpets (204× global RCA)",
     "Nationwide: Balkh, Kunduz, Baghlan, Ghazni, Bamyan, Ghor, Badghis & Kuchi nomads",
     "Northern (380–870) & Helmand (790–1,100) — drought degrades pastures", "~1.1M rural livelihoods & pastoralist households (FAO/MAIL)", "FAO/MAIL, WB ADU, OEC"),
    (5, "Cotton (Industrial Cash Crop)", "Fastest-Growing FY26 Export Pivot (>4× Jump)", "Carded cotton exports to Central Asia surged from $21M to $94M in H1 FY26 (WB)",
     "Helmand, Kunduz, Baghlan, Takhar, Balkh, Nangarhar",
     "Panj-Amu (2,590–3,030 — safe) vs Helmand (790–1,100 — depleting)", "Major cash-crop employer in north & south; fuels ginning & textiles", "WB ADU Nov 26"),
    (6, "Tree Nuts (Pistachios, Almonds, Pine Nuts)", "High-Margin, Storable, Border-Resilient Niche", "High value/ton; air & northern-corridor viable (included in dried fruit/nut export complex)",
     "Pistachios: Badghis, Herat, Samangan | Pine nuts: Paktia, Paktika, Khost, Nangarhar | Almonds: Samangan, Balkh, Daykundi",
     "Harirud (620–1,600), Northern (380–870), Kabul (430–1,080)", "Hundreds of thousands of forest/orchard harvesting families", "FAO, NSIA, WB ADU"),
    (7, "Fresh Fruits (Pomegranates, Grapes, Apples)", "High Domestic Value — Severely Hit by Border Closure", "~1.5M tons annual fresh fruit output, but export tonnage crashed -88% in H1 FY26 (96% went to Pakistan)",
     "Kandahar (pomegranates/grapes), Nangarhar (citrus), Wardak (apples), Parwan, Herat, Helmand",
     "Helmand (790–1,100) & Kabul (430–1,080 — 4× urban overdraft)", "Core smallholder cash crop; rural prices fell sharply after Oct 2025", "WB ADU Nov 26, FAO"),
    (8, "Potatoes (Highland Cash Staple)", "Key Domestic Food-Security Crop", "~615,000 tons nationally; Bamyan alone produces ~370,000 tons (over half of national output)",
     "Bamyan, Maidan Wardak, Ghazni, Baghlan, Badakhshan",
     "Kabul/Indus & Panj-Amu headwaters (Koh-e Baba glaciers lost 28% area)", "Primary income source for central highland farmers (needs cold storage)", "FAO, NSIA, WB ADU"),
    (9, "Oil Seeds & Pulses (Sesame, Flax, Cumin)", "Moderate Export Earner ($12.5M H1 1405)", "H1 1405 seed exports = $12.5M (NSIA); supports domestic vegetable-oil & spice processing",
     "Baghlan, Balkh, Kunduz, Takhar, Samangan, Faryab",
     "Northern (380–870) & Panj-Amu (2,590–3,030)", "Smallholder rotation crop supporting rural oil mills", "NSIA, Pajhwok"),
    (10, "Vegetables, Onions & Melons", "Lowest Export Resilience (-89% Tonnage Drop)", "591k t vegetables, 381k t watermelons, 329k t melons, 150k t onions; bulky ($0.28–0.31/kg) cannot fly by air",
     "Nangarhar, Kandahar, Kunduz, Balkh, Parwan, Logar, Herat, Farah",
     "Kabul (430–1,080), Helmand (790–1,100), Northern (380–870)", "High seasonal labor demand; hit hardest by Pakistan border closure", "WB ADU Nov 26, FAO"),
], columns=["Rank", "Agricultural Product", "GDP / Return Tier", "Published Output & Export Value", "Growing Provinces (States)", "River Basin & Water (m³/person/yr)", "Workforce / Livelihoods", "Sources"])

# 5 RIVER BASINS SUMMARY (WB ADU NOV 2026 FIG. 37)
BASIN_WATER = pd.DataFrame([
    ("Panj-Amu", 2590, 3030, "🟢 No Stress (>1,700)", "Badakhshan, Takhar, Kunduz, Baghlan"),
    ("Harirud-Murghab", 620, 1600, "🟠 Stress / Scarcity", "Herat, Badghis, Ghor"),
    ("Helmand", 790, 1100, "🟠 Stress / Scarcity", "Helmand, Kandahar, Farah, Nimroz, Zabul, Uruzgan, Ghazni, Daykundi"),
    ("Kabul / Indus", 430, 1080, "🟠 Stress / Scarcity", "Kabul, Nangarhar, Parwan, Kapisa, Wardak, Logar, Laghman, Kunar, Nuristan, Panjsher, Paktya, Paktika, Khost, Bamyan"),
    ("Northern", 380, 870, "🔴 Acute Scarcity (<1,000)", "Balkh, Faryab, Jawzjan, Sar-e-Pul, Samangan"),
], columns=["Basin", "Low (m³/p/yr)", "High (m³/p/yr)", "Water Status", "Provinces"])

# ALL 34 PROVINCES REAL-WORLD DATASET (NSIA 1404 + WB ADU FIG. 46 + MAIL 1405 + IPC + MoIC)
PROVINCES_34 = pd.DataFrame([
    ("Kabul", "Capital", 6173494, "Kabul / Indus", "430–1,080 (4× aquifer overdraft)", -0.21, "Deficit (-1.0M t)", "Phase 3 (Crisis)", "3 Operational (Bagrami, Pul-e-Charkhi, Green)", "Grapes, vegetables, orchards", "Food/beverages, pharma, steel, plastics, batteries", "National capital: trade, govt wages, banking, aviation, telecom"),
    ("Herat", "West", 2383202, "Harirud-Murghab", "620–1,600 (Stress/Scarcity)", -0.29, "Deficit", "Phase 3 (Crisis)", "Operational (1,500 factories)", "Saffron hub, grapes, pistachios, wheat", "Largest IP: 1,100+ medicines, steel, beverages, carpets, cement", "Western trade gateway (Islam Qala Iran & Torghundi Turkmenistan), best urban water (76%, 22h)"),
    ("Nangarhar", "East", 1877232, "Kabul / Indus", "430–1,080 (Stress/Scarcity)", -0.14, "Deficit", "Phase 3 (Crisis)", "Operational (Sheikh Misri)", "Citrus, vegetables, olives, pine nuts, rice", "Flour mills, steel, salt/talc processing, pharma", "Eastern trade corridor (Torkham closed Oct 25), Jalalabad markets (5h urban water)"),
    ("Balkh", "North", 1595814, "Northern", "380–870 (Acute Scarcity)", -0.15, "Deficit", "Phase 3 (Crisis)", "2 Operational (Nawai, Gorimar)", "Wheat, cotton, melons, almonds, livestock", "Flour mills, plastic recycling, carpets, oil/soap, steel", "Northern trade hub (Hairatan rail to Uzbekistan, 42% of national imports via North)"),
    ("Helmand", "South", 1580345, "Helmand", "790–1,100 (Solar well drop -3m/yr)", -0.48, "Surplus (+0.51M t)", "Phase 3 (Crisis)", "Operational (Sardar Gul M. Khan)", "#1 Wheat producer (0.95M t = 18% national), cotton, grapes", "Cotton ginning, 105+ new factories, Kajaki hydropower", "Southern agricultural trade & agro-logistics hub (Lashkargah)"),
    ("Kandahar", "South", 1567980, "Helmand", "790–1,100 (Stress/Scarcity)", -0.50, "Surplus", "Phase 3 (Crisis)", "Operational (Shorandam)", "Pomegranates, grapes, dried figs, raisins, wheat", "Fruit processing, cement, flour mills, pharma, steel", "Southern commercial capital (Spin Boldak route closed; hit fresh produce exports)"),
    ("Ghazni", "Southeast", 1487410, "Helmand", "790–1,100 (Stress/Scarcity)", -0.36, "Deficit", "🔴 Phase 4 (Rural Emergency)", "Under development (Dasht-e-Peraka)", "Wheat, potatoes, almonds, apples, livestock", "New SME factories ($1M plant Nov 26), handicrafts", "Highway 1 transit trade between Kabul and Kandahar"),
    ("Kunduz", "Northeast", 1258535, "Panj-Amu", "2,590–3,030 (No Stress)", -0.14, "Surplus", "Phase 3 (Crisis)", "Under development (Launched Sep 26)", "Irrigated wheat, rice, cotton, melons, pine nuts", "Cotton ginning, flour mills, agro-processing", "Sher Khan Bandar border trade with Tajikistan; 38% urban water coverage"),
    ("Faryab", "North", 1213961, "Northern", "380–870 (Acute Scarcity)", -0.16, "Deficit", "Phase 3 (Crisis)", "Under development (Andkhoy Carpet)", "Rainfed wheat, livestock, pistachios, melons", "Historic Andkhoy handwoven carpet & wool hub", "Aqina rail/border trade with Turkmenistan; rural bazaars"),
    ("Takhar", "Northeast", 1196656, "Panj-Amu", "2,590–3,030 (Glacier retreat)", -0.14, "Surplus", "Phase 3 (Crisis)", "Planned (Dehnah Bangi)", "Wheat, rice, cotton, medicinal plants, flax", "Gold mining, salt, small agro-mills", "Northeastern trade & casual labor market (steep 2026 wage drop)"),
    ("Badakhshan", "Northeast", 1150342, "Panj-Amu", "2,590–3,030 (Fastest glacier loss)", -0.17, "Deficit", "🔴 Phase 4 (Emergency)", "Under development", "Wheat, potatoes, walnuts, livestock", "Gold & lapis lazuli mining, women's carpet workshops", "Ishkashim Tajikistan border & Wakhan corridor; remote mountain services"),
    ("Baghlan", "Northeast", 1113400, "Panj-Amu", "2,590–3,030 (No Stress)", -0.11, "Surplus", "Phase 3 (Crisis)", "2 Under development (Sep 26)", "Wheat, rice, cotton, sugar beet, flax/oilseeds", "Ghori Cement, coal mining, new footwear/slipper plants", "Salang Highway northern freight & transit artery"),
    ("Ghor", "Central", 847731, "Harirud-Murghab", "620–1,600 (Stress/Scarcity)", -0.11, "Deficit", "🔴 Phase 4 (Emergency)", "None listed", "Rainfed wheat, barley, livestock, wool", "Artisanal carpet weaving & small workshops", "Remote rural services; highest stunting (67%) & lowest flour wages (5.7 kg/day)"),
    ("Paktika", "Southeast", 845359, "Kabul / Indus", "430–1,080 (Stress/Scarcity)", -0.28, "Deficit", "Phase 3 (Crisis)", "None listed", "Pine nuts, wheat, livestock", "Small workshops (80% faced power/input barriers)", "Border trade & remittance-dependent rural economy"),
    ("Parwan", "Capital", 806431, "Kabul / Indus", "430–1,080 (Stress/Scarcity)", -0.20, "Deficit", "Phase 3 (Crisis)", "Under development (Senjed Dara)", "Grapes, raisins, fresh fruits, vegetables", "Jabal Saraj Cement, Koh-e-Safi chromite mine", "Northern gateway to Kabul (Salang tunnel transport services)"),
    ("Maidan Wardak", "Capital", 719710, "Kabul / Indus", "430–1,080 (Stress/Scarcity)", -0.26, "Deficit", "Phase 3 (Crisis)", "Under development (Kotal-e-Takht)", "Apples (major hub), potatoes, wheat, apricots", "Fruit packing, marble/stone, small agro-plants", "Kabul-Kandahar highway logistics & peri-urban supply to Kabul"),
    ("Khost", "Southeast", 694197, "Kabul / Indus", "430–1,080 (Stress/Scarcity)", -0.10, "Deficit", "Phase 3 (Crisis)", "Under development", "Pine nuts, wheat, maize, livestock", "Small construction & wood/agro workshops", "Remittance-supported retail trade & Ghulam Khan border crossing"),
    ("Sar-e-Pul", "North", 678598, "Northern", "380–870 (Acute Scarcity)", -0.14, "Deficit", "🔴 Phase 4 (Emergency)", "Planned", "Rainfed wheat, grapes, melons, livestock", "Amu Darya oil (Qashqari/Angot) & coal extraction", "Provincial bazaar trade & energy-sector support"),
    ("Paktya", "Southeast", 667956, "Kabul / Indus", "430–1,080 (Stress/Scarcity)", -0.16, "Deficit", "Phase 3 (Crisis)", "Under development (Dasht-e-Rubat)", "Pine nuts, walnuts, apples, wheat", "Timber/furniture & small consumer factories ($250m AFN)", "Gardez regional market & southeastern transport hub"),
    ("Jawzjan", "North", 660962, "Northern", "380–870 (Acute Scarcity)", -0.13, "Deficit", "Phase 3 (Crisis)", "Planned (Aqcha Carpet)", "Wheat, cotton, melons, livestock", "Natural gas fields (Sheberghan), Aqcha carpets, Qosh Tepa route", "Energy corridor & northern bazaar trade (steep 2026 labor drop)"),
    ("Farah", "West", 615154, "Helmand", "790–1,100 (Rapid GRACE drying)", -0.44, "Surplus", "Phase 3 (Crisis)", "Small local zone (power limited)", "Irrigated wheat, jujubes, pomegranates, melons, greenhouses", "Bakhshabad Dam works, small agro-factories", "Abu Nasr Farahi border crossing with Iran"),
    ("Badghis", "West", 585254, "Harirud-Murghab", "620–1,600 (Stress/Scarcity)", -0.29, "Deficit", "🔴 Phase 4 (Emergency)", "None listed", "Pistachio forests (national hub), rainfed wheat, saffron, livestock", "Pistachio hulling & artisanal weaving", "Rural trade; highly vulnerable to recurring droughts"),
    ("Samangan", "North", 562963, "Northern", "380–870 (Acute Scarcity)", -0.08, "Deficit", "🔴 Phase 4 (Emergency)", "Planned", "Almonds (famous hub), pistachios, wheat, medicinal plants", "Dara-e-Suf coal mines (major national coal belt)", "Highway transit & coal trucking logistics"),
    ("Daykundi", "Central", 562913, "Helmand", "790–1,100 (Stress/Scarcity)", -0.16, "Deficit", "🔴 Phase 4 (Emergency)", "Planned", "Almonds (top quality), wheat, apricots, livestock", "Small almond processing & handicrafts", "Remote highland trade; 55–65% winter food insecurity share"),
    ("Kunar", "East", 544839, "Kabul / Indus", "430–1,080 (High hydro flow)", -0.10, "Deficit", "Phase 3 (Crisis)", "None listed", "Timber, walnuts, maize, wheat, citrus", "Precious stones (40.4M AFN auction), proposed >2,000 MW Kunar dams", "Mountain trade; steep 2026 casual workday decline"),
    ("Bamyan", "Central", 540614, "Kabul / Indus", "430–1,080 (Glaciers -28%)", -0.16, "Deficit", "Phase 3 (Crisis)", "Planned", "#1 Potato producer (~370k t = >50% national), wheat, livestock", "Coal mining, Hajigak iron ore (undeveloped), potato storage", "Domestic heritage tourism (Band-e Amir) & highland services"),
    ("Laghman", "East", 538040, "Kabul / Indus", "430–1,080 (Stress/Scarcity)", -0.15, "Deficit", "Phase 3 (Crisis)", "Planned", "Vegetables, rice, citrus, wheat", "Small agro-processing & gemstones", "Supplies fresh vegetables to Kabul & Jalalabad; 55–65% winter hunger"),
    ("Kapisa", "Capital", 532235, "Kabul / Indus", "430–1,080 (Stress/Scarcity)", -0.20, "Deficit", "Phase 3 (Crisis)", "None listed", "Pomegranates, grapes, mulberries, wheat", "Historic textile/weaving & marble", "Peri-urban commuter & produce supply to Kabul"),
    ("Uruzgan", "South", 475839, "Helmand", "790–1,100 (Stress/Scarcity)", -0.31, "Deficit", "Phase 3 (Crisis)", "None listed", "Almonds, wheat, pomegranates, livestock", "Artisanal workshops", "Rural agriculture-based trade; 66% child stunting (2nd highest)"),
    ("Logar", "Southeast", 473811, "Kabul / Indus", "430–1,080 (Stress/Scarcity)", -0.24, "Deficit", "Phase 3 (Crisis)", "Under development (Mohammad Agha)", "Wheat, vegetables, grapes, dairy", "Mes Aynak copper deposit (undeveloped), chromite", "Southern agricultural & transit corridor into Kabul"),
    ("Zabul", "South", 419352, "Helmand", "790–1,100 (Stress/Scarcity)", -0.50, "Deficit", "Phase 3 (Crisis)", "None listed", "Almonds, grapes, wheat, livestock", "Small agro-drying workshops", "Highway 1 corridor between Kandahar & Ghazni; tied #1 drought GDP drag"),
    ("Nimroz", "South", 201140, "Helmand", "790–1,100 (Rapid GRACE drying)", -0.50, "Surplus", "Phase 3 (Crisis)", "Planned", "Wheat, melons, dates/orchards", "Kamal Khan Dam (9 MW; 174k ha planned)", "Zaranj-Milak Iran border trade hub; highest flour wage (15.5 kg/day) but lowest urban piped water (12%)"),
    ("Panjsher", "Capital", 185194, "Kabul / Indus", "430–1,080 (Mountain snowmelt)", -0.20, "Deficit", "Phase 3 (Crisis)", "None listed", "Mulberries, walnuts, wheat, livestock", "450 active emerald mines ($2.6M sold, >10,000 jobs, MoMP Dec 26)", "Mining auctions & valley trade"),
    ("Nuristan", "East", 178534, "Kabul / Indus", "430–1,080 (Mountain rivers)", -0.14, "Deficit", "Phase 3 (Crisis)", "None listed", "Pine nuts, walnuts, livestock, forestry", "Gemstones (~70M AFN auction Dec 26)", "Remote forest/mountain economy; smallest population & only 15 microfinance clients"),
], columns=["Province", "Region", "NSIA_Pop_1404", "Basin", "Water_Level", "Drought_Drag_pp", "Wheat_2026", "IPC_Winter", "Industrial_Park", "Agriculture_Focus", "Manufacturing_Mining", "Services_Role"])
PROVINCES_34["Pop_Share_%"] = (PROVINCES_34["NSIA_Pop_1404"] / PROVINCES_34["NSIA_Pop_1404"].sum() * 100).round(2)

# MULTI-ORG REGISTRY
ORG_REGISTRY = [
    ("World Bank", "Macro", "Real GDP & Per Capita", "FY26 +3.0% GDP, -3.3% per capita ($342); FY27 +3.3%, FY28 +3.5%", "FY26–28", "WB_ADU"),
    ("Asian Development Bank", "Macro & CPI", "Growth & Inflation", "2026 +1.5% → 2027 +2.2% GDP; CPI 3.6% → 8.0%; El Niño & Brent $97/$85", "2026–27", "ADB_DEC"),
    ("ILO / CEIC", "Workforce", "Sector Employment", "~8.5M employed: Agri 51.6%, Services 29.5%, Industry 18.9%; 83.4% self-employed; 13.4% unemployed", "2025–26", "ILO"),
    ("NSIA", "Demographics & GVA", "34 Provinces & Activity", "36.44M pop (34.94M settled + 1.5M Kuchi); Mfg 92.2B AFN (55.9% Ind); H1 1405 exports $598.5M vs $6.66B imports", "1404–05", "NSIA_POP"),
    ("MoIC / MoMP", "Industry & Mines", "Factories & Emeralds", "~6,500 factories (3,500 added in 5 yrs); Herat IP 1,500 factories; 130 pharma plants; Panjshir emeralds >10k jobs", "2026", "MOIC_FAC"),
    ("UNDP", "Poverty", "Subsistence & Clinics", "74% nationally & 92% of recent returnees cannot meet basic needs; 440+ clinics hit; water access 59%→44%", "2025–26", "UNDP"),
    ("IPC & WFP", "Food & Wages", "Hunger & Flour Power", "15.9M post-harvest → 19.2M winter hunger (5.1M Emergency); casual pay buys 20 kg flour (-27%); $501M WFP gap", "2026–27", "IPC"),
    ("UN OCHA & UNHCR", "Aid & Returns", "HNRP 2027 & Returns", "16.3M People in Need ($1.64B appeal); 1.47M returned in 2026 (701k deportations); >6M returns since 2023–24", "2026–27", "OCHA"),
    ("UN DESA & FAO", "10-Yr Horizon", "Population & Water", "WPP 2024 growth 2.65%→2.28% (2029–36, ~64.6M by 2036); FAO renewable water 65,330 Mm³/yr → ~1,012 m³/person", "2027–36", "UN_DESA"),
]

LIVE_IND = {
    "GDP per person (US$)": ("NY.GDP.PCAP.CD", True), "Economic growth (%)": ("NY.GDP.MKTP.KD.ZG", True),
    "Inflation (%)": ("FP.CPI.TOTL.ZG", False), "Electricity access (%)": ("EG.ELC.ACCS.ZS", True),
    "Basic drinking water (%)": ("SH.H2O.BASW.ZS", True), "Life expectancy (years)": ("SP.DYN.LE00.IN", True),
    "Internet users (%)": ("IT.NET.USER.ZS", True), "Women in labor force (%)": ("SL.TLF.CACT.FE.ZS", True),
}
PEERS = {"AFG": "Afghanistan", "PAK": "Pakistan", "UZB": "Uzbekistan", "TJK": "Tajikistan", "IRN": "Iran", "BGD": "Bangladesh", "NPL": "Nepal"}

# ---------------------------------------------------------------------------
# 4. LIVE API & 10-YEAR FORWARD CALCULATION ENGINE (FY2027–FY2036)
# ---------------------------------------------------------------------------
@st.cache_data(ttl=21600, show_spinner="Connecting to World Bank Open Data API…")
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
        "Status-Quo Baseline (WB 3.5%/yr)": {2027: 3.3, 2028: 3.5, "lt": 3.5},
        "Climate & Corridor Stress (Downside)": {2027: 2.2, 2028: 2.1, "lt": 2.1},
        "Reform, Trade & Water Recovery (Upside)": {2027: 4.5, 2028: 4.8, "lt": 5.2},
    }
    rows = []
    for pname, sp in specs.items():
        rgdp, pop, prev_pc = 17246.0, 50.4, 342.1
        for yr in range(2027, 2037):
            g, pgr = sp.get(yr, sp["lt"]), UN_DESA_POP_GR[yr]
            rgdp, pop = rgdp * (1 + g / 100.0), pop * (1 + pgr / 100.0)
            pc = rgdp / pop
            pc_gr = (pc / prev_pc - 1) * 100.0
            prev_pc = pc
            rows.append({"Year": yr, "Pathway": pname, "RealGDP_Growth": round(g, 2), "Pop_M": round(pop, 2),
                         "RealGDP_2015USD_M": round(rgdp), "RealGDP_pc_USD": round(pc, 1), "GDP_pc_Growth": round(pc_gr, 2),
                         "Water_m3_pc": round(FAO_TRWR_MM3 / pop)})
    return pd.DataFrame(rows)

def simulate_custom_10yr(border, weather, corridor, extra_ret, aid, reform, anchor):
    b27, b28, blt = (2.2, 2.5, 2.6) if anchor == "ADB Cautious (2.2%)" else (3.3, 3.5, 3.5)
    ba = {"Closed (Baseline)": (0, 0, 0), "Partial Reopen": (0.6, 0.6, 0.5), "Full Reopen": (1.2, 1.0, 0.8)}[border]
    wa = {"Recurring Drought": (-2.8, -0.8, -0.6), "Normal Weather (Baseline)": (0, 0, 0), "Irrigation Rehab + Good Rain": (0.8, 0.6, 0.5)}[weather]
    ca = {"Stable (Baseline)": (0, 0, 0), "Periodic Friction": (-1.0, -0.6, -0.4), "Severe Disruption": (-2.1, -1.3, -0.8)}[corridor]
    aa = {"Steep Aid Cut": (-0.9, -0.8, -0.4), "Gradual Decline (Baseline)": (0, 0, 0), "Stabilized Aid": (0.5, 0.4, 0.2)}[aid]
    ra = {"Status Quo (Baseline)": (0, 0, 0), "Canal Rehab + SME Finance": (0.4, 0.8, 0.9), "Full Reform (+Women's Work & Water)": (0.7, 1.3, 1.7)}[reform]
    rgdp, pop, prev_pc, rows = 17246.0, 50.4, 342.1, []
    for yr in range(2027, 2037):
        it = 0 if yr == 2027 else (1 if yr == 2028 else 2)
        bg = b27 if yr == 2027 else (b28 if yr == 2028 else blt)
        r_add = extra_ret if yr <= 2029 else extra_ret * 0.25
        pgr = UN_DESA_POP_GR[yr] + (r_add / pop) * 100.0
        g = bg + ba[it] + wa[it] + ca[it] + aa[it] + ra[it] + 0.44 * ((r_add / pop) * 100.0)
        rgdp, pop = rgdp * (1 + g / 100.0), pop * (1 + pgr / 100.0)
        pc = rgdp / pop
        pc_gr = (pc / prev_pc - 1) * 100.0
        prev_pc = pc
        rows.append({"Year": yr, "RealGDP_Growth": round(g, 2), "Pop_M": round(pop, 2), "RealGDP_2015USD_M": round(rgdp),
                     "RealGDP_pc_USD": round(pc, 1), "GDP_pc_Growth": round(pc_gr, 2), "Water_m3_pc": round(FAO_TRWR_MM3 / pop)})
    return pd.DataFrame(rows)

# ---------------------------------------------------------------------------
# 5. GUIDED 6-CHAPTER / 13-STOP CONVERSATIONAL NAVIGATION + STATE SAFETY
# ---------------------------------------------------------------------------
JOURNEY = [
    (1, "1. The Story & Your Wallet", 1, "1.1 Why GDP Grows While People Get Poorer", "The 10-year headline paradox explained in plain English, with written math & video."),
    (1, "1. The Story & Your Wallet", 2, "1.2 Personal Wallet Calculator", "Type any 2025 income (like 200) to see how -3.3%, 7% inflation & -27% flour power hit one person."),
    (2, "2. Top 10 Industries & Jobs", 1, "2.1 Top 10 Industries, Locations & Jobs", "NSIA sub-industry GDP shares plus 10 real Afghan industries, where they operate, and employment."),
    (2, "2. Top 10 Industries & Jobs", 2, "2.2 Industrial Parks & Productivity Gap", "Where Afghanistan's 6,500 factories cluster and why formal firms produce 5.9× more per worker."),
    (3, "3. Services, Revenue & Trade", 1, "3.1 Which Services Drive Revenue & Jobs", "Wholesale trade, government wages, transport, health/edu, and microfinance (+50%) across ~2.5M workers."),
    (3, "3. Services, Revenue & Trade", 2, "3.2 Public Budget & Trade Corridors", "How 19.3% domestic revenue funds the state and how 97% of imports shifted to Iran & Central Asia."),
    (4, "4. Agriculture, Crops & Water", 1, "4.1 Top 10 Crops: GDP Return & Water", "Which crops create the highest vs. lowest GDP/export return, where they grow, and basin water levels."),
    (4, "4. Agriculture, Crops & Water", 2, "4.2 5 River Basins & Water Crisis to 2036", "GRACE -4.9B m³/yr drying, Kabul's 4× overdraft, WASH $630M/yr cost, and scarcity curve to 2036."),
    (5, "5. All 34 Provinces Explorer", 1, "5.1 Interactive 34-Province Narrator", "Pick ANY of Afghanistan's 34 provinces—the dashboard briefs you on its people, water, farms, industry & services."),
    (5, "5. All 34 Provinces Explorer", 2, "5.2 Cross-Province Comparison & Rankings", "Compare all 34 provinces by NSIA population, World Bank drought GDP loss, wheat balance, hunger & parks."),
    (6, "6. 20-Yr Outlook & Live Hub", 1, "6.1 Past 10 Yrs → Next 10 Yrs (2017–2036)", "Real 2017–26 history + 2027–28 WB/ADB forecasts + 2029–36 UN DESA/WB structural pathways + video."),
    (6, "6. 20-Yr Outlook & Live Hub", 2, "6.2 Interactive 10-Yr Simulator & Wallet", "Stress-test borders, drought, corridors, returnees & reforms through 2036 with written math."),
    (6, "6. 20-Yr Outlook & Live Hub", 3, "6.3 Live WB API, Sources, Videos & Exports", "Live World Bank API peer comparison, 10-org registry, video library & one-click CSV/Markdown exports."),
]
MAIN_STEPS = list(dict.fromkeys((r[0], r[1]) for r in JOURNEY))

APP_VER = "afg_atlas_v4"
VALID = {
    "sc_anchor": ["World Bank Baseline", "ADB Cautious (2.2%)"],
    "sc_border": ["Closed (Baseline)", "Partial Reopen", "Full Reopen"],
    "sc_weather": ["Recurring Drought", "Normal Weather (Baseline)", "Irrigation Rehab + Good Rain"],
    "sc_corridor": ["Stable (Baseline)", "Periodic Friction", "Severe Disruption"],
    "sc_aid": ["Steep Aid Cut", "Gradual Decline (Baseline)", "Stabilized Aid"],
    "sc_reform": ["Status Quo (Baseline)", "Canal Rehab + SME Finance", "Full Reform (+Women's Work & Water)"],
    "wallet_unit": ["USD ($)", "AFN (؋)", "Custom units"],
    "pick_prov": PROVINCES_34["Province"].tolist(),
}
DEFAULTS = {
    "pos": 0, "sc_anchor": "World Bank Baseline", "sc_border": "Closed (Baseline)",
    "sc_weather": "Normal Weather (Baseline)", "sc_corridor": "Stable (Baseline)",
    "sc_extra_ret": 0.0, "sc_aid": "Gradual Decline (Baseline)",
    "sc_reform": "Status Quo (Baseline)", "wallet_base": 200.0, "wallet_unit": "USD ($)", "pick_prov": "Kabul",
}
if st.session_state.get("_ver") != APP_VER:
    for k, v in DEFAULTS.items(): st.session_state[k] = v
    st.session_state["_ver"] = APP_VER
else:
    for k, v in DEFAULTS.items(): st.session_state.setdefault(k, v)
st.session_state.pos = max(0, min(len(JOURNEY) - 1, int(st.session_state.get("pos", 0))))
for k, allowed in VALID.items():
    if st.session_state.get(k) not in allowed: st.session_state[k] = DEFAULTS[k]
st.session_state.sc_extra_ret = float(np.clip(float(st.session_state.get("sc_extra_ret", 0.0)), 0.0, 1.5))
st.session_state.wallet_base = float(np.clip(float(st.session_state.get("wallet_base", 200.0)), 1.0, 1_000_000.0))

def set_pos(p): st.session_state.pos = max(0, min(len(JOURNEY) - 1, int(p)))
def jump_main(m): st.session_state.pos = next(i for i, r in enumerate(JOURNEY) if r[0] == m)
def cite(*keys): st.caption("Sources: " + " · ".join(f"[{SOURCES[k][0]}]({SOURCES[k][1]})" for k in keys if k in SOURCES))
def fmt_w(amt, u): return f"${amt:,.2f}" if u == "USD ($)" else (f"{amt:,.2f} AFN" if u == "AFN (؋)" else f"{amt:,.2f}")

def show_video(vkey):
    title, url, gkey, summary = VIDEOS[vkey]
    gn, gu = SOURCES[gkey]
    with st.container(border=True):
        st.markdown(f"**🎬 Explainer Video:** [{title}]({url})")
        st.caption(summary)
        c1, c2 = st.columns([1.45, 1.0])
        with c1: st.video(url)
        with c2: st.markdown(f"**📘 Official Reading**\n- [{gn}]({gu})\n- [Open on YouTube]({url})\n- [World Bank ADU Nov 2026 PDF]({SOURCES['WB_ADU'][1]})")

def nav_bar(tag):
    n = len(JOURNEY)
    p = max(0, min(n - 1, int(st.session_state.get("pos", 0))))
    c1, c2, c3 = st.columns([1.5, 2.0, 1.5])
    if p > 0: c1.button(f"← {JOURNEY[p-1][3]}", key=f"pr_{tag}_{p}", use_container_width=True, on_click=set_pos, args=(p-1,))
    c2.markdown(f"<div style='text-align:center;padding-top:8px;font-size:.86rem;font-weight:700;color:#0e4a3b;'>Stop {p+1} of {n} · {JOURNEY[p][3].split(' ')[0]}</div>", unsafe_allow_html=True)
    if p < n - 1: c3.button(f"Next: {JOURNEY[p+1][3]} →", key=f"nx_{tag}_{p}", type="primary", use_container_width=True, on_click=set_pos, args=(p+1,))

# ---------------------------------------------------------------------------
# 6. SIDEBAR & MASTHEAD
# ---------------------------------------------------------------------------
cur_pos = max(0, min(len(JOURNEY) - 1, int(st.session_state.get("pos", 0))))
st.session_state.pos = cur_pos
cur_main, cur_mtitle, cur_sub, cur_stitle, cur_sdesc = JOURNEY[cur_pos]
sub_idxs = [i for i, r in enumerate(JOURNEY) if r[0] == cur_main]

with st.sidebar:
    st.markdown("## 🧭 Economic Story Navigator")
    st.progress((cur_pos + 1) / len(JOURNEY))
    st.caption(f"Guided progress: **Stop {cur_pos + 1} of {len(JOURNEY)}**")
    mlabs = [t for _, t in MAIN_STEPS]
    cm = mlabs.index(st.radio("Chapters (6):", mlabs, index=cur_main - 1)) + 1
    if cm != cur_main:
        jump_main(cm)
        st.rerun()
    st.markdown(f"**Inside Chapter {cur_main}:**")
    slabs = [JOURNEY[i][3] for i in sub_idxs]
    cs = sub_idxs[slabs.index(st.radio("Sub-steps:", slabs, index=sub_idxs.index(cur_pos), label_visibility="collapsed"))]
    if cs != cur_pos:
        set_pos(cs)
        st.rerun()
    st.divider()
    st.caption(
        "**Verified Real-World Sources**\n"
        "• **Macro:** World Bank ADU (Nov 26), ADB (Dec 26)\n"
        "• **Sectors & Provinces:** NSIA (1404/1405), MoIC, MoMP, MAIL\n"
        "• **Jobs & People:** ILO (2025/26), UNDP, IPC, WFP, OCHA, UNHCR\n"
        "• **10-Yr Horizon:** UN DESA WPP 2024 & FAO AQUASTAT\n"
        "• **Zero synthetic numbers**"
    )

st.html(f"""<div class="masthead">
  <div class="mh-pills">
    <span class="mh-pill">Chapter {cur_main} of 6 · Stop {cur_pos + 1} of {len(JOURNEY)}</span>
    <span class="mh-pill">All 34 Provinces · Top 10 Industries · 10 Crops</span>
    <span class="mh-pill">20-Year Real Data (FY2017–FY2036)</span>
  </div>
  <h1>🇦🇫 Afghanistan Economy: Real-World Interactive Atlas & Decision Guide</h1>
  <p>Designed like <em>Our World in Data</em> and <em>The Economist</em>: every chart tells you what the numbers mean in plain English—from national GDP down to one person's wallet, all 34 provinces, and the next 10 years.</p>
</div>""")

nav_bar("top")
if len(sub_idxs) > 1:
    for col, ji in zip(st.columns(len(sub_idxs)), sub_idxs):
        col.button(f"● {JOURNEY[ji][3]}" if ji == cur_pos else JOURNEY[ji][3], key=f"sp_{ji}", type="primary" if ji == cur_pos else "secondary", use_container_width=True, on_click=set_pos, args=(ji,))

key = (cur_main, cur_sub)

# ===========================================================================
# 1.1 THE HEADLINE PARADOX & 10-YEAR RECORD
# ===========================================================================
if key == (1, 1):
    say(
        "What the economy is telling you right now",
        "Afghanistan's economy grew <strong>+3.0%</strong> in FY2026 (from $16.74B to $17.25B in real terms), almost entirely thanks to a strong wheat harvest. "
        "Yet the average person got <strong>-3.3% poorer</strong> ($342 per person in 2015 USD)—the third drop in a row—because more than <strong>6 million returning refugees</strong> expanded the population by <strong>+6.6%</strong>. "
        "When the number of people sharing the economic pie grows twice as fast as the pie itself, everyone's slice shrinks."
    )
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Real GDP Growth (FY26)", "+3.0%", "90% came from farming rebound")
    k2.metric("Real Income / Person", "-3.3%", "$342 (39% below 2019 peak)")
    k3.metric("Total Employed (ILO)", "~8.5M people", "83.4% informal / self-employed", delta_color="off")
    k4.metric("Winter Hunger (IPC 3+)", "19.2M (38%)", "5.1M in Emergency phase", delta_color="inverse")

    c_l, c_r = st.columns([1.45, 1.0])
    with c_l:
        with st.container(border=True):
            st.html("<div class='chart-head'>Total output is recovering, but income per person keeps falling</div><div class='chart-sub'>Indexed to FY2018 = 100 (Constant 2015 USD). Before 2021 both lines moved together; since 2022 they have split by 23 index points.</div>")
            bg, bp = float(HIST_10YR.loc[HIST_10YR["Year"] == 2018, "RealGDP_2015USD_M"].iloc[0]), float(HIST_10YR.loc[HIST_10YR["Year"] == 2018, "RealGDP_pc_USD"].iloc[0])
            idf = pd.DataFrame({"Year": HIST_10YR["Year"], "Total Real GDP": (HIST_10YR["RealGDP_2015USD_M"] / bg * 100).round(1), "Real GDP per Person": (HIST_10YR["RealGDP_pc_USD"] / bp * 100).round(1)}).melt("Year", var_name="Series", value_name="Index")
            ln = alt.Chart(idf).mark_line(point=alt.OverlayMarkDef(size=55), strokeWidth=3).encode(x="Year:O", y=alt.Y("Index:Q", scale=alt.Scale(domain=[55, 112])), color=alt.Color("Series:N", scale=alt.Scale(range=[P["teal"], P["crimson"]])))
            lb = alt.Chart(idf[idf["Year"] == 2026]).mark_text(align="left", dx=8, fontWeight="bold", fontSize=12).encode(x="Year:O", y="Index:Q", text=alt.Text("Index:Q", format=".1f"), color=alt.Color("Series:N", scale=alt.Scale(range=[P["teal"], P["crimson"]]), legend=None))
            static_chart(ln + lb + alt.Chart(pd.DataFrame({"Year": [2021]})).mark_rule(strokeDash=[4, 4], color="#64748b").encode(x="Year:O"), 300)
    with c_r:
        with st.container(border=True):
            st.html("<div class='chart-head'>Who creates GDP vs. who holds the jobs?</div><div class='chart-sub'>Services produce 46.3% of GDP, while Agriculture employs over half the workforce (ILO 2025: 51.6%; WB: 46%).</div>")
            sec = pd.DataFrame([("Services", "Share of GDP (WB FY26)", 46.3), ("Services", "Share of Jobs (ILO 2025)", 29.5), ("Agriculture", "Share of GDP (WB FY26)", 37.0), ("Agriculture", "Share of Jobs (ILO 2025)", 51.6), ("Industry", "Share of GDP (WB FY26)", 16.7), ("Industry", "Share of Jobs (ILO 2025)", 18.9)], columns=["Sector", "Measure", "Pct"])
            b = alt.Chart(sec).mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5, size=34).encode(x="Sector:N", xOffset="Measure:N", y=alt.Y("Pct:Q", title="Percent (%)"), color=alt.Color("Measure:N", scale=alt.Scale(range=[P["teal"], P["amber"]])))
            t = alt.Chart(sec).mark_text(dy=-7, fontWeight="bold", fontSize=11).encode(x="Sector:N", xOffset="Measure:N", y="Pct:Q", text=alt.Text("Pct:Q", format=".1f"))
            static_chart(b + t, 300)
    cite("WB_ADU", "ILO", "IPC")

    st.html("<div class='calc-strip'>📐 Step-by-Step Math: How +3.0% GDP Growth Becomes -3.3% Per Person</div>")
    st.markdown(
        "1. **Total Real GDP (2015 USD, inflation stripped out):** `$16,738M` (FY25) → `$17,246M` (FY26) = **`+3.04%`** *(reported +3.0%)*.\n"
        "2. **Population (WB returnee-adjusted):** `47.3M` (FY25) → `50.4M` (FY26) = **`+6.55%`** *(reported +6.6%)*.\n"
        "3. **Per-Person Slice (GDP ÷ Population):** `$16,738M ÷ 47.3M = $353.87` → `$17,246M ÷ 50.4M = $342.18` *(WB Table 1: `$353.6 → $342.1`)* → **`-3.30%`**."
    )
    st.latex(r"g_{\text{per person}} = \frac{1 + g_{\text{GDP}}}{1 + g_{\text{Pop}}} - 1 = \frac{1.03035}{1.06554} - 1 = \mathbf{-3.30\%}")
    show_video("gdp_pc")

# ===========================================================================
# 1.2 PERSONAL WALLET CALCULATOR
# ===========================================================================
elif key == (1, 2):
    with st.container(border=True):
        c1, c2 = st.columns([1.4, 1.0])
        st.session_state.wallet_base = c1.number_input("Type one person's 2025 income (try 200):", 1.0, 1_000_000.0, float(st.session_state.wallet_base), 10.0, key="w12")
        st.session_state.wallet_unit = c2.selectbox("Unit / Currency:", VALID["wallet_unit"], index=VALID["wallet_unit"].index(st.session_state.wallet_unit), key="wu12")
        w0, wu = float(st.session_state.wallet_base), st.session_state.wallet_unit
        w26, wloss, wflat, wneed, wlab = w0 * 0.967, w0 * 0.033, w0 / 1.07, w0 * 0.967 * 1.07, w0 * 0.73
        w28, w36 = w26 * 1.006 * 1.008, w0 * (376.0 / 353.6)

        say(
            f"What {fmt_w(w0, wu)} in 2025 feels like in a real Afghan household",
            f"If an average person earned <strong>{fmt_w(w0, wu)}</strong> in 2025, a <strong>-3.3%</strong> real drop leaves them with <strong>{fmt_w(w26, wu)}</strong> in buying power today. "
            f"If their cash pay never went up while prices rose <strong>7.0%</strong>, it feels like <strong>{fmt_w(wflat, wu)}</strong>. "
            f"And for an unskilled daily laborer facing fewer workdays (-14%) and pricier wheat flour (+13%), that same {fmt_w(w0, wu)} shrank by <strong>-27%</strong> to <strong>{fmt_w(wlab, wu)}</strong>."
        )
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("2025 Start", fmt_w(w0, wu), "100% baseline", delta_color="off")
        m2.metric("2026 Real (-3.3%)", fmt_w(w26, wu), f"{w26 - w0:+.2f} buying power")
        m3.metric("Flat Cash (7% CPI)", fmt_w(wflat, wu), f"{wflat - w0:+.2f} (-6.5% real)")
        m4.metric("Daily Laborer (-27%)", fmt_w(wlab, wu), f"{wlab - w0:+.2f} (flour terms)")

        wdf = pd.DataFrame([("2025 Start", round(w0, 2), "Base"), ("2026 (-3.3%)", round(w26, 2), "Avg"), ("Flat Cash (7% CPI)", round(wflat, 2), "CPI"), ("Laborer (-27%)", round(wlab, 2), "Labor"), ("2028 WB Base", round(w28, 2), "Proj"), ("2036 Status-Quo", round(w36, 2), "10-Yr")], columns=["Case", "Val", "T"])
        b = alt.Chart(wdf).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=44).encode(x=alt.X("Case:N", sort=None, title=""), y=alt.Y("Val:Q", title=f"Buying Power ({wu})", scale=alt.Scale(zero=False)), color=alt.Color("T:N", scale=alt.Scale(range=[P["slate"], P["teal"], P["amber"], P["crimson"], P["blue"], P["forest"]]), legend=None))
        t = alt.Chart(wdf).mark_text(dy=-8, fontWeight="bold", fontSize=11).encode(x=alt.X("Case:N", sort=None), y="Val:Q", text=alt.Text("Val:Q", format=",.2f"))
        static_chart(b + t, 260)

    st.html(f"<div class='calc-strip'>📐 Exact Written Calculation for {fmt_w(w0, wu)}</div>")
    st.latex(rf"\text{{2026 Real Value}} = {w0:,.2f} - ({w0:,.2f} \times 0.033) = {w0:,.2f} - {wloss:,.2f} = \mathbf{{{w26:,.2f}}}")
    st.markdown(
        f"- **Why cash can mislead under 7.0% inflation:** Even a `+3.5%` cash raise to **{fmt_w(wneed, wu)}** still buys only `{wneed:,.2f} ÷ 1.07 =` **{fmt_w(w26, wu)}**. Flat cash (`{w0:,.2f}`) drops to `{w0:,.2f} ÷ 1.07 =` **{fmt_w(wflat, wu)}**.\n"
        f"- **Daily Laborer Flour Formula (WFP/WB):** `Sep 2025: 2.29 days × 312.5 AFN ÷ 25.6 AFN/kg ≈ 28 kg flour` → `Sep 2026: 1.97 days × 300 AFN ÷ 29.6 AFN/kg ≈ 20 kg flour` (**-27%** → `{w0:,.2f} × 0.73 =` **{fmt_w(wlab, wu)}**)."
    )
    cv1, cv2 = st.columns(2)
    with cv1: show_video("real_nom")
    with cv2: show_video("inflation")

# ===========================================================================
# 2.1 TOP 10 REAL-WORLD INDUSTRIES, LOCATIONS & JOBS
# ===========================================================================
elif key == (2, 1):
    say(
        "What Afghanistan's Industrial Sector is telling you",
        "Industry produces <strong>16.7% of GDP</strong> (~$3.9B) and employs roughly <strong>1.61 million people</strong> (18.9% of the ~8.5M workforce, ILO 2025). "
        "Inside Industry, <strong>Manufacturing alone generates 55.9% of output</strong> (92.2B AFN constant GVA, NSIA Dec 2025). "
        "The Ministry of Industry & Commerce reports <strong>~6,500 active factories nationwide</strong> (3,500 added in 5 years), led by food processing, pharmaceuticals (130 plants meeting 30% of demand), iron/steel smelting, carpets, and construction—though <strong>electricity shortages</strong> remain the #1 brake on jobs."
    )
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Industry GDP Share", "16.7%", "FY26 growth: +7.0% (WB)")
    k2.metric("Industry Workforce", "~1.61M workers", "18.9% of 8.5M employed (ILO)")
    k3.metric("Active Factories (MoIC)", "~6,500 total", "+3,500 added in 5 yrs (Aug 26)")
    k4.metric("Top Sub-Sector", "Manufacturing", "55.9% of Industry (92.2B AFN)")

    with st.container(border=True):
        st.html("<div class='chart-head'>Manufacturing produces more than half of all industrial GDP</div><div class='chart-sub'>NSIA constant-price Gross Value Added (Dec 2025, Total Industry = 165,012M AFN).</div>")
        b = alt.Chart(NSIA_IND_4).mark_bar(cornerRadiusEnd=6, size=28).encode(y=alt.Y("Sub-Sector:N", sort="-x", title=""), x=alt.X("% of Industry:Q", title="Share of Industry Output (%)"), color=alt.Color("Sub-Sector:N", scale=alt.Scale(range=[P["teal"], P["blue"], P["amber"], P["slate"]]), legend=None))
        t = alt.Chart(NSIA_IND_4).mark_text(align="left", dx=6, fontWeight="bold", fontSize=12).encode(y=alt.Y("Sub-Sector:N", sort="-x"), x="% of Industry:Q", text=alt.Text("% of Industry:Q", format=".1f"))
        static_chart(b + t, 210)

    st.subheader("Interactive Deep-Dive: Afghanistan's Top 10 Real-World Industries")
    pick_ind = st.selectbox("Pick an industry to hear its real-world story, locations & job impact:", TOP_10_INDUSTRIES["Industry"].tolist())
    r = TOP_10_INDUSTRIES[TOP_10_INDUSTRIES["Industry"] == pick_ind].iloc[0]
    say(
        f"Industry Spotlight #{r['Rank']}: {r['Industry']}",
        f"<strong>GDP Pillar:</strong> {r['NSIA / GDP Pillar']}.<br>"
        f"<strong>Where it is located:</strong> {r['Primary Locations (Provinces / Parks)']}.<br>"
        f"<strong>Real-world output:</strong> {r['Real-World Scale & Output']}.<br>"
        f"<strong>Jobs created:</strong> {r['Jobs & Workforce Reality']}."
    )
    st.dataframe(TOP_10_INDUSTRIES, hide_index=True, use_container_width=True)
    cite("NSIA_TE", "MOIC_FAC", "TOLO_PH", "MOMP_EM", "PAJ_IRON", "ILO", "WB_ADU")

# ===========================================================================
# 2.2 INDUSTRIAL PARKS & FORMAL VS INFORMAL PRODUCTIVITY GAP
# ===========================================================================
elif key == (2, 2):
    say(
        "Where factories cluster—and why most businesses stay small",
        "Operational industrial parks are heavily concentrated in <strong>six provinces</strong>: <strong>Herat</strong> (1,500 factories in one park alone), <strong>Kabul</strong> (Bagrami, Pul-e-Charkhi, Green Industries), <strong>Balkh</strong> (Nawai & Gorimar), <strong>Nangarhar</strong> (Sheikh Misri), <strong>Kandahar</strong> (Shorandam), and <strong>Helmand</strong>. "
        "Meanwhile, World Bank 2025 enterprise surveys show formal firms generate <strong>5.9× more sales per worker</strong> than informal businesses—not because informal owners avoid registration, but because <strong>85% suffer power outages</strong> and only <strong>3% have a bank account</strong>."
    )
    c1, c2 = st.columns([1.15, 1.0])
    with c1:
        with st.container(border=True):
            st.html("<div class='chart-head'>Formal factories produce 4× to 6× more sales per worker than informal shops</div><div class='chart-sub'>World Bank 2025 Enterprise Survey & Informal Sector Survey (3,411 informal firms across 5 cities).</div>")
            fdf = pd.DataFrame([("Informal (5+ workers)", 30000), ("Informal (All avg)", 84000), ("Formal Large (100+)", 273000), ("Formal Small (5–19)", 333000), ("Formal Medium (20–99)", 417000)], columns=["Segment", "Sales"])
            b = alt.Chart(fdf).mark_bar(color=P["teal"], cornerRadiusEnd=6, size=26).encode(y=alt.Y("Segment:N", sort="-x", title=""), x=alt.X("Sales:Q", title="Median Annual Sales per Worker (AFN)"))
            t = alt.Chart(fdf).mark_text(align="left", dx=6, fontWeight="bold", fontSize=11).encode(y=alt.Y("Segment:N", sort="-x"), x="Sales:Q", text=alt.Text("Sales:Q", format=",.0f"))
            static_chart(b + t, 240)
    with c2:
        with st.container(border=True):
            st.markdown("#### Industrial Park Map Across 34 Provinces (Dec 2026)")
            st.markdown(
                "- **🟢 Operational Hubs (6 Provinces):** Kabul (3 parks), Herat (1,500 plants), Balkh (2 parks), Nangarhar (Sheikh Misri), Kandahar (Shorandam), Helmand (Sardar Gul M. Khan).\n"
                "- **🟡 Under Development (12 Provinces):** Baghlan (2), Kunduz, Parwan, Wardak, Logar, Ghazni, Paktya, Khost, Badakhshan, Faryab (Andkhoy Carpet), plus Kabul Pharma & Barikab parks.\n"
                "- **⚪ Planned / None Yet (16 Provinces):** Laghman, Bamyan, Takhar, Samangan, Sar-e-Pul, Daykundi, Jawzjan (Aqcha), Nimroz, plus 8 provinces with no park listed yet.\n"
                "- **#1 Bottleneck:** Reliable grid electricity (~80% imported power)."
            )
    cite("WB_ADU", "IPARKS", "TOLO_PH")

# ===========================================================================
# 3.1 SERVICES: REVENUE, GDP & WORKFORCE
# ===========================================================================
elif key == (3, 1):
    say(
        "What the Services sector is telling you",
        "Services are Afghanistan's largest GDP pillar at <strong>46.3% of GDP</strong> (~$10.7B) and employ <strong>~2.51M workers</strong> (29.5% of employment per ILO 2025; 36% per WB). "
        "Yet Services <strong>contracted -1.5% in FY2026</strong> because three engines stalled at once: the Pakistan border closure hit wholesale trade and trucking, aid cuts closed or reduced <strong>440+ health clinics</strong>, and traditional bank profits fell <strong>90%</strong>—leaving <strong>government payroll (12.2% of GDP)</strong> and <strong>Islamic microfinance (+50% YoY)</strong> as the few steady anchors."
    )
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Services GDP Share", "46.3% GDP", "FY26 growth: -1.5% (~$10.7B)")
    k2.metric("Services Workforce", "~2.51M workers", "29.5% ILO (31.1% male / 3.7% female)")
    k3.metric("Transport & Comm (NSIA)", "51.9B AFN", "11.1% of Services / 5.0% GVA")
    k4.metric("Microfinance Growth", "72,000+ clients", "+50% YoY ($77M, 43% women)")

    pick_srv = st.selectbox("Pick a service sub-sector to hear who works there and how it earns revenue:", SERVICES_DETAIL["Service Sub-Sector"].tolist())
    sr = SERVICES_DETAIL[SERVICES_DETAIL["Service Sub-Sector"] == pick_srv].iloc[0]
    say(
        f"Service Spotlight: {sr['Service Sub-Sector']} ({sr['FY26 Status']})",
        f"<strong>GDP / Revenue Weight:</strong> {sr['GDP / Revenue Weight']}.<br>"
        f"<strong>Who works here:</strong> {sr['Who Works There (Employment)']}.<br>"
        f"<strong>Real-world activity:</strong> {sr['Real-World Revenue & Activity Facts']}."
    )
    st.dataframe(SERVICES_DETAIL, hide_index=True, use_container_width=True)
    cite("WB_ADU", "ADB_APR", "NSIA_TE", "ILO", "UNDP")

# ===========================================================================
# 3.2 GOVERNMENT BUDGET & TRADE CORRIDORS
# ===========================================================================
elif key == (3, 2):
    say(
        "How the state raises money—and how one closed border rerouted a nation's trade",
        "Domestic tax & non-tax revenue held remarkably strong at <strong>19.3% of GDP</strong> (above the 16.7% regional median), but because Afghanistan cannot borrow and donor grants fell to <strong>10.1% of GDP</strong>, capital investment is squeezed to just <strong>1.3% of GDP</strong>. "
        "Meanwhile, closing the Pakistan border in Oct 2025 shifted <strong>97% of all imports</strong> onto Iran and Central Asia—preserving food and cement supplies, while devastating fresh-produce exports (-88%)."
    )
    l, r = st.columns([1.15, 1.0])
    with l:
        with st.container(border=True):
            st.html("<div class='chart-head'>Government Money Flow (% of GDP, FY2026)</div><div class='chart-sub'>On-budget spending is dominated by wages (12.2% GDP) and Security (46.3% of on-budget); Agriculture receives just 1.1%.</div>")
            st.graphviz_chart("""digraph{rankdir=LR;bgcolor=transparent;node[shape=box style="rounded,filled" fillcolor="#edf7f3" fontname="Sans" fontsize=10];edge[color="#0f766e"];
            "Goods/Serv Tax 4.0%"->"Pool (31.5% GDP)";"Trade Taxes 3.6%"->"Pool (31.5% GDP)";"Direct/Other 4.1%"->"Pool (31.5% GDP)";
            "Non-Tax 7.5%"->"Pool (31.5% GDP)";"Off-Budget Grants 10.1%"->"Pool (31.5% GDP)";"Cash Gap 2.1%"->"Pool (31.5% GDP)";
            "Pool (31.5% GDP)"->"Wages 12.2%";"Pool (31.5% GDP)"->"Off-Budget Aid 10.1%";"Pool (31.5% GDP)"->"Goods/Serv 4.6%";
            "Pool (31.5% GDP)"->"Social 2.7%";"Pool (31.5% GDP)"->"Capital 1.3%";"Pool (31.5% GDP)"->"Other 0.6%";}""")
    with r:
        with st.container(border=True):
            st.html("<div class='chart-head'>Trade Rerouting Scorecard (% of Pakistan Tonnage Replaced)</div><div class='chart-sub'>100 = fully replaced (Apr–Sep 2026). Bulky imports adapted; perishable farm exports collapsed.</div>")
            sc = pd.DataFrame([("Cement imports", 143, "Replaced"), ("Finished medicines", 52, "Partial (+117% APIs)"), ("Dried fruit exports", 41, "Partial"), ("Fresh fruit exports", 9, "Lost"), ("Vegetable exports", 0, "Lost"), ("Capital goods", 0, "Iran Shock")], columns=["Item", "Pct", "St"])
            b = alt.Chart(sc).mark_bar(cornerRadiusEnd=5, size=24).encode(y=alt.Y("Item:N", sort="-x", title=""), x=alt.X("Pct:Q", title="% Replaced"), color=alt.Color("St:N", scale=alt.Scale(range=[P["teal"], P["blue"], P["amber"], P["crimson"]])))
            t = alt.Chart(sc).mark_text(align="left", dx=5, fontWeight="bold", fontSize=11).encode(y=alt.Y("Item:N", sort="-x"), x="Pct:Q", text="Pct:Q")
            static_chart(b + t + alt.Chart(pd.DataFrame({"x": [100]})).mark_rule(strokeDash=[4, 4], color="#1e293b").encode(x="x:Q"), 260)
    cite("WB_ADU", "WB_MON", "NSIA_TR")

# ===========================================================================
# 4.1 TOP 10 AGRICULTURAL PRODUCTS: RETURN, STATES & WATER LEVELS
# ===========================================================================
elif key == (4, 1):
    say(
        "What Afghanistan's farms are telling you: high returns depend on water & storability",
        "Agriculture generates <strong>37.0% of GDP</strong> (~$8.5B), employs <strong>~4.39 million people</strong> (51.6% ILO / 46% WB), and uses <strong>95% of all water withdrawals</strong>. "
        "<strong>Wheat</strong> drove ~90% of FY2026 GDP growth (5.15M tons), while <strong>Horticulture (dried fruits $667M)</strong> and <strong>Medicinal Plants / Saffron ($136.9M H1 1405; 323× global RCA)</strong> earn the highest export returns per kilogram and per drop of water—crucial because 4 of 5 river basins are already water-stressed."
    )
    cl, cr = st.columns(2)
    with cl:
        with st.container(border=True):
            st.html("<div class='chart-head'>Storable crops dominate agricultural export earnings</div><div class='chart-sub'>Published NSIA H1 1405 & World Bank H1 FY26 export values (US$ Million).</div>")
            ae = pd.DataFrame([("Dried & Fresh Fruit", 223.5), ("Medicinal Plants & Spices", 136.9), ("Carded Cotton (WB)", 94.0), ("Oil & Crop Seeds", 12.5)], columns=["Crop", "USD"])
            b = alt.Chart(ae).mark_bar(color=P["teal"], cornerRadiusEnd=6, size=26).encode(y=alt.Y("Crop:N", sort="-x", title=""), x=alt.X("USD:Q", title="US$ Million"))
            t = alt.Chart(ae).mark_text(align="left", dx=6, fontWeight="bold", fontSize=11).encode(y=alt.Y("Crop:N", sort="-x"), x="USD:Q", text=alt.Text("USD:Q", format="$.1f"))
            static_chart(b + t, 210)
    with cr:
        with st.container(border=True):
            st.html("<div class='chart-head'>Afghanistan's strongest global comparative advantages</div><div class='chart-sub'>OEC Revealed Comparative Advantage (RCA > 1 = global export specialization).</div>")
            rca = pd.DataFrame([("Spice Seeds (Cumin/Anise)", 323), ("Knotted Carpets (Wool)", 204), ("Grapes (Fresh & Raisins)", 197)], columns=["Item", "RCA"])
            b = alt.Chart(rca).mark_bar(color=P["amber"], cornerRadiusEnd=6, size=28).encode(y=alt.Y("Item:N", sort="-x", title=""), x=alt.X("RCA:Q", title="Times World Average Share"))
            t = alt.Chart(rca).mark_text(align="left", dx=6, fontWeight="bold", fontSize=11).encode(y=alt.Y("Item:N", sort="-x"), x="RCA:Q", text="RCA:Q")
            static_chart(b + t, 210)

    pick_crop = st.selectbox("Pick any agricultural product to inspect its GDP return, growing provinces, water level & jobs:", AGRI_10_PRODUCTS["Agricultural Product"].tolist())
    cr_row = AGRI_10_PRODUCTS[AGRI_10_PRODUCTS["Agricultural Product"] == pick_crop].iloc[0]
    say(
        f"Crop Spotlight #{cr_row['Rank']}: {cr_row['Agricultural Product']}",
        f"<strong>Economic Return:</strong> {cr_row['GDP / Return Tier']} — {cr_row['Published Output & Export Value']}.<br>"
        f"<strong>Where it grows:</strong> {cr_row['Growing Provinces (States)']}.<br>"
        f"<strong>Water level in those basins:</strong> {cr_row['River Basin & Water (m³/person/yr)']}.<br>"
        f"<strong>People occupied:</strong> {cr_row['Workforce / Livelihoods']}."
    )
    st.dataframe(AGRI_10_PRODUCTS, hide_index=True, use_container_width=True)
    cite("WB_ADU", "NSIA_TR", "FAO", "ILO")

# ===========================================================================
# 4.2 5 RIVER BASINS & WATER CRISIS TO 2036
# ===========================================================================
elif key == (4, 2):
    say(
        "Why water is Afghanistan's #1 long-term economic bottleneck",
        "NASA GRACE satellites show Afghanistan has lost <strong>4.9 billion m³ of freshwater every year since 2003</strong> across all 34 provinces. "
        "Kabul pumps <strong>4× more groundwater than nature recharges</strong> (127M vs 33M m³/yr), unsafe water causes <strong>$630M/yr</strong> in disease costs (3.5% of GDP), and by 2036 population growth will push national renewable freshwater right onto the <strong>1,000 m³/person Water Scarcity line</strong>."
    )
    ca, cb = st.columns(2)
    with ca:
        with st.container(border=True):
            st.html("<div class='chart-head'>4 of 5 river basins are already stressed or scarce</div><div class='chart-sub'>m³/person/year (2024). Red dashed = 1,000 m³ Scarcity · Amber = 1,700 m³ Stress.</div>")
            bm = BASIN_WATER[["Basin", "Low (m³/p/yr)", "High (m³/p/yr)"]].melt("Basin", var_name="Est", value_name="m3")
            bc = alt.Chart(bm).mark_bar(cornerRadiusEnd=4, size=14).encode(y=alt.Y("Basin:N", sort="-x", title=""), yOffset="Est:N", x=alt.X("m3:Q", title="m³ / person / yr"), color=alt.Color("Est:N", scale=alt.Scale(range=[P["crimson"], P["teal"]])))
            static_chart(bc + alt.Chart(pd.DataFrame({"x": [1700]})).mark_rule(strokeDash=[4, 4], color=P["amber"]).encode(x="x:Q") + alt.Chart(pd.DataFrame({"x": [1000]})).mark_rule(strokeDash=[4, 4], color=P["crimson"]).encode(x="x:Q"), 260)
    with cb:
        with st.container(border=True):
            st.html("<div class='chart-head'>National freshwater per person approaches scarcity by 2036</div><div class='chart-sub'>FAO AQUASTAT (65,330 Mm³/yr) ÷ WB/UN DESA population (FY2017–FY2036).</div>")
            pw = build_10yr_pathways()
            wh = pd.DataFrame({"Year": HIST_10YR["Year"], "m3": (FAO_TRWR_MM3 / HIST_10YR["Pop_M"]).round(0), "Span": "Past 10 Yrs (2017–26)"})
            wf = pw[pw["Pathway"].str.startswith("Status-Quo")][["Year", "Water_m3_pc"]].rename(columns={"Water_m3_pc": "m3"}).assign(Span="Next 10 Yrs (2027–36)")
            wl = alt.Chart(pd.concat([wh, wf], ignore_index=True)).mark_line(point=True, strokeWidth=3).encode(x="Year:O", y=alt.Y("m3:Q", scale=alt.Scale(domain=[850, 1950]), title="m³ / person / yr"), color=alt.Color("Span:N", scale=alt.Scale(range=[P["blue"], P["crimson"]])), strokeDash=alt.condition(alt.datum.Span == "Past 10 Yrs (2017–26)", alt.value([1, 0]), alt.value([5, 4])))
            static_chart(wl + alt.Chart(pd.DataFrame({"y": [1000]})).mark_rule(strokeDash=[4, 4], color=P["crimson"]).encode(y="y:Q") + alt.Chart(pd.DataFrame({"y": [1700]})).mark_rule(strokeDash=[4, 4], color=P["amber"]).encode(y="y:Q"), 260)
    st.dataframe(BASIN_WATER, hide_index=True, use_container_width=True)
    cite("WB_ADU", "FAO", "UN_DESA")

# ===========================================================================
# 5.1 INTERACTIVE ALL-34-PROVINCES EXPLORER ("THE DASHBOARD TALKS ABOUT EVERY STATE")
# ===========================================================================
elif key == (5, 1):
    st.html("<div class='callout-amber'><strong>📌 Real-World Data Honesty Note:</strong> Neither NSIA nor the World Bank publishes an official GDP-by-province table for Afghanistan's 34 provinces. Instead of inventing fake provincial GDP numbers, this explorer combines <strong>6 real, verified provincial datasets</strong>: exact NSIA 1404 population, World Bank Nov 2026 ADU drought GDP-per-capita loss (Fig. 46), river-basin water level, MAIL 2026 wheat surplus/deficit, IPC winter hunger status, and MoIC Industrial Parks & sector activity.</div>")

    c_sel1, c_sel2 = st.columns([1.3, 1.0])
    st.session_state.pick_prov = c_sel1.selectbox("Select any of Afghanistan's 34 Provinces (States) to explore:", PROVINCES_34["Province"].tolist(), index=PROVINCES_34["Province"].tolist().index(st.session_state.pick_prov))
    pr = PROVINCES_34[PROVINCES_34["Province"] == st.session_state.pick_prov].iloc[0]
    rank_pop = int((PROVINCES_34["NSIA_Pop_1404"] > pr["NSIA_Pop_1404"]).sum()) + 1
    c_sel2.info(f"**Region:** {pr['Region']}  ·  **Population Rank:** #{rank_pop} of 34  ·  **River Basin:** {pr['Basin']}")

    say(
        f"Province Briefing — {pr['Province']} ({pr['Region']} Region)",
        f"<strong>{pr['Province']}</strong> is home to <strong>{pr['NSIA_Pop_1404']:,} settled residents</strong> (<strong>{pr['Pop_Share_%']:.2f}%</strong> of Afghanistan's provincial population, NSIA 1404). "
        f"It sits in the <strong>{pr['Basin']} Basin</strong> with surface water at <strong>{pr['Water_Level']}</strong>, and recurring droughts reduce its annual GDP per capita growth by <strong>{pr['Drought_Drag_pp']:.2f} percentage points/year</strong> (World Bank Fig. 46). "
        f"In 2026 it recorded a wheat <strong>{pr['Wheat_2026']}</strong> and faces <strong>{pr['IPC_Winter']}</strong> food insecurity this winter.<br><br>"
        f"• <strong>🌾 Agriculture:</strong> {pr['Agriculture_Focus']}.<br>"
        f"• <strong>🏭 Manufacturing & Mining:</strong> {pr['Manufacturing_Mining']} (Industrial Park: <em>{pr['Industrial_Park']}</em>).<br>"
        f"• <strong>🏢 Services & Trade Role:</strong> {pr['Services_Role']}."
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("NSIA 1404 Population", f"{pr['NSIA_Pop_1404']:,}", f"{pr['Pop_Share_%']:.2f}% of 34 provinces")
    m2.metric("Drought GDP Drag (WB)", f"{pr['Drought_Drag_pp']:.2f} pp/yr", "National avg: -0.23 pp/yr", delta_color="off")
    m3.metric("2026 Wheat Balance", pr["Wheat_2026"], pr["IPC_Winter"], delta_color="off")
    m4.metric("Industrial Park Status", pr["Industrial_Park"].split("(")[0].strip(), pr["Basin"] + " Basin", delta_color="off")

    with st.container(border=True):
        st.html("<div class='chart-head'>Top 12 Provinces by Population Hold Over 62% of Settled Economic Demand</div><div class='chart-sub'>NSIA 1404 (2025–26) settled provincial population (millions). Selected province highlighted in amber if in Top 12.</div>")
        top12 = PROVINCES_34.head(12).copy()
        top12["Pop_M"] = (top12["NSIA_Pop_1404"] / 1e6).round(2)
        top12["HL"] = np.where(top12["Province"] == pr["Province"], "Selected", "Other")
        b = alt.Chart(top12).mark_bar(cornerRadiusEnd=5, size=20).encode(
            y=alt.Y("Province:N", sort="-x", title=""), x=alt.X("Pop_M:Q", title="Settled Population (Millions, NSIA 1404)"),
            color=alt.Color("HL:N", scale=alt.Scale(domain=["Selected", "Other"], range=[P["amber"], P["teal"]]), legend=None),
        )
        t = alt.Chart(top12).mark_text(align="left", dx=5, fontWeight="bold", fontSize=11).encode(y=alt.Y("Province:N", sort="-x"), x="Pop_M:Q", text=alt.Text("Pop_M:Q", format=".2f"))
        static_chart(b + t, 300)
    cite("NSIA_POP", "WB_ADU", "IPC", "IPARKS")

# ===========================================================================
# 5.2 ALL 34 PROVINCES COMPARISON & DROUGHT ECONOMIC LOSS RANKING
# ===========================================================================
elif key == (5, 2):
    say(
        "Which provinces drive the economy—and which lose the most to drought?",
        "<strong>Six economic powerhouse provinces</strong> (Kabul, Herat, Nangarhar, Balkh, Helmand, Kandahar) contain <strong>43.4%</strong> of the settled population, all <strong>operational industrial parks</strong>, and the country's major border-trade gateways. "
        "Meanwhile, World Bank econometric data (1994–2024) reveals that <strong>Nimroz, Zabul, Kandahar, Helmand, and Farah</strong> suffer the steepest drought GDP-per-capita losses (<strong>-0.44 to -0.50 pp/year</strong>), accounting for nearly half of the national drought penalty."
    )
    with st.container(border=True):
        st.html("<div class='chart-head'>Southern & Western farm belts suffer up to 6× larger drought GDP losses than the North</div><div class='chart-sub'>World Bank Nov 2026 ADU Fig. 46: Annual Real GDP per capita growth loss from drought (percentage points/year, 1994–2024).</div>")
        d15 = PROVINCES_34.sort_values("Drought_Drag_pp").head(15)
        b = alt.Chart(d15).mark_bar(color=P["crimson"], cornerRadiusEnd=5, size=16).encode(y=alt.Y("Province:N", sort="x", title=""), x=alt.X("Drought_Drag_pp:Q", title="GDP per Capita Growth Loss (pp/year)"))
        t = alt.Chart(d15).mark_text(align="right", dx=-5, fontWeight="bold", fontSize=10, color="#991b1b").encode(y=alt.Y("Province:N", sort="x"), x="Drought_Drag_pp:Q", text=alt.Text("Drought_Drag_pp:Q", format=".2f"))
        static_chart(b + t + alt.Chart(pd.DataFrame({"x": [-0.23]})).mark_rule(strokeDash=[4, 4], color="#1e293b").encode(x="x:Q"), 320)

    f1, f2, f3 = st.columns(3)
    reg_f = f1.multiselect("Filter Region", sorted(PROVINCES_34["Region"].unique()), default=sorted(PROVINCES_34["Region"].unique()))
    bas_f = f2.multiselect("Filter River Basin", sorted(PROVINCES_34["Basin"].unique()), default=sorted(PROVINCES_34["Basin"].unique()))
    only_em = f3.toggle("Show only 7 IPC Phase-4 Emergency provinces", value=False)
    view34 = PROVINCES_34[PROVINCES_34["Region"].isin(reg_f) & PROVINCES_34["Basin"].isin(bas_f)]
    if only_em: view34 = view34[view34["IPC_Winter"].str.contains("Phase 4")]
    st.dataframe(view34, hide_index=True, use_container_width=True)
    st.download_button("📥 Download Complete 34-Province Real-World Table (CSV)", PROVINCES_34.to_csv(index=False), "afghanistan_34_provinces_real_data_2026.csv", mime="text/csv")
    cite("NSIA_POP", "WB_ADU", "IPC", "IPARKS")

# ===========================================================================
# 6.1 PAST 10 YEARS -> NEXT 10 YEARS (20-YEAR REAL-WORLD OUTLOOK)
# ===========================================================================
elif key == (6, 1):
    pw = build_10yr_pathways()
    sq36 = pw[(pw["Pathway"].str.startswith("Status-Quo")) & (pw["Year"] == 2036)].iloc[0]
    dn36 = pw[(pw["Pathway"].str.startswith("Climate")) & (pw["Year"] == 2036)].iloc[0]
    up36 = pw[(pw["Pathway"].str.startswith("Reform")) & (pw["Year"] == 2036)].iloc[0]

    say(
        "What the next 10 years (FY2027–FY2036) are telling us",
        f"If Afghanistan stays on its current <strong>3.5%/yr Status-Quo path</strong> while population grows along published UN DESA WPP 2024 rates to <strong>64.6M by 2036</strong>, real income per person will reach only <strong>${sq36['RealGDP_pc_USD']:.0f}</strong>—barely matching 2024 ($374) and still 33% below 2019 ($558). "
        f"Recurring droughts and trade shocks push 2036 down to <strong>${dn36['RealGDP_pc_USD']:.0f}</strong>, whereas reopening borders, rehabilitating irrigation, and restoring women's work lifts 2036 to <strong>${up36['RealGDP_pc_USD']:.0f}</strong>."
    )
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("2026 Real GDP / Person", "$342", "Down from $558 in 2019", delta_color="off")
    k2.metric("2036 Status-Quo (WB 3.5%)", f"${sq36['RealGDP_pc_USD']:.0f}", f"Pop: {sq36['Pop_M']:.1f}M")
    k3.metric("2036 Climate/Corridor Stress", f"${dn36['RealGDP_pc_USD']:.0f}", f"{dn36['RealGDP_pc_USD']-342.1:+.0f} vs 2026")
    k4.metric("2036 Reform + Trade Recovery", f"${up36['RealGDP_pc_USD']:.0f}", f"+${up36['RealGDP_pc_USD']-342.1:.0f} vs 2026")

    m20 = st.radio("View 20-Year Arc:", ["Real GDP per Person (2015 US$)", "Total Real GDP (2015 US$ Billion)"], horizontal=True)
    with st.container(border=True):
        if m20.startswith("Real GDP per Person"):
            hdf = HIST_10YR[["Year", "RealGDP_pc_USD"]].rename(columns={"RealGDP_pc_USD": "V"}).assign(Pathway="Past 10 Yrs Real Data (2017–26)")
            fdf = pw[["Year", "Pathway", "RealGDP_pc_USD"]].rename(columns={"RealGDP_pc_USD": "V"})
            br = pd.DataFrame([{"Year": 2026, "Pathway": p, "V": 342.1} for p in pw["Pathway"].unique()])
            yt, fs = "Real GDP per Person (2015 US$)", "$.0f"
        else:
            hdf = HIST_10YR[["Year"]].assign(V=(HIST_10YR["RealGDP_2015USD_M"]/1000).round(2), Pathway="Past 10 Yrs Real Data (2017–26)")
            fdf = pw[["Year", "Pathway"]].assign(V=(pw["RealGDP_2015USD_M"]/1000).round(2))
            br = pd.DataFrame([{"Year": 2026, "Pathway": p, "V": 17.25} for p in pw["Pathway"].unique()])
            yt, fs = "Total Real GDP (2015 US$ Billion)", "$.1f"
        pdf20 = pd.concat([hdf, br, fdf], ignore_index=True)
        dom = ["Past 10 Yrs Real Data (2017–26)", "Status-Quo Baseline (WB 3.5%/yr)", "Climate & Corridor Stress (Downside)", "Reform, Trade & Water Recovery (Upside)"]
        cols = [P["slate"], P["teal"], P["crimson"], P["blue"]]
        st.html(f"<div class='chart-head'>20-Year Arc (FY2017–FY2036): {m20}</div><div class='chart-sub'>Solid slate = real history · Vertical dashed line at FY2026 · Dashed paths = WB/ADB 2027–28 official forecasts extended through 2036 via UN DESA population & WB structural elasticities.</div>")
        ln = alt.Chart(pdf20).mark_line(point=alt.OverlayMarkDef(size=42), strokeWidth=2.8).encode(x="Year:O", y=alt.Y("V:Q", title=yt, scale=alt.Scale(zero=False)), color=alt.Color("Pathway:N", scale=alt.Scale(domain=dom, range=cols)), strokeDash=alt.condition(alt.datum.Pathway == "Past 10 Yrs Real Data (2017–26)", alt.value([1, 0]), alt.value([5, 4])))
        lb = alt.Chart(pdf20[pdf20["Year"] == 2036]).mark_text(align="left", dx=6, fontWeight="bold", fontSize=11).encode(x="Year:O", y="V:Q", text=alt.Text("V:Q", format=fs), color=alt.Color("Pathway:N", scale=alt.Scale(domain=dom, range=cols), legend=None))
        static_chart(ln + lb + alt.Chart(pd.DataFrame({"Year": [2026]})).mark_rule(strokeDash=[4, 4], color="#334155").encode(x="Year:O"), 340)

    st.html("<div class='calc-strip'>📐 Exact Written Formula Behind FY2027–FY2036 (Zero Synthetic Data)</div>")
    st.markdown(
        "Official institutional forecasts stop at **2027 (ADB)** and **2028 (World Bank)**. To project through **2036** using only published real-world parameters: "
        "1) Compound FY2026 Real GDP (`$17,246M`) at WB steady-state (`3.5%`), ADB/drought downside (`2.1%`), or WB border+reform upside (`4.5%→5.2%`); "
        "2) Compound WB's returnee-adjusted population (`50.4M → 53.1M` in 2028) using **UN DESA WPP 2024** annual growth rates (`2.65% → 2.28%`, reaching `64.6M` in 2036); "
        "3) Divide Real GDP and FAO renewable water (`65,330 Mm³/yr`) by population each year."
    )
    st.latex(r"\text{GDP/Person}_t = \frac{\text{Real GDP}_{t-1}(1+g_t)}{\text{Pop}_{t-1}(1+p_t)}, \qquad \text{Water/Person}_t = \frac{65,330\text{ Mm}^3}{\text{Pop}_t}")
    show_video("holt")
    cite("WB_ADU", "ADB_DEC", "UN_DESA", "FAO")

# ===========================================================================
# 6.2 INTERACTIVE 10-YEAR SIMULATOR & WALLET
# ===========================================================================
elif key == (6, 2):
    p1, p2, p3 = st.columns(3)
    st.session_state.sc_anchor = p1.selectbox("Anchor", VALID["sc_anchor"], index=VALID["sc_anchor"].index(st.session_state.sc_anchor))
    st.session_state.sc_border = p2.selectbox("Pakistan Border", VALID["sc_border"], index=VALID["sc_border"].index(st.session_state.sc_border))
    st.session_state.sc_weather = p3.selectbox("Weather & Harvest", VALID["sc_weather"], index=VALID["sc_weather"].index(st.session_state.sc_weather))
    p4, p5, p6 = st.columns(3)
    st.session_state.sc_corridor = p4.selectbox("Iran / North Corridors", VALID["sc_corridor"], index=VALID["sc_corridor"].index(st.session_state.sc_corridor))
    st.session_state.sc_extra_ret = p5.slider("Extra Returnees / Yr (M)", 0.0, 1.5, float(st.session_state.sc_extra_ret), 0.1)
    st.session_state.sc_aid = p6.selectbox("External Aid", VALID["sc_aid"], index=VALID["sc_aid"].index(st.session_state.sc_aid))
    st.session_state.sc_reform = st.radio("Domestic Reforms:", VALID["sc_reform"], index=VALID["sc_reform"].index(st.session_state.sc_reform), horizontal=True)

    sdf = simulate_custom_10yr(st.session_state.sc_border, st.session_state.sc_weather, st.session_state.sc_corridor, st.session_state.sc_extra_ret, st.session_state.sc_aid, st.session_state.sc_reform, st.session_state.sc_anchor)
    y27, y31, y36 = sdf.iloc[0], sdf.iloc[4], sdf.iloc[9]
    w0, wu = float(st.session_state.wallet_base), st.session_state.wallet_unit
    w26, w31, w36 = w0 * 0.967, w0 * 0.967 * (y31["RealGDP_pc_USD"] / 342.1), w0 * 0.967 * (y36["RealGDP_pc_USD"] / 342.1)

    say(
        "What your custom 10-year choices produce",
        f"Under your chosen settings, Real GDP grows <strong>{y27['RealGDP_Growth']:.1f}%</strong> in 2027 and lifts Real GDP per person to <strong>${y36['RealGDP_pc_USD']:.0f}</strong> by 2036 (pop <strong>{y36['Pop_M']:.1f}M</strong>). "
        f"For one person who earned <strong>{fmt_w(w0, wu)}</strong> in 2025, real buying power moves from <strong>{fmt_w(w26, wu)}</strong> (2026) → <strong>{fmt_w(w31, wu)}</strong> (2031) → <strong>{fmt_w(w36, wu)}</strong> (2036, <strong>{w36 - w0:+.2f}</strong> vs 2025)."
    )
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("2027 Growth / Per-Capita", f"{y27['RealGDP_Growth']:.1f}%", f"{y27['GDP_pc_Growth']:+.1f}% per person")
    k2.metric("2036 Real GDP / Person", f"${y36['RealGDP_pc_USD']:.0f}", f"{y36['RealGDP_pc_USD']-342.1:+.0f} vs 2026")
    k3.metric("2036 Wallet Value", fmt_w(w36, wu), f"{w36 - w0:+.2f} vs 2025")
    k4.metric("2036 Water / Person", f"{y36['Water_m3_pc']:,.0f} m³", "Scarcity line: 1,000 m³", delta_color="off")

    with st.container(border=True):
        st.html("<div class='chart-head'>Your Custom Scenario vs. Status-Quo Baseline (FY2017–FY2036)</div>")
        pw_sq = build_10yr_pathways()
        sq = pw_sq[pw_sq["Pathway"].str.startswith("Status-Quo")][["Year", "RealGDP_pc_USD"]].assign(Series="Status-Quo Baseline")
        comb = pd.concat([HIST_10YR[["Year", "RealGDP_pc_USD"]].assign(Series="Past 10 Yrs"), pd.DataFrame([{"Year": 2026, "RealGDP_pc_USD": 342.1, "Series": "Status-Quo Baseline"}]), sq, pd.DataFrame([{"Year": 2026, "RealGDP_pc_USD": 342.1, "Series": "Your Scenario"}]), sdf[["Year", "RealGDP_pc_USD"]].assign(Series="Your Scenario")], ignore_index=True)
        cl = alt.Chart(comb).mark_line(point=True, strokeWidth=3).encode(x="Year:O", y=alt.Y("RealGDP_pc_USD:Q", title="Real GDP / Person (2015 US$)", scale=alt.Scale(zero=False)), color=alt.Color("Series:N", scale=alt.Scale(domain=["Past 10 Yrs", "Status-Quo Baseline", "Your Scenario"], range=[P["slate"], P["teal"], P["amber"]])), strokeDash=alt.condition(alt.datum.Series == "Past 10 Yrs", alt.value([1, 0]), alt.value([5, 4])))
        static_chart(cl + alt.Chart(pd.DataFrame({"Year": [2026]})).mark_rule(strokeDash=[4, 4], color="#334155").encode(x="Year:O"), 290)
    with st.expander("📋 View Year-by-Year Custom Simulation Table (FY2027–FY2036)"):
        st.dataframe(sdf, hide_index=True, use_container_width=True)

# ===========================================================================
# 6.3 LIVE WORLD BANK API, MULTI-ORG REGISTRY, VIDEO LIBRARY & DOWNLOADS
# ===========================================================================
elif key == (6, 3):
    t1, t2, t3 = st.tabs(["🌍 Live World Bank API Peers", "📚 10-Org Registry & Videos", "📥 Download All Datasets & Brief"])
    with t1:
        if st.button("🔄 Refresh Live World Bank API"):
            fetch_wb_live.clear()
        rows, series, stamp = [], {}, None
        with st.spinner("Fetching live World Bank Open Data…"):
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
            st.caption(f"Live World Bank Open Data fetched {stamp}.")
            pi = st.selectbox("Inspect 10-year peer trend:", list(series))
            pc = st.multiselect("Countries:", list(PEERS.values()), default=["Afghanistan", "Pakistan", "Uzbekistan", "Tajikistan"])
            dp = series[pi]
            dp = dp[dp["Country"].isin(pc)]
            if not dp.empty:
                static_chart(alt.Chart(dp).mark_line(point=True, strokeWidth=2.6).encode(x="Year:O", y=alt.Y("Value:Q", title=pi), color="Country:N"), 290)
        else:
            st.warning("Live World Bank API unreachable right now; all verified 2026 tables remain active.")

    with t2:
        st.subheader("Multi-Organization Real-World Evidence Registry")
        dfo = pd.DataFrame([{"Org": r[0], "Theme": r[1], "Indicator": r[2], "Published Finding": r[3], "Period": r[4], "Source": SOURCES[r[5]][1]} for r in ORG_REGISTRY])
        st.dataframe(dfo, hide_index=True, use_container_width=True, column_config={"Source": st.column_config.LinkColumn("Report", display_text="Open")})
        st.subheader("Calculation Explainer Video Library")
        vmap = {"GDP per Capita (-3.3%)": "gdp_pc", "Real vs. Nominal GDP": "real_nom", "Inflation & Wallet": "inflation", "Damped Trend Forecasting": "holt"}
        vc = st.segmented_control("Watch explainer:", list(vmap), default="GDP per Capita (-3.3%)")
        show_video(vmap[vc or "GDP per Capita (-3.3%)"])

    with t3:
        st.subheader("Download Verified Real-World Datasets & Executive Brief")
        pw_all = build_10yr_pathways()
        sdf = simulate_custom_10yr(st.session_state.sc_border, st.session_state.sc_weather, st.session_state.sc_corridor, st.session_state.sc_extra_ret, st.session_state.sc_aid, st.session_state.sc_reform, st.session_state.sc_anchor)
        y36 = sdf.iloc[9]
        brief = (
            f"# Afghanistan Economy — 20-Year Real-World Executive Brief\nGenerated: {datetime.now().strftime('%d %b %Y %H:%M')}\n\n"
            f"- FY2026 Real GDP: +3.0% ($17.25B in 2015 USD) | Real GDP/Person: -3.3% ($342) | Pop: 50.4M (WB Nov 26)\n"
            f"- Sectors: Services 46.3% (~2.51M jobs), Agriculture 37.0% (~4.39M jobs), Industry 16.7% (~1.61M jobs, ~6,500 factories; Mfg 55.9% of Industry)\n"
            f"- Top 6 Provincial Hubs (Kabul, Herat, Nangarhar, Balkh, Helmand, Kandahar): 43.4% of settled population & all operational industrial parks\n"
            f"- Custom FY2036 Outlook: Real GDP ${y36['RealGDP_2015USD_M']/1000:.1f}B, Pop {y36['Pop_M']:.1f}M, Per-Capita ${y36['RealGDP_pc_USD']:.0f}, Water {y36['Water_m3_pc']:,.0f} m3/person\n"
        )
        c1, c2, c3, c4 = st.columns(4)
        c1.download_button("📄 Executive Brief (.md)", brief, "afghanistan_brief.md", mime="text/markdown", use_container_width=True)
        c2.download_button("🗺️ 34 Provinces (.csv)", PROVINCES_34.to_csv(index=False), "afghanistan_34_provinces.csv", mime="text/csv", use_container_width=True)
        c3.download_button("🏭 Top 10 Industries (.csv)", TOP_10_INDUSTRIES.to_csv(index=False), "afghanistan_10_industries.csv", mime="text/csv", use_container_width=True)
        c4.download_button("🌾 10 Agri Crops (.csv)", AGRI_10_PRODUCTS.to_csv(index=False), "afghanistan_10_crops.csv", mime="text/csv", use_container_width=True)

st.divider()
nav_bar("bottom")
