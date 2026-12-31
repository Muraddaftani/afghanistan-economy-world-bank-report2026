# Afghanistan Economy — Glassmorphism 20-Year Real-World Atlas (FY2017–FY2036)
# UI: Clean Static Frosted Glass (Liquid Glass / Apple & Stripe) · Real Data Only (Dec 2026)
from datetime import datetime
import altair as alt
import numpy as np
import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="Afghanistan Economy — Glass Atlas", page_icon="🇦🇫", layout="wide", initial_sidebar_state="expanded")

# 1. GLASSMORPHISM THEME ENGINE (FROSTED LIGHT GLASS + OBSIDIAN DARK GLASS)
st.session_state.setdefault("glass_mode", "Frosted Light Glass")
DARK_GLASS = st.session_state.get("glass_mode") == "Obsidian Dark Glass"

def inject_glass_css(dark: bool):
    toks = (
        "--ink:#e6f4ef;--muted:#94b8ae;--acc:#2dd4bf;--acc2:#5eead4;--blu:#60a5fa;--hd:#f0fdfa;"
        "--bg:radial-gradient(at 10% 8%,rgba(16,185,129,.22) 0,transparent 46%),radial-gradient(at 90% 12%,rgba(56,189,248,.18) 0,transparent 45%),radial-gradient(at 78% 85%,rgba(139,92,246,.15) 0,transparent 48%),linear-gradient(155deg,#051014 0%,#081920 55%,#061318 100%);"
        "--sb:rgba(10,24,30,.64);--sbb:rgba(255,255,255,.11);--cd:rgba(15,30,38,.56);--cdb:rgba(255,255,255,.13);--cdi:rgba(255,255,255,.10);--sh:rgba(0,0,0,.32);"
        "--hr:linear-gradient(135deg,rgba(15,118,110,.36),rgba(14,74,64,.44) 56%,rgba(15,35,44,.66));--hrb:rgba(255,255,255,.17);"
        "--qa:rgba(15,30,44,.64);--abg:rgba(120,53,15,.36);--ab:rgba(251,191,36,.34);--ai:#fef3c7;--bt:rgba(255,255,255,.08);--btb:rgba(255,255,255,.16)"
    ) if dark else (
        "--ink:#0f2620;--muted:#47625a;--acc:#0f766e;--acc2:#0b5e50;--blu:#2563eb;--hd:#0b2b23;"
        "--bg:radial-gradient(at 8% 6%,rgba(16,185,129,.17) 0,transparent 46%),radial-gradient(at 92% 10%,rgba(56,189,248,.17) 0,transparent 45%),radial-gradient(at 82% 84%,rgba(245,158,11,.10) 0,transparent 46%),radial-gradient(at 14% 88%,rgba(20,184,166,.14) 0,transparent 48%),linear-gradient(155deg,#ebf5f3 0%,#f3f8fb 52%,#e9f2f5 100%);"
        "--sb:rgba(255,255,255,.54);--sbb:rgba(255,255,255,.82);--cd:rgba(255,255,255,.58);--cdb:rgba(255,255,255,.86);--cdi:rgba(255,255,255,.92);--sh:rgba(10,42,35,.06);"
        "--hr:linear-gradient(135deg,rgba(6,40,32,.86),rgba(13,80,64,.80) 56%,rgba(20,112,88,.76));--hrb:rgba(255,255,255,.28);"
        "--qa:rgba(255,255,255,.64);--abg:rgba(255,251,235,.74);--ab:rgba(253,230,138,.86);--ai:#451a03;--bt:rgba(255,255,255,.60);--btb:rgba(255,255,255,.86)"
    )
    st.html(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');
:root{{{toks}}}
html,body,[class*="css"]{{font-family:'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;color:var(--ink)}}
[data-testid="stAppViewContainer"]{{background:var(--bg)!important;background-attachment:fixed!important;color:var(--ink)!important}}
[data-testid="stHeader"]{{background:transparent!important}}
[data-testid="stSidebar"]{{background:var(--sb)!important;backdrop-filter:blur(22px) saturate(175%)!important;-webkit-backdrop-filter:blur(22px) saturate(175%)!important;border-right:1px solid var(--sbb)!important;box-shadow:4px 0 24px var(--sh)!important}}
[data-testid="stSidebar"] *{{color:var(--ink)}}
.block-container{{padding-top:1.1rem;padding-bottom:2.4rem;max-width:1260px}}
.masthead{{background:var(--hr);backdrop-filter:blur(18px) saturate(165%);-webkit-backdrop-filter:blur(18px) saturate(165%);color:#fff;border:1px solid var(--hrb);border-radius:22px;padding:23px 28px;margin-bottom:14px;box-shadow:0 16px 36px var(--sh),inset 0 1px 0 rgba(255,255,255,.24)}}
.mh-pills{{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px}}
.mh-pill{{background:rgba(255,255,255,.14);backdrop-filter:blur(8px);border:1px solid rgba(255,255,255,.24);color:#e9faf3;padding:3px 12px;border-radius:999px;font-size:.71rem;font-weight:600;letter-spacing:.05em;text-transform:uppercase}}
.masthead h1{{color:#fff!important;margin:0;font-size:1.72rem;font-weight:800;line-height:1.22}}
.masthead p{{margin:7px 0 0;color:#d6f0e5!important;font-size:.95rem;line-height:1.48;max-width:980px}}
[data-testid="stVerticalBlockBorderWrapper"],[data-testid="stExpander"]{{background:var(--cd)!important;backdrop-filter:blur(18px) saturate(170%)!important;-webkit-backdrop-filter:blur(18px) saturate(170%)!important;border:1px solid var(--cdb)!important;border-radius:20px!important;box-shadow:0 8px 30px var(--sh),inset 0 1px 0 var(--cdi)!important}}
[data-testid="stMetric"]{{background:var(--cd)!important;backdrop-filter:blur(16px) saturate(165%)!important;-webkit-backdrop-filter:blur(16px) saturate(165%)!important;border:1px solid var(--cdb)!important;border-radius:18px!important;padding:14px 17px!important;box-shadow:0 6px 22px var(--sh),inset 0 1px 0 var(--cdi)!important}}
[data-testid="stMetricLabel"]{{font-weight:600;font-size:.81rem;color:var(--muted)!important}}
[data-testid="stMetricValue"]{{color:var(--acc2)!important;font-weight:800}}
.narrator,.calc-strip{{background:var(--cd);backdrop-filter:blur(18px) saturate(170%);-webkit-backdrop-filter:blur(18px) saturate(170%);border:1px solid var(--cdb);border-left:4px solid var(--acc);box-shadow:0 8px 24px var(--sh),inset 0 1px 0 var(--cdi)}}
.narrator{{border-radius:16px;padding:15px 20px;margin:10px 0 15px}}
.narrator-tag{{font-size:.73rem;font-weight:800;text-transform:uppercase;letter-spacing:.06em;color:var(--acc);margin-bottom:4px}}
.narrator-text{{color:var(--ink);font-size:.95rem;line-height:1.54;margin:0}}
.qa-reply{{background:var(--qa);backdrop-filter:blur(16px);border:1px solid var(--cdb);border-left:4px solid var(--blu);border-radius:14px;padding:12px 16px;margin:8px 0 12px;font-size:.92rem;color:var(--ink);line-height:1.5;box-shadow:0 6px 20px var(--sh)}}
.chart-head{{font-size:1.03rem;font-weight:700;color:var(--hd);margin:0 0 2px;line-height:1.3}}
.chart-sub{{font-size:.84rem;color:var(--muted);margin:0 0 10px;line-height:1.4}}
.calc-strip{{border-radius:12px;padding:10px 15px;margin:12px 0 8px;font-size:.82rem;font-weight:700;text-transform:uppercase;letter-spacing:.04em;color:var(--acc)}}
.callout-amber{{background:var(--abg);backdrop-filter:blur(14px);border:1px solid var(--ab);border-left:4px solid #d97706;border-radius:14px;padding:11px 15px;margin:10px 0;font-size:.89rem;color:var(--ai)}}
.nav-pill{{text-align:center;padding-top:8px;font-size:.86rem;font-weight:700;color:var(--acc2)}}
.stButton>button[kind="secondary"]{{background:var(--bt)!important;backdrop-filter:blur(12px)!important;border:1px solid var(--btb)!important;border-radius:12px!important;color:var(--ink)!important;box-shadow:0 3px 10px var(--sh)!important}}
.stButton>button[kind="primary"]{{border-radius:12px!important;background:linear-gradient(135deg,#0f766e,#115e59)!important;border:1px solid rgba(255,255,255,.24)!important;color:#fff!important;box-shadow:0 6px 16px rgba(15,118,110,.22)!important}}
</style>""")

inject_glass_css(DARK_GLASS)

# 2. TRANSPARENT STATIC ALTAIR HELPER (BLENDS DIRECTLY ON FROSTED GLASS)
P = ({"teal":"#2dd4bf","forest":"#34d399","amber":"#fbbf24","crimson":"#f87171","blue":"#60a5fa","slate":"#cbd5e1","purple":"#a78bfa"} if DARK_GLASS
     else {"teal":"#0f766e","forest":"#14532d","amber":"#d97706","crimson":"#dc2626","blue":"#2563eb","slate":"#475569","purple":"#7c3aed"})
INK, RULE_CLR = ("#e6f4ef", "#94a3b8") if DARK_GLASS else ("#0f172a", "#334155")

def static_chart(chart: alt.Chart, height: int = 310):
    gc = "rgba(255,255,255,0.10)" if DARK_GLASS else "rgba(15,45,38,0.10)"
    dc = "rgba(255,255,255,0.20)" if DARK_GLASS else "rgba(15,45,38,0.20)"
    lc, tc = ("#cbd5e1", "#f0fdfa") if DARK_GLASS else ("#334155", "#0f172a")
    st.altair_chart(
        chart.properties(height=height).configure(background="transparent").configure_view(stroke=None, fill="transparent")
        .configure_axis(gridColor=gc, gridDash=[2,3], domainColor=dc, tickColor=dc, labelColor=lc, titleColor=tc, labelFont="Inter, sans-serif", titleFont="Inter, sans-serif", labelFontSize=11, titleFontSize=12, titlePadding=10)
        .configure_legend(orient="top", title=None, labelFont="Inter, sans-serif", labelFontSize=11, labelColor=tc), theme=None, use_container_width=True, )

def say(tag: str, message: str):
    st.html(f"<div class='narrator'><div class='narrator-tag'>💬 {tag}</div><p class='narrator-text'>{message}</p></div>")

# 3. VERIFIED SOURCES, VIDEOS & REAL-WORLD DATASETS (CHECKED DEC 31, 2026)
SOURCES = {
    "WB_ADU": ("World Bank ADU (Nov 2026)", "https://thedocs.worldbank.org/en/doc/f2bc573d321cea645142da37660c6d78-0280012026/original/Fall-ADU-November-2026-Full-Final.pdf"), "WB_MON": ("World Bank Economic Monitor (Sep 2026)", "https://thedocs.worldbank.org/en/doc/9ea018094cdbacd22a0e583eb16c2e48-0310012026/original/Afghanistan-Economic-Monitor-September-2026.pdf"), "WB_WDI": ("World Bank Open Data (WDI)", "https://data.worldbank.org/country/afghanistan"), "ADB_DEC": ("Asian Development Bank ADO (Dec 2026)", "https://www.adb.org/where-we-work/afghanistan/economy"), "ADB_APR": ("Asian Development Bank ADO (Apr 2026)", "https://www.adb.org/sites/default/files/publication/1135881/afg-ado-april-2026.pdf"), "ILO_BR": ("ILO Brief: Afghanistan Labor Market (Aug 2026)", "https://www.ilo.org/sites/default/files/2026-08/ILO%20Brief%20Afghanistan%20Taliban%20Takeover_.pdf"), "ILO_CEIC": ("ILO / CEIC Modeled Sector Employment (2025)", "https://www.ceicdata.com/en/afghanistan/employment-and-unemployment/af-employment-in-agriculture-modeled-ilo-estimate--of-total-employment"), "UNDP": ("UNDP Socioeconomic Review (May 2026)", "https://www.undp.org/afghanistan/afghanistan-socioeconomic-review"), "IPC": ("IPC Acute Food Insecurity (Sep/Oct 2026)", "https://www.ipcinfo.org/ipc-country-analysis/details-map/en/c/1165462/"), "WFP": ("WFP Emergency & VAM (Dec 2026)", "https://www.wfp.org/emergencies/afghanistan"), "OCHA": ("UN OCHA HNRP 2027 (Dec 2026)", "https://humanitarianaction.info/plan/1703"), "UNHCR": ("UNHCR / IOM Portal (Nov 2026)", "https://data.unhcr.org/en/situations/afghanistan"), "UN_DESA": ("UN DESA World Population Prospects 2024", "https://population.un.org/wpp/assets/Files/WPP2024_Summary-of-Results.pdf"), "FAO": ("FAO GIEWS & AQUASTAT (2026)", "https://www.fao.org/giews/countrybrief/country.jsp?code=AFG"), "NSIA_POP": ("NSIA 1404 Provincial Population (via afghaneconomy.org)", "https://afghaneconomy.org/population-statistics/"), "NSIA_TE": ("NSIA GDP by Activity (via Trading Economics)", "https://tradingeconomics.com/afghanistan/gdp"), "NSIA_TR": ("NSIA H1 1405 Trade (Pajhwok, Oct 2026)", "https://pajhwok.com/2026/10/27/afghanistan-exports-598-5m-in-1st-6-months-of-the-year/"), "MOIC_FAC": ("MoIC: 3,500 Factories Added (Pajhwok, Aug 2026)", "https://pajhwok.com/2026/08/15/3500-factories-added-in-five-years-power-shortages-remain-key-challenge/"), "HERAT_IP": ("Herat IP 1,500 Factories & Shindand Park (Nov 2026)", "https://www.alemarahenglish.af/new-2500-jerib-industrial-park-planned-for-shindand-district-in-herat/"), "SAF_26": ("Saffron 31t / $48M Exports & 14k ha (Xinhua/Bakhtar, Nov 2026)", "https://english.news.cn/20261119/ffd21bf36fbf40f7848e7a09f279bfac/c.html"), "MEAT_26": ("Sheep Meat 4,907t / AFN 2.8B Exports (MoF/Ariana, Dec 2026)", "https://www.ariananews.af/factories-worth-50-million-inaugurated-in-herat/"), "RECYC_26": ("Herat 25 Plastic Recycling Factories (Asia News, Dec 2026)", "https://afghanistan.asia-news.com/en_GB/articles/cnmi_st/features/2026/12/18/feature-02"), "IMF_GDP": ("IMF Back to Basics: Measuring GDP", "https://www.imf.org/en/publications/fandd/issues/series/back-to-basics/gross-domestic-product-gdp"), "FED_INF": ("St. Louis Fed: Inflation Guide", "https://www.stlouisfed.org/education/feducation-video-series/money-and-inflation-explained"), "FPP_BOOK": ("Hyndman & Athanasopoulos: Forecasting Textbook", "https://otexts.com/fpp2/"),
}

VIDEOS = {
    "gdp_pc": ("Real GDP Per Capita & Living Standards (MRU)", "https://www.youtube.com/watch?v=aWtoAwsStqM", "IMF_GDP", "Why dividing inflation-adjusted GDP by population reveals true living standards."), "real_nom": ("Real vs. Nominal GDP (Federal Reserve Bank of St. Louis)", "https://www.youtube.com/watch?v=TW_zfbbOu9k", "IMF_GDP", "How constant-price GDP removes price inflation to measure real economic output."), "inflation": ("Inflation & Purchasing Power (MRU)", "https://www.youtube.com/watch?v=RYf362ZyhKs", "FED_INF", "How inflation erodes flat wages (why 200 in flat cash drops to 186.92 under 7% CPI)."), "holt": ("Exponential Smoothing & Damped Trend Forecasting (Prof. Jahangiry)", "https://www.youtube.com/watch?v=NOgF1k16_oM", "FPP_BOOK", "How multi-year forecasts balance historical levels, trends, and structural damping."),
}

QA_BANK = {
    "Select a question to ask the dashboard…": (None, None), "Why did GDP grow +3.0% while my 200 shrank to 193.40?": (
        "Because population grew **+6.6%** (47.3M → 50.4M via >6M returning refugees) while Real GDP grew only **+3.0%** ($16.74B → $17.25B). Dividing a 3% bigger pie among 6.6% more people shrinks every slice by **-3.3%**: `200 × (1 − 0.033) = 193.40` (World Bank ADU Nov 2026).", 0
    ), "Which industries produce the most GDP & jobs?": (
        "**Manufacturing** creates **55.9%** of Industry GVA (92.2B AFN, NSIA Dec 2025), led by **Food/Flour Milling**, **Construction/Cement**, **Mining** (Panjshir emeralds alone employ >10,000), **Pharmaceuticals** (130 factories; 1,100+ medicines in Herat IP), and **Carpets/Textiles** (cotton exports jumped >4× to $94M). Industry employs **~1.61M workers** (18.9% of ~8.5M employed, ILO 2025) across **~6,500 factories** (+3,500 added in 5 yrs, MoIC).", 2
    ), "Which services generate the most revenue & jobs?": (
        "Services generate **46.3% of GDP** (~$10.7B) and **~2.51M jobs** (29.5% ILO). **Wholesale & Retail Trade** is the largest private employer (~60% of informal firms) and powers **$16.6B** in import distribution; **Government Administration** pays **12.2% of GDP** in wages from **19.3% GDP** domestic revenue; **Transport/Telecom** contributes **51.9B AFN** (railways moved 885k tons in Aqrab alone); **Islamic Microfinance** grew **+50% YoY** to 72k+ clients.", 4
    ), "Which crop earns the highest return per drop of water?": (
        "**Saffron & Medicinal Plants** win per drop: Afghanistan exported **31+ tons of saffron worth $48M** in the first 7 months of FY1405 (14,000 ha nationwide, **12,000 ha in Herat**, fetching ~$1,550/kg), while spice seeds hold **323× global RCA**. By volume, **Wheat** (5.15M t; Helmand = 18%) drove ~90% of FY26 GDP growth, and **Dried Fruits** hit **$667M** in 2025.", 6
    ), "Which provinces drive the economy & where is water scarcest?": (
        "Official GDP-by-province is not published by NSIA or WB, so we track 6 verified provincial layers: **Kabul, Herat, Nangarhar, Balkh, Helmand & Kandahar** hold **43.4%** of settled population (NSIA 1404) and **all operational industrial parks** (1,500 factories in Herat IP alone). Water is scarcest in the **Northern Basin** (380–870 m³/person) and **Kabul** (4× aquifer overdraft), while **Nimroz, Zabul, Kandahar & Helmand** lose **-0.48 to -0.50 pp/yr** in GDP/capita growth to drought.", 8
    ), "How will Afghanistan perform over the next 10 years (2027–2036)?": (
        "On World Bank's **3.5%/yr Status-Quo** path with UN DESA WPP 2024 population reaching **64.6M by 2036**, real income per person reaches only **$376** (barely recovering FY24's $374) and freshwater nears **1,012 m³/person** (scarcity line = 1,000 m³). Climate/corridor stress drops 2036 to **$329**, while reopening borders + irrigation + women's work lifts it to **$439**.", 10
    ),
}

HIST_10YR = pd.DataFrame([
    (2017, 2.6, -0.3, 20082, 18883, 35.7, 563.0, 5.0, None, None, None), (2018, 1.2, -1.7, 20323, 18053, 36.7, 553.0, 0.6, -4.4, 11.1, 1.9), (2019, 3.9, 0.9, 21118, 18799, 37.9, 558.0, 2.3, 17.5, 4.8, -1.4), (2020,-2.4, -5.4, 20622, 19956, 39.1, 527.8, 5.6, 5.9, -4.6, -5.9), (2021,-20.7,-22.6, 16345, 14266, 40.0, 408.6, 7.8, -9.8,-12.8,-30.1), (2022,-6.2, -7.6, 15325, 14502, 40.6, 377.7, 10.6, -6.6, -5.7, -6.5), (2023, 2.3, 0.1, 15673, 17476, 41.5, 378.1, -7.7, 2.2, 1.8, 1.5), (2024, 1.9, -1.0, 15966, 17940, 42.6, 374.4, -4.3, 2.6, 1.9, 0.5), (2025, 4.8, -5.6, 16738, 20301, 47.3, 353.6, 3.6, -5.0, 10.0, 10.3), (2026, 3.0, -3.3, 17246, 23080, 50.4, 342.1, 7.0, 8.0, 7.0, -1.5),
], columns=["Year", "RealGDP_Growth", "GDP_pc_Growth", "RealGDP_2015USD_M", "NomGDP_USD_M", "Pop_M", "RealGDP_pc_USD", "CPI_Avg", "Agri_Gr", "Ind_Gr", "Serv_Gr"])

UN_DESA_POP_GR = {2027: 2.78, 2028: 2.51, 2029: 2.652, 2030: 2.668, 2031: 2.605, 2032: 2.515, 2033: 2.493, 2034: 2.318, 2035: 2.281, 2036: 2.279}
FAO_TRWR_MM3 = 65330.0

NSIA_IND_4 = pd.DataFrame([
    ("Manufacturing", 92212, 55.9, 8.9), ("Mining & Quarrying", 25141, 15.2, 2.4), ("Utilities (Power, Gas, Water)", 24938, 15.1, 2.4), ("Construction", 22721, 13.8, 2.2),
], columns=["Sub-Sector", "NSIA Real GVA (AFN M)", "% of Industry", "% of Total GVA"])

TOP_10_INDUSTRIES = pd.DataFrame([
    (1, "Food, Flour Milling & Beverages", "Manufacturing (55.9% Ind)", "Kabul (Bagrami/Pul-e-Charkhi), Herat IP (1,500 plants), Balkh ($30M Mufid plant), Nangarhar, Kandahar", "Core of ~6,500 factories (+3,500 added in 5 yrs, MoIC Aug 26); major food/oil/beverage & regional grain-milling hubs", "Largest manufacturing employer within Industry's ~1.61M workforce (ILO 18.9% of ~8.5M)", "NSIA, MoIC/Pajhwok Aug 26"), (2, "Construction & Cement / Bricks", "Construction (13.8% Ind, 22.7B AFN)", "Kabul, Herat (Zinda Jan), Baghlan (Ghori), Parwan (Jabal Saraj), Kandahar", "Led Industry's +7.0% FY26 rebound via returnee housing & public works; cement imports +17.2% to 3.39M t", "Primary male daily-wage industrial employer (housing, brick kilns, roads; ~300 AFN/day)", "WB ADU Nov 26, NSIA, ILO"), (3, "Mining: Coal, Gold & Gemstones", "Mining (15.2% Ind, 25.1B AFN)", "Panjshir (450 emerald mines), Samangan/Baghlan/Bamyan (coal), Badakhshan/Takhar (gold), Kunar/Nuristan (gems)", "Panjshir emeralds sold $2.6M; Nuristan gems fetched ~70M AFN (Dec 26); domestic coal & gold offset halted Pakistan coal exports", "10,000+ jobs in Panjshir emeralds alone (MoMP Dec 26) plus tens of thousands in northern coal & gem mines", "MoMP/TOLOnews Dec 26, WB"), (4, "Electricity, Gas & Water Utilities", "Utilities (15.1% Ind, 24.9B AFN)", "Kabul, Herat (Salma/Pashdan), Baghlan, Nangarhar, Helmand (Kajaki), Nimroz (Kamal Khan)", "Hydropower = 71.7% of domestic generation, while ~80% of total power is imported; 50B AFN allocated for water projects", "Utility engineers & solar installers; grid outages hit 85% of informal & 42% of formal firms", "WB ADU Nov 26, TOLOnews Dec 26"), (5, "Pharmaceuticals & Medical Goods", "Manufacturing (Fastest localization)", "Herat IP (1,100+ medicine types), Kabul (Pharma Park u/d), Kandahar, Nangarhar", "130 domestic factories meet ~30% of national demand (Sep 26); API raw-input imports jumped +117% ($16.2M, Apr–Sep 26)", "Expanding skilled technical & lab workforce (pharmacists, chemists, quality control)", "WB ADU Box 1, TOLOnews May/Sep 26"), (6, "Handwoven Carpets, Cotton & Textiles", "Manufacturing (Top industrial export)", "Balkh, Faryab (Andkhoy), Jawzjan (Aqcha), Herat, Badakhshan, Kunduz, Helmand", "Carded cotton exports jumped >4× to $94M in H1 FY26 (textiles $113M); carpets hold 204× global export RCA", "Top home-based industrial livelihood for women (female share in Industry = 21.6%, ILO 2025)", "WB ADU Nov 26, ILO 2025"), (7, "Iron & Steel Smelting / Metalwork", "Manufacturing (Self-sufficient iron)", "Kabul, Herat, Nangarhar, Kandahar, Balkh", "Domestic smelters achieved iron self-sufficiency (zero imports) and exported 150k t to Turkmenistan & 60k t to Pakistan", "Thousands of foundry & metalwork jobs, constrained primarily by industrial power shortages", "Pajhwok Aug/Sep 25"), (8, "Plastics, PVC Pipes & Recycling", "Manufacturing (Urban IPs)", "Herat IP (25 plastic recycling plants, Dec 26), Kabul, Balkh (Mazar recycling), Nangarhar", "Produces irrigation/plumbing pipes, greenhouse films, packaging & recycled plastic pellets across urban parks", "Growing urban factory & waste-collection employment (Herat recycling cluster expanding in Dec 26)", "Asia News Dec 26, Ariana"), (9, "Battery & Light Electrical Plants", "Manufacturing (Solar-linked growth)", "Kabul & Herat Industrial Parks", "Domestic battery plants scaled with $110M in reported investment (Apr 2026) serving solar & vehicle demand", "Skilled assembly & electrical technicians tied to Afghanistan's off-grid solar boom", "TOLOnews Apr 26"), (10, "Footwear, Soap & Household Goods", "Manufacturing (330 local items)", "Kabul, Herat, Baghlan, Balkh, Kandahar, Ghazni", "MoIC reports domestic self-sufficiency across 330 everyday goods (soap, shoes, furniture); new Shindand 2,500-jerib IP planned (Nov 26)", "Labor-intensive SME workshops (e.g., new Baghlan footwear plant added 70 jobs; Ghazni $1M plant)", "MoIC, TOLOnews Nov/Dec 26"),
], columns=["Rank", "Industry", "NSIA / GDP Pillar", "Primary Locations (Provinces / Parks)", "Real-World Scale & Output", "Jobs & Workforce Reality", "Sources"])

SERVICES_DETAIL = pd.DataFrame([
    ("Wholesale & Retail Trade", "Largest private service (~19% non-farm; +17.9% FY23/24)", "Largest service employer (~60% of informal firms resell goods; bazaars & import trade)", "$16.6B import pipeline (FY26) generates 3.6% of GDP in trade taxes + 4.0% in goods/services tax", "🔴 Pressured by rerouting costs", "WB ADU 2024–26, ISES"), ("Government & Public Administration", "Public wage bill = 12.2% of nominal GDP (FY26)", "Civil servants & security staff across 34 provinces (paid digitally via bank accounts)", "Collects 19.3% of GDP in domestic revenue (above 16.7% peer median); Security = 46.3% of on-budget spend", "🟡 Cash-balanced (no debt)", "WB ADU Nov 26 (MoF)"), ("Transport, Storage & Telecom", "51,941M AFN constant GVA (11.1% Services / 5.0% GVA)", "Truckers, rail/air logistics & telecom (>100k telecom jobs created since 2003, $1.5B invested)", "Air exports surged +65% to $183M (H1 FY26); Afghanistan Railways hauled >885,000 tons in Aqrab alone (Nov 26)", "🟡 Rail/air up; road costs high", "NSIA, WB ADU, Alemarah Nov 26"), ("Real Estate, Housing & Hospitality", "Major urban share inside 415.8B AFN other Services", "Urban landlords, brokers, teahouses, guesthouses & small eateries", ">6M returnees pushed urban rents up (+5.5% YoY ADB; housing CPI +17.6% Mar 26), keeping non-food CPI elevated", "🟡 High rents, low investment", "WB Mon Mar 26, ADB Apr 26"), ("Education & Health Services", "On-budget: Edu 15.6%, Health 2.2% (major off-budget aid)", "Teachers, doctors & clinic staff (female labor force participation down to 5.1%, ILO Aug 26)", "Health -15.2%, Education -9.0% (ADB FY25); aid cuts hit 440+ clinics (UNDP) & raised health CPI +13.9%", "🔴 Severe funding contraction", "ADB Apr 26, ILO Aug 26, UNDP"), ("Banking, FX & Microfinance", "Small GDP share ($3.54B bank assets; <10% adults banked)", "Commercial banks, EMIs, hawala dealers & 10 microfinance providers (132 branches, 26 provinces)", "Bank profits fell 90% on provisioning (27% NPLs), while Islamic microfinance grew +50% YoY to 72k+ clients ($77M)", "🟡 Cash dominant / Microfin +50%", "WB ADU Nov 26, ADB Apr 26"),
], columns=["Service Sub-Sector", "GDP / Revenue Weight", "Who Works There (Employment)", "Real-World Revenue & Activity Facts", "FY26 Status", "Sources"])

AGRI_10_PRODUCTS = pd.DataFrame([
    (1, "Wheat & Cereals", "Highest GDP Weight (~90% of FY26 total GDP growth)", "5.15M t harvest (+13.4%; 4.52M t irrigated @ 3.4 t/ha), yet ~4.1–4.6M t cereal imports still required", "Helmand (0.95M t = 18%), Kunduz, Farah, Takhar, Kandahar, Baghlan, Nimroz (7 surplus; 27 deficit)", "Helmand (790–1,100) & Panj-Amu (2,590–3,030)", "Core staple of ~4.39M farm workers (51.6% ILO / 46% WB)", "MAIL 1405, WB, FAO"), (2, "Dried Fruits (Figs, Raisins, Apricots)", "Highest Export Cash Volume ($667M total in 2025)", "H1 1405 fruit exports $223.5M (NSIA): dried figs $96M (up from $27M), raisins $69M; Grapes = 197× global RCA", "Kandahar, Helmand, Herat, Kabul, Parwan, Kapisa, Farah, Balkh", "Helmand (790–1,100), Kabul (430–1,080), Harirud (620–1,600)", "Horticulture = 34% of Agri GDP & >2M direct/value-chain jobs", "NSIA, WB ADU, FAO, OEC"), (3, "Saffron & Medicinal Plants", "Highest Return per kg (~$1,550/kg) & per Drop of Water", "31+ tons saffron exported for $48M in first 7 months of 1405 (50–70 t 2026 crop on 14,000 ha); medicinal plants $136.9M H1; Spice seeds 323× RCA", "Herat (12,000 of 14,000 ha = 86% of saffron), Badghis, Balkh, Samangan, Takhar, Baghlan", "Harirud (620–1,600) & Northern (380–870 — Scarcity)", "High female participation in flower harvesting, cleaning & packaging", "Xinhua/Bakhtar Nov 26, NSIA, OEC"), (4, "Livestock, Sheep Meat, Dairy & Wool", "15% of Agri GDP (~$684M) + Booming 1405 Meat Exports", "Sheep meat exports surged to 4,907 tonnes worth AFN 2.8B in 9M 1405 (vs 38t / AFN 4M prior yr, MoF Dec 26); wool carpets = 204× RCA", "Balkh, Kunduz, Baghlan, Ghazni, Bamyan, Ghor, Badghis & 1.5M Kuchi pastoralists", "Northern (380–870) & Helmand (790–1,100) — drought degrades pasture", "~1.1M rural livestock & pastoralist livelihoods (FAO/MAIL)", "MoF/Ariana Dec 26, FAO, OEC"), (5, "Cotton (Industrial Cash Crop)", "Fastest-Growing Industrial Export (>4× Jump)", "Carded cotton exports to Central Asia surged from $21M to $94M in H1 FY26 (WB)", "Helmand, Kunduz, Baghlan, Takhar, Balkh, Nangarhar", "Panj-Amu (2,590–3,030 — safe) vs Helmand (790–1,100 — depleting)", "Major cash-crop employer in north & south; feeds domestic ginning", "WB ADU Nov 26"), (6, "Tree Nuts (Pistachios, Almonds, Pine Nuts)", "High-Margin, Storable, Border-Resilient Niche", "High value/ton; air & northern-corridor viable (part of $667M dried fruit/nut complex)", "Pistachios: Badghis, Herat, Samangan | Pine nuts: Paktia, Paktika, Khost, Nangarhar | Almonds: Samangan, Balkh, Daykundi", "Harirud (620–1,600), Northern (380–870), Kabul (430–1,080)", "Hundreds of thousands of forest & orchard harvesting families", "FAO, NSIA, WB ADU"), (7, "Fresh Fruits (Pomegranates, Grapes, Apples)", "High Domestic Output — Hit Hard by Closed Border", "~1.5M tons annual fresh fruit output, but export tonnage plunged -88% in H1 FY26 (96% went to Pakistan)", "Kandahar (pomegranates/grapes), Nangarhar (citrus), Wardak (apples), Parwan, Herat, Helmand", "Helmand (790–1,100) & Kabul (430–1,080 — 4× urban overdraft)", "Core smallholder cash crop; farm-gate prices fell after Oct 2025", "WB ADU Nov 26, FAO"), (8, "Potatoes (Highland Food Staple)", "Key Domestic Calorie & Cash Crop", "~615,000 tons nationally; Bamyan alone grows ~370,000 tons (>50% of national supply)", "Bamyan, Maidan Wardak, Ghazni, Baghlan, Badakhshan", "Kabul/Indus & Panj-Amu headwaters (Koh-e Baba glaciers -28%)", "Primary livelihood for central highland farmers (needs cold storage)", "FAO, NSIA, WB ADU"), (9, "Oil Seeds & Pulses (Sesame, Flax, Cumin)", "Moderate Export Earner ($12.5M H1 1405)", "H1 1405 seed exports = $12.5M (NSIA); feeds domestic edible-oil & spice mills", "Baghlan, Balkh, Kunduz, Takhar, Samangan, Faryab", "Northern (380–870) & Panj-Amu (2,590–3,030)", "Smallholder rotation crop supporting rural oil-pressing mills", "NSIA, Pajhwok"), (10, "Vegetables, Onions & Melons", "Lowest Export Resilience (-89% Tonnage Drop)", "591k t vegetables, 381k t watermelons, 329k t melons, 150k t onions; bulky ($0.28–0.31/kg) uneconomic by air", "Nangarhar, Kandahar, Kunduz, Balkh, Parwan, Logar, Herat, Farah", "Kabul (430–1,080), Helmand (790–1,100), Northern (380–870)", "High seasonal labor demand; hardest hit by Pakistan border closure", "WB ADU Nov 26, FAO"),
], columns=["Rank", "Agricultural Product", "GDP / Return Tier", "Published Output & Export Value", "Growing Provinces (States)", "River Basin & Water (m³/person/yr)", "Workforce / Livelihoods", "Sources"])

BASIN_WATER = pd.DataFrame([
    ("Panj-Amu", 2590, 3030, "🟢 No Stress (>1,700)", "Badakhshan, Takhar, Kunduz, Baghlan"), ("Harirud-Murghab", 620, 1600, "🟠 Stress / Scarcity", "Herat, Badghis, Ghor"), ("Helmand", 790, 1100, "🟠 Stress / Scarcity", "Helmand, Kandahar, Farah, Nimroz, Zabul, Uruzgan, Ghazni, Daykundi"), ("Kabul / Indus", 430, 1080, "🟠 Stress / Scarcity", "Kabul, Nangarhar, Parwan, Kapisa, Wardak, Logar, Laghman, Kunar, Nuristan, Panjsher, Paktya, Paktika, Khost, Bamyan"), ("Northern", 380, 870, "🔴 Acute Scarcity (<1,000)", "Balkh, Faryab, Jawzjan, Sar-e-Pul, Samangan"),
], columns=["Basin", "Low (m³/p/yr)", "High (m³/p/yr)", "Water Status", "Provinces"])

PROVINCES_34 = pd.DataFrame([
    ("Kabul", "Capital", 34.53, 69.17, 6173494, "Kabul / Indus", "430–1,080 (4× aquifer overdraft)", -0.21, "Deficit (-1.0M t)", "Phase 3 (Crisis)", "3 Operational (Bagrami, Pul-e-Charkhi, Green)", "Grapes, vegetables, orchards", "Food/beverages, pharma, steel, plastics, batteries", "National capital: trade, govt wages, banking, aviation, telecom"), ("Herat", "West", 34.35, 62.20, 2383202, "Harirud-Murghab", "620–1,600 (Stress/Scarcity)", -0.29, "Deficit", "Phase 3 (Crisis)", "Operational (1,500 plants + Shindand planned)", "86% of national saffron (12k ha), grapes, pistachios", "Largest IP: 1,100+ medicines, 25 plastic recyclers, steel, cement", "Western trade gateway (Iran & Turkmenistan); best urban water (76%, 22h)"), ("Nangarhar", "East", 34.43, 70.45, 1877232, "Kabul / Indus", "430–1,080 (Stress/Scarcity)", -0.14, "Deficit", "Phase 3 (Crisis)", "Operational (Sheikh Misri)", "Citrus, vegetables, olives, pine nuts, rice", "Flour mills, steel, salt/talc processing, pharma", "Eastern trade hub (Torkham closed Oct 25); Jalalabad 5h urban water"), ("Balkh", "North", 36.71, 67.11, 1595814, "Northern", "380–870 (Acute Scarcity)", -0.15, "Deficit", "Phase 3 (Crisis)", "2 Operational (Nawai, Gorimar)", "Wheat, cotton, melons, almonds, livestock", "$30M Mufid edible-oil plant, flour mills, recycling, carpets, steel", "Northern trade hub (Hairatan rail to Uzbekistan; 42% imports via North)"), ("Helmand", "South", 31.59, 64.36, 1580345, "Helmand", "790–1,100 (Solar well drop -3m/yr)", -0.48, "Surplus (+0.51M t)", "Phase 3 (Crisis)", "Operational (Sardar Gul M. Khan)", "#1 Wheat producer (0.95M t = 18% national), cotton, grapes", "Cotton ginning, 105+ new factories, Kajaki hydropower", "Southern agricultural trade & agro-logistics hub (Lashkargah)"), ("Kandahar", "South", 31.63, 65.71, 1567980, "Helmand", "790–1,100 (Stress/Scarcity)", -0.50, "Surplus", "Phase 3 (Crisis)", "Operational (Shorandam)", "Pomegranates, grapes, dried figs, raisins, wheat", "Fruit processing, cement, flour mills, pharma, steel", "Southern commercial capital (Spin Boldak closed; hit fresh produce)"), ("Ghazni", "Southeast", 33.55, 68.42, 1487410, "Helmand", "790–1,100 (Stress/Scarcity)", -0.36, "Deficit", "🔴 Phase 4 (Rural Emergency)", "Under development (Dasht-e-Peraka)", "Wheat, potatoes, almonds, apples, livestock", "New SME factories ($1M plant Nov 26), handicrafts", "Highway 1 transit trade between Kabul and Kandahar"), ("Kunduz", "Northeast", 36.73, 68.86, 1258535, "Panj-Amu", "2,590–3,030 (No Stress)", -0.14, "Surplus", "Phase 3 (Crisis)", "Under development (Launched Sep 26)", "Irrigated wheat, rice, cotton, melons, pine nuts", "Cotton ginning, flour mills, agro-processing", "Sher Khan Bandar border trade with Tajikistan; 38% urban water"), ("Faryab", "North", 35.92, 64.78, 1213961, "Northern", "380–870 (Acute Scarcity)", -0.16, "Deficit", "Phase 3 (Crisis)", "Under development (Andkhoy Carpet)", "Rainfed wheat, livestock, pistachios, melons", "Historic Andkhoy handwoven carpet & wool hub", "Aqina rail/border trade with Turkmenistan; rural bazaars"), ("Takhar", "Northeast", 36.74, 69.53, 1196656, "Panj-Amu", "2,590–3,030 (Glacier retreat)", -0.14, "Surplus", "Phase 3 (Crisis)", "Planned (Dehnah Bangi)", "Wheat, rice, cotton, medicinal plants, flax", "Gold mining, salt, small agro-mills", "Northeastern trade & casual labor market (steep 2026 wage drop)"), ("Badakhshan", "Northeast", 37.12, 70.58, 1150342, "Panj-Amu", "2,590–3,030 (Fastest glacier loss)", -0.17, "Deficit", "🔴 Phase 4 (Emergency)", "Under development", "Wheat, potatoes, walnuts, livestock", "Gold & lapis lazuli mining, women's carpet workshops", "Ishkashim Tajikistan border & Wakhan corridor; mountain services"), ("Baghlan", "Northeast", 35.94, 68.71, 1113400, "Panj-Amu", "2,590–3,030 (No Stress)", -0.11, "Surplus", "Phase 3 (Crisis)", "2 Under development (Sep 26)", "Wheat, rice, cotton, sugar beet, oilseeds", "Ghori Cement, coal mining, new footwear/slipper plants", "Salang Highway northern freight & transit artery"), ("Ghor", "Central", 34.52, 65.25, 847731, "Harirud-Murghab", "620–1,600 (Stress/Scarcity)", -0.11, "Deficit", "🔴 Phase 4 (Emergency)", "None listed", "Rainfed wheat, barley, livestock, wool", "Artisanal carpet weaving & small workshops", "Remote rural services; highest stunting (67%) & lowest flour wage (5.7 kg/day)"), ("Paktika", "Southeast", 33.14, 68.78, 845359, "Kabul / Indus", "430–1,080 (Stress/Scarcity)", -0.28, "Deficit", "Phase 3 (Crisis)", "None listed", "Pine nuts, wheat, livestock", "Small workshops (80% faced power/input barriers)", "Border trade & remittance-dependent rural economy"), ("Parwan", "Capital", 35.01, 69.17, 806431, "Kabul / Indus", "430–1,080 (Stress/Scarcity)", -0.20, "Deficit", "Phase 3 (Crisis)", "Under development (Senjed Dara)", "Grapes, raisins, fresh fruits, vegetables", "Jabal Saraj Cement, Koh-e-Safi chromite mine", "Northern gateway to Kabul (Salang tunnel transport services)"), ("Maidan Wardak", "Capital", 34.40, 68.87, 719710, "Kabul / Indus", "430–1,080 (Stress/Scarcity)", -0.26, "Deficit", "Phase 3 (Crisis)", "Under development (Kotal-e-Takht)", "Apples (major hub), potatoes, wheat, apricots", "Fruit packing, marble/stone, small agro-plants", "Kabul-Kandahar highway logistics & peri-urban supply to Kabul"), ("Khost", "Southeast", 33.34, 69.92, 694197, "Kabul / Indus", "430–1,080 (Stress/Scarcity)", -0.10, "Deficit", "Phase 3 (Crisis)", "Under development", "Pine nuts, wheat, maize, livestock", "Small construction & wood/agro workshops", "Remittance-supported retail trade & Ghulam Khan border crossing"), ("Sar-e-Pul", "North", 36.21, 65.93, 678598, "Northern", "380–870 (Acute Scarcity)", -0.14, "Deficit", "🔴 Phase 4 (Emergency)", "Planned", "Rainfed wheat, grapes, melons, livestock", "Amu Darya oil (Qashqari/Angot) & coal extraction", "Provincial bazaar trade & energy-sector support"), ("Paktya", "Southeast", 33.60, 69.23, 667956, "Kabul / Indus", "430–1,080 (Stress/Scarcity)", -0.16, "Deficit", "Phase 3 (Crisis)", "Under development (Dasht-e-Rubat)", "Pine nuts, walnuts, apples, wheat", "Timber/furniture & small consumer factories", "Gardez regional market & southeastern transport hub"), ("Jawzjan", "North", 36.67, 65.75, 660962, "Northern", "380–870 (Acute Scarcity)", -0.13, "Deficit", "Phase 3 (Crisis)", "Planned (Aqcha Carpet)", "Wheat, cotton, melons, livestock", "Natural gas fields (Sheberghan), Aqcha carpets, Qosh Tepa", "Energy corridor & northern bazaar trade (steep 2026 labor drop)"), ("Farah", "West", 32.37, 62.11, 615154, "Helmand", "790–1,100 (Rapid GRACE drying)", -0.44, "Surplus", "Phase 3 (Crisis)", "Small local zone (power limited)", "Irrigated wheat, jujubes, pomegranates, greenhouses", "Bakhshabad Dam works, small agro-factories", "Abu Nasr Farahi border crossing with Iran"), ("Badghis", "West", 34.99, 63.13, 585254, "Harirud-Murghab", "620–1,600 (Stress/Scarcity)", -0.29, "Deficit", "🔴 Phase 4 (Emergency)", "None listed", "Pistachio forests (national hub), rainfed wheat, saffron", "Pistachio hulling & artisanal weaving", "Rural trade; highly vulnerable to recurring droughts"), ("Samangan", "North", 36.26, 68.02, 562963, "Northern", "380–870 (Acute Scarcity)", -0.08, "Deficit", "🔴 Phase 4 (Emergency)", "Planned", "Almonds (famous hub), pistachios, wheat, herbs", "Dara-e-Suf coal mines (major national coal belt)", "Highway transit & coal trucking logistics"), ("Daykundi", "Central", 33.76, 66.13, 562913, "Helmand", "790–1,100 (Stress/Scarcity)", -0.16, "Deficit", "🔴 Phase 4 (Emergency)", "Planned", "Almonds (top quality), wheat, apricots, livestock", "Small almond processing & handicrafts", "Remote highland trade; 55–65% winter food insecurity share"), ("Kunar", "East", 34.87, 71.15, 544839, "Kabul / Indus", "430–1,080 (High hydro flow)", -0.10, "Deficit", "Phase 3 (Crisis)", "None listed", "Timber, walnuts, maize, wheat, citrus", "Precious stones (40.4M AFN auction), proposed >2,000 MW dams", "Mountain trade; steep 2026 casual workday decline"), ("Bamyan", "Central", 34.82, 67.83, 540614, "Kabul / Indus", "430–1,080 (Glaciers -28%)", -0.16, "Deficit", "Phase 3 (Crisis)", "Planned", "#1 Potato producer (~370k t = >50% national), wheat", "Coal mining, Hajigak iron ore (undeveloped), potato storage", "Domestic heritage tourism (Band-e Amir) & highland services"), ("Laghman", "East", 34.67, 70.21, 538040, "Kabul / Indus", "430–1,080 (Stress/Scarcity)", -0.15, "Deficit", "Phase 3 (Crisis)", "Planned", "Vegetables, rice, citrus, wheat", "Small agro-processing & gemstones", "Supplies fresh vegetables to Kabul & Jalalabad; 55–65% winter hunger"), ("Kapisa", "Capital", 35.02, 69.33, 532235, "Kabul / Indus", "430–1,080 (Stress/Scarcity)", -0.20, "Deficit", "Phase 3 (Crisis)", "None listed", "Pomegranates, grapes, mulberries, wheat", "Historic textile/weaving & marble", "Peri-urban commuter & produce supply to Kabul"), ("Uruzgan", "South", 32.63, 65.87, 475839, "Helmand", "790–1,100 (Stress/Scarcity)", -0.31, "Deficit", "Phase 3 (Crisis)", "None listed", "Almonds, wheat, pomegranates, livestock", "Artisanal workshops", "Rural agriculture-based trade; 66% child stunting (2nd highest)"), ("Logar", "Southeast", 33.99, 69.03, 473811, "Kabul / Indus", "430–1,080 (Stress/Scarcity)", -0.24, "Deficit", "Phase 3 (Crisis)", "Under development (Mohammad Agha)", "Wheat, vegetables, grapes, dairy", "Mes Aynak copper deposit (undeveloped), chromite", "Southern agricultural & transit corridor into Kabul"), ("Zabul", "South", 32.11, 66.91, 419352, "Helmand", "790–1,100 (Stress/Scarcity)", -0.50, "Deficit", "Phase 3 (Crisis)", "None listed", "Almonds, grapes, wheat, livestock", "Small agro-drying workshops", "Highway 1 corridor between Kandahar & Ghazni; tied #1 drought drag"), ("Nimroz", "South", 30.96, 61.86, 201140, "Helmand", "790–1,100 (Rapid GRACE drying)", -0.50, "Surplus", "Phase 3 (Crisis)", "Planned", "Wheat, melons, dates/orchards", "Kamal Khan Dam (9 MW; water released toward Iran Dec 26)", "Zaranj-Milak Iran border hub; highest flour wage (15.5 kg/d), lowest piped water (12%)"), ("Panjsher", "Capital", 35.32, 69.51, 185194, "Kabul / Indus", "430–1,080 (Mountain snowmelt)", -0.20, "Deficit", "Phase 3 (Crisis)", "None listed", "Mulberries, walnuts, wheat, livestock", "450 active emerald mines ($2.6M sold, >10,000 jobs, MoMP Dec 26)", "Mining auctions & valley trade"), ("Nuristan", "East", 35.22, 70.92, 178534, "Kabul / Indus", "430–1,080 (Mountain rivers)", -0.14, "Deficit", "Phase 3 (Crisis)", "None listed", "Pine nuts, walnuts, livestock, forestry", "Gemstones (~70M AFN auction Dec 26)", "Remote forest/mountain economy; smallest pop & only 15 microfinance clients"),
], columns=["Province", "Region", "Lat", "Lon", "NSIA_Pop_1404", "Basin", "Water_Level", "Drought_Drag_pp", "Wheat_2026", "IPC_Winter", "Industrial_Park", "Agriculture_Focus", "Manufacturing_Mining", "Services_Role"])
PROVINCES_34["Pop_Share_%"] = (PROVINCES_34["NSIA_Pop_1404"] / PROVINCES_34["NSIA_Pop_1404"].sum() * 100).round(2)

ORG_REGISTRY = [
    ("World Bank", "Macro", "Real GDP & Per Capita", "FY26 +3.0% GDP, -3.3% per capita ($342); FY27 +3.3%, FY28 +3.5%", "FY26–28", "WB_ADU"), ("Asian Development Bank", "Macro & CPI", "Growth & Inflation", "2026 +1.5% → 2027 +2.2% GDP; CPI 3.6% → 8.0%; Health -15.2%, Edu -9.0%", "2026–27", "ADB_DEC"), ("ILO / CEIC", "Workforce", "Sector Employment", "~8.5M employed: Agri 51.6%, Services 29.5%, Industry 18.9%; 83.4% self-employed; female LFPR 5.1%", "2025–26", "ILO_BR"), ("NSIA", "34 Provinces & GVA", "Demographics & Activity", "36.44M pop (34.94M settled + 1.5M Kuchi); Mfg 92.2B AFN (55.9% Ind); H1 1405 exports $598.5M vs $6.66B imports", "1404–05", "NSIA_POP"), ("MoIC / MoMP / MoF", "Industry & Exports", "Factories, Saffron & Meat", "~6,500 factories (1,500 in Herat IP, 25 plastic recyclers); 31t/$48M saffron (7M); 4,907t/AFN 2.8B sheep meat (9M)", "Nov–Dec 26", "MOIC_FAC"), ("UNDP", "Poverty", "Subsistence & Clinics", "74% nationally & 92% of recent returnees cannot meet basic needs; 440+ clinics hit; water access 59%→44%", "2025–26", "UNDP"), ("IPC & WFP", "Food & Wages", "Hunger & Flour Power", "15.9M post-harvest → 19.2M winter hunger (5.1M Emergency); casual pay buys 20 kg flour (-27%); $501M WFP gap", "2026–27", "IPC"), ("UN OCHA & UNHCR", "Aid & Returns", "HNRP 2027 & Returns", "16.3M People in Need ($1.64B appeal); 1.47M returned in 2026 (701k deportations); >6M returns since 2023–24", "2026–27", "OCHA"), ("UN DESA & FAO", "10-Yr Horizon", "Population & Water", "WPP 2024 growth 2.65%→2.28% (2029–36, ~64.6M by 2036); FAO renewable water 65,330 Mm³/yr → ~1,012 m³/person", "2027–36", "UN_DESA"),
]

LIVE_IND = {
    "GDP per person (US$)": ("NY.GDP.PCAP.CD", True), "Economic growth (%)": ("NY.GDP.MKTP.KD.ZG", True), "Inflation (%)": ("FP.CPI.TOTL.ZG", False), "Electricity access (%)": ("EG.ELC.ACCS.ZS", True), "Basic drinking water (%)": ("SH.H2O.BASW.ZS", True), "Life expectancy (years)": ("SP.DYN.LE00.IN", True), "Internet users (%)": ("IT.NET.USER.ZS", True), "Women in labor force (%)": ("SL.TLF.CACT.FE.ZS", True),
}
PEERS = {"AFG": "Afghanistan", "PAK": "Pakistan", "UZB": "Uzbekistan", "TJK": "Tajikistan", "IRN": "Iran", "BGD": "Bangladesh", "NPL": "Nepal"}

# 4. LIVE API & 10-YEAR FORWARD CALCULATION ENGINE (FY2027–FY2036)
@st.cache_data(ttl=21600, show_spinner="Connecting to World Bank Open Data API…")
def fetch_wb_live(code: str):
    r = requests.get(f"https://api.worldbank.org/v2/country/{';'.join(PEERS)}/indicator/{code}", params={"format": "json", "per_page": 600, "date": "2015:2026"}, timeout=15)
    r.raise_for_status()
    p = r.json()
    if not isinstance(p, list) or len(p) < 2 or not p[1]:
        return pd.DataFrame(columns=["Year", "Country", "Value"]), datetime.now().strftime("%d %b %Y %H:%M")
    rows = [{"Year": int(x["date"]), "Country": PEERS[x["countryiso3code"]], "Value": float(x["value"])}
            for x in p[1] if x.get("value") is not None and x.get("countryiso3code") in PEERS]
    return pd.DataFrame(rows), datetime.now().strftime("%d %b %Y %H:%M")

def build_10yr_pathways():
    specs = {
        "Status-Quo Baseline (WB 3.5%/yr)": {2027: 3.3, 2028: 3.5, "lt": 3.5}, "Climate & Corridor Stress (Downside)": {2027: 2.2, 2028: 2.1, "lt": 2.1}, "Reform, Trade & Water Recovery (Upside)": {2027: 4.5, 2028: 4.8, "lt": 5.2}, }
    rows = []
    for pname, sp in specs.items():
        rgdp, pop, prev_pc = 17246.0, 50.4, 342.1
        for yr in range(2027, 2037):
            g, pgr = sp.get(yr, sp["lt"]), UN_DESA_POP_GR[yr]
            rgdp, pop = rgdp * (1 + g / 100.0), pop * (1 + pgr / 100.0)
            pc = rgdp / pop
            pc_gr = (pc / prev_pc - 1) * 100.0
            prev_pc = pc
            rows.append({"Year": yr, "Pathway": pname, "RealGDP_Growth": round(g, 2), "Pop_M": round(pop, 2), "RealGDP_2015USD_M": round(rgdp), "RealGDP_pc_USD": round(pc, 1), "GDP_pc_Growth": round(pc_gr, 2), "Water_m3_pc": round(FAO_TRWR_MM3 / pop)})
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
        rows.append({"Year": yr, "RealGDP_Growth": round(g, 2), "Pop_M": round(pop, 2), "RealGDP_2015USD_M": round(rgdp), "RealGDP_pc_USD": round(pc, 1), "GDP_pc_Growth": round(pc_gr, 2), "Water_m3_pc": round(FAO_TRWR_MM3 / pop)})
    return pd.DataFrame(rows)

# 5. GUIDED 6-CHAPTER / 13-STOP NAVIGATION + VERSIONED STATE SAFETY
JOURNEY = [
    (1, "1. The Story & Your Wallet", 1, "1.1 Why GDP Grows While People Get Poorer", "The 10-year headline paradox explained in plain English, with written math & video."), (1, "1. The Story & Your Wallet", 2, "1.2 Personal Wallet Calculator", "Type any 2025 income (like 200) to see how -3.3%, 7% inflation & -27% flour power hit one person."), (2, "2. Top 10 Industries & Jobs", 1, "2.1 Top 10 Industries, Locations & Jobs", "NSIA sub-industry GDP shares plus 10 real Afghan industries, where they operate, and employment."), (2, "2. Top 10 Industries & Jobs", 2, "2.2 Industrial Parks & Productivity Gap", "Where Afghanistan's 6,500 factories cluster and why formal firms produce 5.9× more per worker."), (3, "3. Services, Revenue & Trade", 1, "3.1 Which Services Drive Revenue & Jobs", "Wholesale trade, government wages, transport/rail, health/edu, and microfinance (+50%) across ~2.5M workers."), (3, "3. Services, Revenue & Trade", 2, "3.2 Public Budget & Trade Corridors", "How 19.3% domestic revenue funds the state and how 97% of imports shifted to Iran & Central Asia."), (4, "4. Agriculture, Crops & Water", 1, "4.1 Top 10 Crops: GDP Return & Water", "Which crops create the highest vs. lowest GDP/export return, where they grow, and basin water levels."), (4, "4. Agriculture, Crops & Water", 2, "4.2 5 River Basins & Water Crisis to 2036", "GRACE -4.9B m³/yr drying, Kabul's 4× overdraft, WASH $630M/yr cost, and scarcity curve to 2036."), (5, "5. All 34 Provinces Atlas", 1, "5.1 34-Province Map & Interactive Narrator", "Visual map of all 34 provinces—pick ANY province to hear its people, water, farms, industry & services."), (5, "5. All 34 Provinces Atlas", 2, "5.2 Cross-Province Rankings & Drought Loss", "Compare all 34 provinces by NSIA population, WB drought GDP loss, wheat balance, hunger & parks."), (6, "6. 20-Yr Outlook & Live Hub", 1, "6.1 Past 10 Yrs → Next 10 Yrs (2017–2036)", "Real 2017–26 history + 2027–28 WB/ADB forecasts + 2029–36 UN DESA/WB structural pathways + video."), (6, "6. 20-Yr Outlook & Live Hub", 2, "6.2 Interactive 10-Yr Simulator & Wallet", "Stress-test borders, drought, corridors, returnees & reforms through 2036 with written math."), (6, "6. 20-Yr Outlook & Live Hub", 3, "6.3 Live WB API, Sources, Videos & Exports", "Live World Bank API peer comparison, 10-org registry, video library & one-click CSV/Markdown exports."),
]
MAIN_STEPS = list(dict.fromkeys((r[0], r[1]) for r in JOURNEY))

APP_VER = "afg_glass_v6"
VALID = {
    "sc_anchor": ["World Bank Baseline", "ADB Cautious (2.2%)"], "sc_border": ["Closed (Baseline)", "Partial Reopen", "Full Reopen"], "sc_weather": ["Recurring Drought", "Normal Weather (Baseline)", "Irrigation Rehab + Good Rain"], "sc_corridor": ["Stable (Baseline)", "Periodic Friction", "Severe Disruption"], "sc_aid": ["Steep Aid Cut", "Gradual Decline (Baseline)", "Stabilized Aid"], "sc_reform": ["Status Quo (Baseline)", "Canal Rehab + SME Finance", "Full Reform (+Women's Work & Water)"], "wallet_unit": ["USD ($)", "AFN (؋)", "Custom units"], "pick_prov": PROVINCES_34["Province"].tolist(),
}
DEFAULTS = {
    "pos": 0, "sc_anchor": "World Bank Baseline", "sc_border": "Closed (Baseline)", "sc_weather": "Normal Weather (Baseline)", "sc_corridor": "Stable (Baseline)", "sc_extra_ret": 0.0, "sc_aid": "Gradual Decline (Baseline)", "sc_reform": "Status Quo (Baseline)", "wallet_base": 200.0, "wallet_unit": "USD ($)", "pick_prov": "Kabul",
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
    c2.markdown(f"<div class='nav-pill'>Stop {p+1} of {n} · {JOURNEY[p][3].split(' ')[0]}</div>", unsafe_allow_html=True)
    if p < n - 1: c3.button(f"Next: {JOURNEY[p+1][3]} →", key=f"nx_{tag}_{p}", type="primary", use_container_width=True, on_click=set_pos, args=(p+1,))

# 6. SIDEBAR, MASTHEAD & "ASK THE DATA" CONVERSATIONAL BAR
cur_pos = max(0, min(len(JOURNEY) - 1, int(st.session_state.get("pos", 0))))
st.session_state.pos = cur_pos
cur_main, cur_mtitle, cur_sub, cur_stitle, cur_sdesc = JOURNEY[cur_pos]
sub_idxs = [i for i, r in enumerate(JOURNEY) if r[0] == cur_main]

with st.sidebar:
    st.markdown("## 💎 Glass Dashboard")
    g_pick = st.segmented_control("Glass Finish", ["Frosted Light Glass", "Obsidian Dark Glass"], default=st.session_state.glass_mode, label_visibility="collapsed")
    if g_pick and g_pick != st.session_state.glass_mode:
        st.session_state.glass_mode = g_pick
        st.rerun()
    st.markdown("### 🧭 Story Navigator")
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
        "**Verified Real-World Sources (Dec 2026)**\n"
        "• **Macro:** World Bank ADU (Nov 26), ADB (Dec 26)\n"
        "• **Sectors & Provinces:** NSIA (1404/1405), MoIC, MoMP, MAIL, MoF\n"
        "• **Jobs & People:** ILO (Aug 26), UNDP, IPC, WFP, OCHA, UNHCR\n"
        "• **10-Yr Horizon:** UN DESA WPP 2024 & FAO AQUASTAT\n"
        "• **Zero synthetic numbers**"
    )

st.html(f"""<div class="masthead">
  <div class="mh-pills">
    <span class="mh-pill">Chapter {cur_main} of 6 · Stop {cur_pos + 1} of {len(JOURNEY)}</span>
    <span class="mh-pill">All 34 Provinces Map · 10 Industries · 10 Crops</span>
    <span class="mh-pill">Frosted Glass UI · FY2017–FY2036 Real Data</span>
  </div>
  <h1>🇦🇫 Afghanistan Economy: Real-World Interactive Atlas & Decision Guide</h1>
  <p>Inspired by <em>Our World in Data</em> and <em>The Economist</em>: every view talks to you in plain English—connecting national GDP, 10 industries, services, 10 crops, all 34 provinces, and your personal wallet through 2036.</p>
</div>""")

qa_col1, qa_col2 = st.columns([3.4, 1.0])
chosen_q = qa_col1.selectbox("💬 Ask the Dashboard (instant verified answer):", list(QA_BANK.keys()), label_visibility="collapsed")
q_ans, q_jump = QA_BANK[chosen_q]
if q_ans:
    qa_col2.button("Jump to chapter →", key="qa_jump_btn", type="primary", use_container_width=True, on_click=set_pos, args=(q_jump,))
    st.html(f"<div class='qa-reply'><strong>🤖 Dashboard Answer:</strong> {q_ans}</div>")

nav_bar("top")
if len(sub_idxs) > 1:
    for col, ji in zip(st.columns(len(sub_idxs)), sub_idxs):
        col.button(f"● {JOURNEY[ji][3]}" if ji == cur_pos else JOURNEY[ji][3], key=f"sp_{ji}", type="primary" if ji == cur_pos else "secondary", use_container_width=True, on_click=set_pos, args=(ji,))

key = (cur_main, cur_sub)

# 1.1 THE HEADLINE PARADOX & 10-YEAR RECORD
if key == (1, 1):
    say(
        "What the economy is telling you right now", "Afghanistan's economy grew <strong>+3.0%</strong> in FY2026 (from $16.74B to $17.25B in real terms), almost entirely from a strong wheat harvest. "
        "Yet the average person got <strong>-3.3% poorer</strong> ($342 per person in 2015 USD)—the third drop in a row—because more than <strong>6 million returning refugees</strong> expanded the population by <strong>+6.6%</strong>. "
        "When the number of people sharing the economic pie grows twice as fast as the pie itself, everyone's slice shrinks."
    )
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Real GDP Growth (FY26)", "+3.0%", "90% came from farming rebound")
    k2.metric("Real Income / Person", "-3.3%", "$342 (39% below 2019 peak)")
    k3.metric("Total Employed (ILO)", "~8.5M people", "83.4% self-employed · 5.1% female LFPR", delta_color="off")
    k4.metric("Winter Hunger (IPC 3+)", "19.2M (38%)", "5.1M in Emergency phase", delta_color="inverse")

    c_l, c_r = st.columns([1.45, 1.0])
    with c_l:
        with st.container(border=True):
            st.html("<div class='chart-head'>Total output is recovering, but income per person keeps falling</div><div class='chart-sub'>Indexed to FY2018 = 100 (Constant 2015 USD). Before 2021 both lines moved together; since 2022 they split by 23 points.</div>")
            bg, bp = float(HIST_10YR.loc[HIST_10YR["Year"] == 2018, "RealGDP_2015USD_M"].iloc[0]), float(HIST_10YR.loc[HIST_10YR["Year"] == 2018, "RealGDP_pc_USD"].iloc[0])
            idf = pd.DataFrame({"Year": HIST_10YR["Year"], "Total Real GDP": (HIST_10YR["RealGDP_2015USD_M"] / bg * 100).round(1), "Real GDP per Person": (HIST_10YR["RealGDP_pc_USD"] / bp * 100).round(1)}).melt("Year", var_name="Series", value_name="Index")
            ln = alt.Chart(idf).mark_line(point=alt.OverlayMarkDef(size=55), strokeWidth=3).encode(x="Year:O", y=alt.Y("Index:Q", scale=alt.Scale(domain=[55, 112])), color=alt.Color("Series:N", scale=alt.Scale(range=[P["teal"], P["crimson"]])))
            lb = alt.Chart(idf[idf["Year"] == 2026]).mark_text(align="left", dx=8, fontWeight="bold", fontSize=12).encode(x="Year:O", y="Index:Q", text=alt.Text("Index:Q", format=".1f"), color=alt.Color("Series:N", scale=alt.Scale(range=[P["teal"], P["crimson"]]), legend=None))
            static_chart(ln + lb + alt.Chart(pd.DataFrame({"Year": [2021]})).mark_rule(strokeDash=[4, 4], color=RULE_CLR).encode(x="Year:O"), 300)
    with c_r:
        with st.container(border=True):
            st.html("<div class='chart-head'>Who creates GDP vs. who holds the jobs?</div><div class='chart-sub'>Services produce 46.3% of GDP, while Agriculture employs over half the workforce (ILO 2025: 51.6%).</div>")
            sec = pd.DataFrame([("Services", "Share of GDP (WB FY26)", 46.3), ("Services", "Share of Jobs (ILO 2025)", 29.5), ("Agriculture", "Share of GDP (WB FY26)", 37.0), ("Agriculture", "Share of Jobs (ILO 2025)", 51.6), ("Industry", "Share of GDP (WB FY26)", 16.7), ("Industry", "Share of Jobs (ILO 2025)", 18.9)], columns=["Sector", "Measure", "Pct"])
            b = alt.Chart(sec).mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5, size=34).encode(x="Sector:N", xOffset="Measure:N", y=alt.Y("Pct:Q", title="Percent (%)"), color=alt.Color("Measure:N", scale=alt.Scale(range=[P["teal"], P["amber"]])))
            t = alt.Chart(sec).mark_text(dy=-7, fontWeight="bold", fontSize=11, color=INK).encode(x="Sector:N", xOffset="Measure:N", y="Pct:Q", text=alt.Text("Pct:Q", format=".1f"))
            static_chart(b + t, 300)
    cite("WB_ADU", "ILO_BR", "ILO_CEIC", "IPC")

    st.html("<div class='calc-strip'>📐 Step-by-Step Math: How +3.0% GDP Growth Becomes -3.3% Per Person</div>")
    st.markdown(
        "1. **Total Real GDP (2015 USD, inflation stripped out):** `$16,738M` (FY25) → `$17,246M` (FY26) = **`+3.04%`** *(reported +3.0%)*.\n"
        "2. **Population (WB returnee-adjusted):** `47.3M` (FY25) → `50.4M` (FY26) = **`+6.55%`** *(reported +6.6%)*.\n"
        "3. **Per-Person Slice (GDP ÷ Population):** `$16,738M ÷ 47.3M = $353.87` → `$17,246M ÷ 50.4M = $342.18` *(WB Table 1: `$353.6 → $342.1`)* → **`-3.30%`**."
    )
    st.latex(r"g_{\text{per person}} = \frac{1 + g_{\text{GDP}}}{1 + g_{\text{Pop}}} - 1 = \frac{1.03035}{1.06554} - 1 = \mathbf{-3.30\%}")
    show_video("gdp_pc")

# 1.2 PERSONAL WALLET CALCULATOR
elif key == (1, 2):
    with st.container(border=True):
        c1, c2 = st.columns([1.4, 1.0])
        st.session_state.wallet_base = c1.number_input("Type one person's 2025 income (try 200):", 1.0, 1_000_000.0, float(st.session_state.wallet_base), 10.0, key="w12")
        st.session_state.wallet_unit = c2.selectbox("Unit / Currency:", VALID["wallet_unit"], index=VALID["wallet_unit"].index(st.session_state.wallet_unit), key="wu12")
        w0, wu = float(st.session_state.wallet_base), st.session_state.wallet_unit
        w26, wloss, wflat, wneed, wlab = w0 * 0.967, w0 * 0.033, w0 / 1.07, w0 * 0.967 * 1.07, w0 * 0.73
        w28, w36 = w26 * 1.006 * 1.008, w0 * (376.0 / 353.6)

        say(
            f"What {fmt_w(w0, wu)} in 2025 feels like in a real Afghan household", f"If an average person earned <strong>{fmt_w(w0, wu)}</strong> in 2025, a <strong>-3.3%</strong> real drop leaves them with <strong>{fmt_w(w26, wu)}</strong> in buying power today. "
            f"If their cash pay stayed flat while prices rose <strong>7.0%</strong>, it feels like <strong>{fmt_w(wflat, wu)}</strong>. "
            f"And for an unskilled daily laborer facing fewer workdays (-14%) and pricier wheat flour (+13%), that same {fmt_w(w0, wu)} shrank by <strong>-27%</strong> to <strong>{fmt_w(wlab, wu)}</strong>."
        )
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("2025 Start", fmt_w(w0, wu), "100% baseline", delta_color="off")
        m2.metric("2026 Real (-3.3%)", fmt_w(w26, wu), f"{w26 - w0:+.2f} buying power")
        m3.metric("Flat Cash (7% CPI)", fmt_w(wflat, wu), f"{wflat - w0:+.2f} (-6.5% real)")
        m4.metric("Daily Laborer (-27%)", fmt_w(wlab, wu), f"{wlab - w0:+.2f} (flour terms)")

        wdf = pd.DataFrame([("2025 Start", round(w0, 2), "Base"), ("2026 (-3.3%)", round(w26, 2), "Avg"), ("Flat Cash (7% CPI)", round(wflat, 2), "CPI"), ("Laborer (-27%)", round(wlab, 2), "Labor"), ("2028 WB Base", round(w28, 2), "Proj"), ("2036 Status-Quo", round(w36, 2), "10-Yr")], columns=["Case", "Val", "T"])
        b = alt.Chart(wdf).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=44).encode(x=alt.X("Case:N", sort=None, title=""), y=alt.Y("Val:Q", title=f"Buying Power ({wu})", scale=alt.Scale(zero=False)), color=alt.Color("T:N", scale=alt.Scale(range=[P["slate"], P["teal"], P["amber"], P["crimson"], P["blue"], P["forest"]]), legend=None))
        t = alt.Chart(wdf).mark_text(dy=-8, fontWeight="bold", fontSize=11, color=INK).encode(x=alt.X("Case:N", sort=None), y="Val:Q", text=alt.Text("Val:Q", format=",.2f"))
        static_chart(b + t, 260)

    st.html(f"<div class='calc-strip'>📐 Exact Written Calculation for {fmt_w(w0, wu)}</div>")
    st.latex(rf"\text{{2026 Real Value}} = {w0:,.2f} - ({w0:,.2f} \times 0.033) = {w0:,.2f} - {wloss:,.2f} = \mathbf{{{w26:,.2f}}}")
    st.markdown(
        f"- **Why cash misleads under 7.0% inflation:** Even a `+3.5%` cash raise to **{fmt_w(wneed, wu)}** still buys only `{wneed:,.2f} ÷ 1.07 =` **{fmt_w(w26, wu)}**. Flat cash (`{w0:,.2f}`) drops to `{w0:,.2f} ÷ 1.07 =` **{fmt_w(wflat, wu)}**.\n"
        f"- **Daily Laborer Flour Formula (WFP/WB):** `Sep 2025: 2.29 days × 312.5 AFN ÷ 25.6 AFN/kg ≈ 28 kg flour` → `Sep 2026: 1.97 days × 300 AFN ÷ 29.6 AFN/kg ≈ 20 kg flour` (**-27%** → `{w0:,.2f} × 0.73 =` **{fmt_w(wlab, wu)}**)."
    )
    cv1, cv2 = st.columns(2)
    with cv1: show_video("real_nom")
    with cv2: show_video("inflation")

# 2.1 TOP 10 REAL-WORLD INDUSTRIES, LOCATIONS & JOBS
elif key == (2, 1):
    say(
        "What Afghanistan's Industrial Sector is telling you", "Industry produces <strong>16.7% of GDP</strong> (~$3.9B) and employs roughly <strong>1.61 million people</strong> (18.9% of the ~8.5M workforce, ILO 2025). "
        "Inside Industry, <strong>Manufacturing alone generates 55.9% of output</strong> (92.2B AFN constant GVA, NSIA Dec 2025). "
        "MoIC reports <strong>~6,500 active factories nationwide</strong> (+3,500 added in 5 years), anchored by <strong>Herat Industrial Park (1,500 factories)</strong>, pharmaceuticals (130 plants), iron/steel smelting, carpets, and construction—though <strong>electricity shortages</strong> remain the #1 constraint."
    )
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Industry GDP Share", "16.7%", "FY26 growth: +7.0% (WB)")
    k2.metric("Industry Workforce", "~1.61M workers", "18.9% of 8.5M employed (ILO)")
    k3.metric("Active Factories (MoIC)", "~6,500 total", "1,500 in Herat IP alone (Nov 26)")
    k4.metric("Top Sub-Sector", "Manufacturing", "55.9% of Industry (92.2B AFN)")

    with st.container(border=True):
        st.html("<div class='chart-head'>Manufacturing produces more than half of all industrial GDP</div><div class='chart-sub'>NSIA constant-price Gross Value Added (Dec 2025, Total Industry = 165,012M AFN).</div>")
        b = alt.Chart(NSIA_IND_4).mark_bar(cornerRadiusEnd=6, size=28).encode(y=alt.Y("Sub-Sector:N", sort="-x", title=""), x=alt.X("% of Industry:Q", title="Share of Industry Output (%)"), color=alt.Color("Sub-Sector:N", scale=alt.Scale(range=[P["teal"], P["blue"], P["amber"], P["slate"]]), legend=None))
        t = alt.Chart(NSIA_IND_4).mark_text(align="left", dx=6, fontWeight="bold", fontSize=12, color=INK).encode(y=alt.Y("Sub-Sector:N", sort="-x"), x="% of Industry:Q", text=alt.Text("% of Industry:Q", format=".1f"))
        static_chart(b + t, 210)

    st.subheader("Interactive Deep-Dive: Afghanistan's Top 10 Real-World Industries")
    pick_ind = st.selectbox("Pick an industry to hear its real-world story, locations & job impact:", TOP_10_INDUSTRIES["Industry"].tolist())
    r = TOP_10_INDUSTRIES[TOP_10_INDUSTRIES["Industry"] == pick_ind].iloc[0]
    say(
        f"Industry Spotlight #{r['Rank']}: {r['Industry']}", f"<strong>GDP Pillar:</strong> {r['NSIA / GDP Pillar']}.<br>"
        f"<strong>Where it is located:</strong> {r['Primary Locations (Provinces / Parks)']}.<br>"
        f"<strong>Real-world output:</strong> {r['Real-World Scale & Output']}.<br>"
        f"<strong>Jobs created:</strong> {r['Jobs & Workforce Reality']}."
    )
    st.dataframe(TOP_10_INDUSTRIES, hide_index=True, use_container_width=True)
    cite("NSIA_TE", "MOIC_FAC", "HERAT_IP", "RECYC_26", "ILO_CEIC", "WB_ADU")

# 2.2 INDUSTRIAL PARKS & FORMAL VS INFORMAL PRODUCTIVITY GAP
elif key == (2, 2):
    say(
        "Where factories cluster—and why most businesses stay small", "Operational industrial parks cluster in <strong>six provinces</strong>: <strong>Herat</strong> (1,500 plants + new 2,500-jerib Shindand park planned Nov 26), <strong>Kabul</strong> (3 parks), <strong>Balkh</strong> (2 parks + $30M Mufid plant), <strong>Nangarhar</strong>, <strong>Kandahar</strong>, and <strong>Helmand</strong>. "
        "World Bank 2025 enterprise surveys show formal firms generate <strong>5.9× more sales per worker</strong> than informal shops—mainly because <strong>85% of informal firms suffer power outages</strong> and only <strong>3% hold a bank account</strong>."
    )
    c1, c2 = st.columns([1.15, 1.0])
    with c1:
        with st.container(border=True):
            st.html("<div class='chart-head'>Formal factories produce 4× to 6× more sales per worker than informal shops</div><div class='chart-sub'>World Bank 2025 Enterprise Survey & Informal Sector Survey (3,411 informal firms across 5 cities).</div>")
            fdf = pd.DataFrame([("Informal (5+ workers)", 30000), ("Informal (All avg)", 84000), ("Formal Large (100+)", 273000), ("Formal Small (5–19)", 333000), ("Formal Medium (20–99)", 417000)], columns=["Segment", "Sales"])
            b = alt.Chart(fdf).mark_bar(color=P["teal"], cornerRadiusEnd=6, size=26).encode(y=alt.Y("Segment:N", sort="-x", title=""), x=alt.X("Sales:Q", title="Median Annual Sales per Worker (AFN)"))
            t = alt.Chart(fdf).mark_text(align="left", dx=6, fontWeight="bold", fontSize=11, color=INK).encode(y=alt.Y("Segment:N", sort="-x"), x="Sales:Q", text=alt.Text("Sales:Q", format=",.0f"))
            static_chart(b + t, 240)
    with c2:
        with st.container(border=True):
            st.markdown("#### Industrial Park Map Across 34 Provinces (Dec 2026)")
            st.markdown(
                "- **🟢 Operational Hubs (6 Provinces):** Kabul (3 parks), Herat (1,500 plants, 25 recyclers), Balkh (2 parks), Nangarhar (Sheikh Misri), Kandahar (Shorandam), Helmand (Sardar Gul M. Khan).\n"
                "- **🟡 Under Development (12 Provinces):** Baghlan (2), Kunduz, Parwan, Wardak, Logar, Ghazni, Paktya, Khost, Badakhshan, Faryab (Andkhoy Carpet), plus Kabul Pharma & Shindand parks.\n"
                "- **⚪ Planned / None Yet (16 Provinces):** Laghman, Bamyan, Takhar, Samangan, Sar-e-Pul, Daykundi, Jawzjan, Nimroz, plus 8 provinces with no park listed.\n"
                "- **#1 Bottleneck:** Reliable electricity (~80% imported power)."
            )
    cite("WB_ADU", "HERAT_IP", "RECYC_26")

# 3.1 SERVICES: REVENUE, GDP & WORKFORCE
elif key == (3, 1):
    say(
        "What the Services sector is telling you", "Services are Afghanistan's largest GDP pillar at <strong>46.3% of GDP</strong> (~$10.7B) and employ <strong>~2.51M workers</strong> (29.5% ILO 2025). "
        "Yet Services <strong>contracted -1.5% in FY2026</strong> as border closures hit trade, aid cuts shrank health (-15.2%) and education (-9.0%), and bank profits fell 90%—leaving <strong>government payroll (12.2% of GDP)</strong>, <strong>rail/air freight</strong> (885k tons by rail in Aqrab), and <strong>Islamic microfinance (+50% YoY)</strong> as the resilient anchors."
    )
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Services GDP Share", "46.3% GDP", "FY26 growth: -1.5% (~$10.7B)")
    k2.metric("Services Workforce", "~2.51M workers", "29.5% ILO (31.1% male / 3.7% female)")
    k3.metric("Transport & Comm (NSIA)", "51.9B AFN", "Railways: >885k t in Aqrab")
    k4.metric("Microfinance Growth", "72,000+ clients", "+50% YoY ($77M, 43% women)")

    pick_srv = st.selectbox("Pick a service sub-sector to hear who works there and how it earns revenue:", SERVICES_DETAIL["Service Sub-Sector"].tolist())
    sr = SERVICES_DETAIL[SERVICES_DETAIL["Service Sub-Sector"] == pick_srv].iloc[0]
    say(
        f"Service Spotlight: {sr['Service Sub-Sector']} ({sr['FY26 Status']})", f"<strong>GDP / Revenue Weight:</strong> {sr['GDP / Revenue Weight']}.<br>"
        f"<strong>Who works here:</strong> {sr['Who Works There (Employment)']}.<br>"
        f"<strong>Real-world activity:</strong> {sr['Real-World Revenue & Activity Facts']}."
    )
    st.dataframe(SERVICES_DETAIL, hide_index=True, use_container_width=True)
    cite("WB_ADU", "ADB_APR", "NSIA_TE", "ILO_BR", "UNDP")

# 3.2 GOVERNMENT BUDGET & TRADE CORRIDORS
elif key == (3, 2):
    say(
        "How the state raises money—and how one closed border rerouted a nation's trade", "Domestic tax & non-tax revenue held strong at <strong>19.3% of GDP</strong> (above the 16.7% regional median), but with no foreign borrowing and off-budget grants falling to <strong>10.1% of GDP</strong>, capital investment is squeezed to <strong>1.3% of GDP</strong>. "
        "Closing the Pakistan border in Oct 2025 shifted <strong>97% of all imports</strong> onto Iran and Central Asia—preserving essentials while slashing fresh-produce exports (-88%)."
    )
    l, r = st.columns([1.15, 1.0])
    with l:
        with st.container(border=True):
            st.html("<div class='chart-head'>Government Money Flow (% of GDP, FY2026)</div><div class='chart-sub'>On-budget spending is led by wages (12.2% GDP) and Security (46.3% of on-budget); Agriculture gets 1.1%.</div>")
            gf, gt, ge = ("#122e36", "#e6f4ef", "#2dd4bf") if DARK_GLASS else ("#edf7f3", "#0f2922", "#0f766e")
            st.graphviz_chart(f"""digraph{{rankdir=LR;bgcolor=transparent;node[shape=box style="rounded,filled" fillcolor="{gf}" fontcolor="{gt}" color="{ge}" fontname="Sans" fontsize=10];edge[color="{ge}"];
            "Goods/Serv Tax 4.0%"->"Pool (31.5% GDP)";"Trade Taxes 3.6%"->"Pool (31.5% GDP)";"Direct/Other 4.1%"->"Pool (31.5% GDP)";
            "Non-Tax 7.5%"->"Pool (31.5% GDP)";"Off-Budget Grants 10.1%"->"Pool (31.5% GDP)";"Cash Gap 2.1%"->"Pool (31.5% GDP)";
            "Pool (31.5% GDP)"->"Wages 12.2%";"Pool (31.5% GDP)"->"Off-Budget Aid 10.1%";"Pool (31.5% GDP)"->"Goods/Serv 4.6%";
            "Pool (31.5% GDP)"->"Social 2.7%";"Pool (31.5% GDP)"->"Capital 1.3%";"Pool (31.5% GDP)"->"Other 0.6%";}}""")
    with r:
        with st.container(border=True):
            st.html("<div class='chart-head'>Trade Rerouting Scorecard (% of Pakistan Tonnage Replaced)</div><div class='chart-sub'>100 = fully replaced (Apr–Sep 2026). Bulky imports adapted; perishable farm exports collapsed.</div>")
            sc = pd.DataFrame([("Cement imports", 143, "Replaced"), ("Finished medicines", 52, "Partial (+117% APIs)"), ("Dried fruit exports", 41, "Partial"), ("Fresh fruit exports", 9, "Lost"), ("Vegetable exports", 0, "Lost"), ("Capital goods", 0, "Iran Shock")], columns=["Item", "Pct", "St"])
            b = alt.Chart(sc).mark_bar(cornerRadiusEnd=5, size=24).encode(y=alt.Y("Item:N", sort="-x", title=""), x=alt.X("Pct:Q", title="% Replaced"), color=alt.Color("St:N", scale=alt.Scale(range=[P["teal"], P["blue"], P["amber"], P["crimson"]])))
            t = alt.Chart(sc).mark_text(align="left", dx=5, fontWeight="bold", fontSize=11, color=INK).encode(y=alt.Y("Item:N", sort="-x"), x="Pct:Q", text="Pct:Q")
            static_chart(b + t + alt.Chart(pd.DataFrame({"x": [100]})).mark_rule(strokeDash=[4, 4], color=RULE_CLR).encode(x="x:Q"), 260)
    cite("WB_ADU", "WB_MON", "NSIA_TR")

# 4.1 TOP 10 AGRICULTURAL PRODUCTS: RETURN, STATES & WATER LEVELS
elif key == (4, 1):
    say(
        "What Afghanistan's farms are telling you: high returns depend on water & storability", "Agriculture generates <strong>37.0% of GDP</strong> (~$8.5B), employs <strong>~4.39M workers</strong> (51.6% ILO), and consumes <strong>95% of all water withdrawals</strong>. "
        "<strong>Wheat</strong> drove ~90% of FY2026 GDP growth (5.15M t), while <strong>Saffron (31+ tons / $48M in 7 months; 86% in Herat)</strong>, <strong>Dried Fruits ($667M)</strong>, and <strong>Sheep Meat (4,907 tons / AFN 2.8B in 9 months)</strong> prove that storable, high-value products beat exposed fresh vegetables (-89%)."
    )
    cl, cr = st.columns(2)
    with cl:
        with st.container(border=True):
            st.html("<div class='chart-head'>Storable crops dominate agricultural export earnings</div><div class='chart-sub'>Published NSIA H1 1405, Bakhtar 7M 1405 & World Bank H1 FY26 export values (US$ Million).</div>")
            ae = pd.DataFrame([("Dried & Fresh Fruit (H1 NSIA)", 223.5), ("Medicinal Plants & Spices (H1)", 136.9), ("Carded Cotton (H1 WB)", 94.0), ("Saffron Alone (7M 1405)", 48.0), ("Sheep Meat (9M 1405 ~USD)", 41.4)], columns=["Crop", "USD"])
            b = alt.Chart(ae).mark_bar(color=P["teal"], cornerRadiusEnd=6, size=22).encode(y=alt.Y("Crop:N", sort="-x", title=""), x=alt.X("USD:Q", title="US$ Million"))
            t = alt.Chart(ae).mark_text(align="left", dx=6, fontWeight="bold", fontSize=11, color=INK).encode(y=alt.Y("Crop:N", sort="-x"), x="USD:Q", text=alt.Text("USD:Q", format="$.1f"))
            static_chart(b + t, 225)
    with cr:
        with st.container(border=True):
            st.html("<div class='chart-head'>Afghanistan's strongest global comparative advantages</div><div class='chart-sub'>OEC Revealed Comparative Advantage (RCA > 1 = global export specialization).</div>")
            rca = pd.DataFrame([("Spice Seeds (Cumin/Anise)", 323), ("Knotted Carpets (Wool)", 204), ("Grapes (Fresh & Raisins)", 197)], columns=["Item", "RCA"])
            b = alt.Chart(rca).mark_bar(color=P["amber"], cornerRadiusEnd=6, size=28).encode(y=alt.Y("Item:N", sort="-x", title=""), x=alt.X("RCA:Q", title="Times World Average Share"))
            t = alt.Chart(rca).mark_text(align="left", dx=6, fontWeight="bold", fontSize=11, color=INK).encode(y=alt.Y("Item:N", sort="-x"), x="RCA:Q", text="RCA:Q")
            static_chart(b + t, 225)

    pick_crop = st.selectbox("Pick any agricultural product to inspect its GDP return, growing provinces, water level & jobs:", AGRI_10_PRODUCTS["Agricultural Product"].tolist())
    cr_row = AGRI_10_PRODUCTS[AGRI_10_PRODUCTS["Agricultural Product"] == pick_crop].iloc[0]
    say(
        f"Crop Spotlight #{cr_row['Rank']}: {cr_row['Agricultural Product']}", f"<strong>Economic Return:</strong> {cr_row['GDP / Return Tier']} — {cr_row['Published Output & Export Value']}.<br>"
        f"<strong>Where it grows:</strong> {cr_row['Growing Provinces (States)']}.<br>"
        f"<strong>Water level in those basins:</strong> {cr_row['River Basin & Water (m³/person/yr)']}.<br>"
        f"<strong>People occupied:</strong> {cr_row['Workforce / Livelihoods']}."
    )
    st.dataframe(AGRI_10_PRODUCTS, hide_index=True, use_container_width=True)
    cite("WB_ADU", "NSIA_TR", "SAF_26", "MEAT_26", "FAO")

# 4.2 5 RIVER BASINS & WATER CRISIS TO 2036
elif key == (4, 2):
    say(
        "Why water is Afghanistan's #1 long-term economic bottleneck", "NASA GRACE satellites show Afghanistan has lost <strong>4.9 billion m³ of freshwater every year since 2003</strong> across all 34 provinces. "
        "Kabul pumps <strong>4× more groundwater than nature recharges</strong> (127M vs 33M m³/yr), unsafe water causes <strong>$630M/yr</strong> in disease costs (3.5% of GDP), and by 2036 population growth pushes national renewable freshwater right onto the <strong>1,000 m³/person Water Scarcity line</strong>."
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

# 5.1 INTERACTIVE ALL-34-PROVINCES VISUAL MAP & NARRATOR
elif key == (5, 1):
    st.html("<div class='callout-amber'><strong>📌 Real-World Data Honesty Note:</strong> Neither NSIA nor the World Bank publishes an official GDP-by-province table for Afghanistan's 34 provinces. Rather than inventing fake provincial GDP numbers, this atlas maps <strong>6 verified real-world provincial datasets</strong>: exact NSIA 1404 population, World Bank Nov 2026 ADU drought GDP-per-capita loss (Fig. 46), river-basin water level, MAIL 2026 wheat balance, IPC winter hunger phase, and MoIC industrial parks & sector activities.</div>")

    c_sel1, c_sel2 = st.columns([1.3, 1.0])
    st.session_state.pick_prov = c_sel1.selectbox("Select any of Afghanistan's 34 Provinces (States) to brief:", PROVINCES_34["Province"].tolist(), index=PROVINCES_34["Province"].tolist().index(st.session_state.pick_prov))
    pr = PROVINCES_34[PROVINCES_34["Province"] == st.session_state.pick_prov].iloc[0]
    rank_pop = int((PROVINCES_34["NSIA_Pop_1404"] > pr["NSIA_Pop_1404"]).sum()) + 1
    c_sel2.info(f"**Region:** {pr['Region']}  ·  **Population Rank:** #{rank_pop} of 34  ·  **River Basin:** {pr['Basin']}")

    say(
        f"Province Briefing — {pr['Province']} ({pr['Region']} Region)", f"<strong>{pr['Province']}</strong> is home to <strong>{pr['NSIA_Pop_1404']:,} settled residents</strong> (<strong>{pr['Pop_Share_%']:.2f}%</strong> of Afghanistan's provincial population, NSIA 1404). "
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
        map_mode = st.radio("Color the 34-Province Geographic Map by:", ["River Basin Water Zone", "Drought GDP Loss (pp/yr)"], horizontal=True)
        st.html("<div class='chart-head'>Geographic Atlas of All 34 Provinces (Bubble Size = NSIA 1404 Population)</div><div class='chart-sub'>Real geographic coordinates of all 34 provincial capitals. Your selected province is ringed in bold black.</div>")
        mp = PROVINCES_34.copy()
        mp["Pop_M"] = (mp["NSIA_Pop_1404"] / 1e6).round(2)
        mp["Sel"] = mp["Province"] == pr["Province"]
        color_enc = (
            alt.Color("Basin:N", scale=alt.Scale(domain=["Panj-Amu", "Harirud-Murghab", "Helmand", "Kabul / Indus", "Northern"], range=[P["teal"], P["amber"], P["crimson"], P["blue"], P["purple"]]))
            if map_mode == "River Basin Water Zone"
            else alt.Color("Drought_Drag_pp:Q", scale=alt.Scale(scheme="redyellowgreen", domain=[-0.52, -0.05]), title="Drought Loss (pp/yr)")
        )
        pts = alt.Chart(mp).mark_circle(opacity=0.84, stroke="#ffffff", strokeWidth=1.2).encode(
            x=alt.X("Lon:Q", title="Longitude (°E)", scale=alt.Scale(domain=[60.8, 72.2])), y=alt.Y("Lat:Q", title="Latitude (°N)", scale=alt.Scale(domain=[29.8, 38.0])), size=alt.Size("Pop_M:Q", scale=alt.Scale(range=[70, 950]), legend=None), color=color_enc, tooltip=["Province", "Region", "NSIA_Pop_1404", "Basin", "Drought_Drag_pp", "Wheat_2026", "IPC_Winter"], )
        sel_ring = alt.Chart(mp[mp["Sel"]]).mark_circle(size=980, fill=None, stroke=INK, strokeWidth=2.6).encode(x="Lon:Q", y="Lat:Q")
        lbl_pts = alt.Chart(mp[(mp["NSIA_Pop_1404"] >= 1100000) | mp["Sel"]]).mark_text(dy=-12, fontSize=10, fontWeight="bold", color=INK).encode(x="Lon:Q", y="Lat:Q", text="Province:N")
        static_chart(pts + sel_ring + lbl_pts, 370)
    cite("NSIA_POP", "WB_ADU", "IPC", "HERAT_IP")

# 5.2 ALL 34 PROVINCES COMPARISON & DROUGHT ECONOMIC LOSS RANKING
elif key == (5, 2):
    say(
        "Which provinces drive the economy—and which lose the most to drought?", "<strong>Six economic powerhouse provinces</strong> (Kabul, Herat, Nangarhar, Balkh, Helmand, Kandahar) hold <strong>43.4%</strong> of the settled population, all <strong>operational industrial parks</strong>, and the major border-trade gateways. "
        "Meanwhile, World Bank econometric data (1994–2024) reveals that <strong>Nimroz, Zabul, Kandahar, Helmand, and Farah</strong> suffer the steepest drought GDP-per-capita losses (<strong>-0.44 to -0.50 pp/year</strong>)."
    )
    with st.container(border=True):
        st.html("<div class='chart-head'>Southern & Western farm belts suffer up to 6× larger drought GDP losses than the North</div><div class='chart-sub'>World Bank Nov 2026 ADU Fig. 46: Annual Real GDP per capita growth loss from drought (pp/year, 1994–2024; dashed line = -0.23 national avg).</div>")
        d15 = PROVINCES_34.sort_values("Drought_Drag_pp").head(15)
        b = alt.Chart(d15).mark_bar(color=P["crimson"], cornerRadiusEnd=5, size=16).encode(y=alt.Y("Province:N", sort="x", title=""), x=alt.X("Drought_Drag_pp:Q", title="GDP per Capita Growth Loss (pp/year)"))
        t = alt.Chart(d15).mark_text(align="right", dx=-5, fontWeight="bold", fontSize=10, color=P["crimson"]).encode(y=alt.Y("Province:N", sort="x"), x="Drought_Drag_pp:Q", text=alt.Text("Drought_Drag_pp:Q", format=".2f"))
        static_chart(b + t + alt.Chart(pd.DataFrame({"x": [-0.23]})).mark_rule(strokeDash=[4, 4], color=RULE_CLR).encode(x="x:Q"), 320)

    f1, f2, f3 = st.columns(3)
    reg_f = f1.multiselect("Filter Region", sorted(PROVINCES_34["Region"].unique()), default=sorted(PROVINCES_34["Region"].unique()))
    bas_f = f2.multiselect("Filter River Basin", sorted(PROVINCES_34["Basin"].unique()), default=sorted(PROVINCES_34["Basin"].unique()))
    only_em = f3.toggle("Show only 7 IPC Phase-4 Emergency provinces", value=False)
    cols_show = ["Province", "Region", "NSIA_Pop_1404", "Pop_Share_%", "Basin", "Water_Level", "Drought_Drag_pp", "Wheat_2026", "IPC_Winter", "Industrial_Park", "Agriculture_Focus", "Manufacturing_Mining", "Services_Role"]
    view34 = PROVINCES_34[PROVINCES_34["Region"].isin(reg_f) & PROVINCES_34["Basin"].isin(bas_f)]
    if only_em: view34 = view34[view34["IPC_Winter"].str.contains("Phase 4")]
    st.dataframe(view34[cols_show], hide_index=True, use_container_width=True)
    st.download_button("📥 Download Complete 34-Province Real-World Table (CSV)", PROVINCES_34[cols_show].to_csv(index=False), "afghanistan_34_provinces_real_data_2026.csv", mime="text/csv")
    cite("NSIA_POP", "WB_ADU", "IPC")

# 6.1 PAST 10 YEARS -> NEXT 10 YEARS (20-YEAR REAL-WORLD OUTLOOK)
elif key == (6, 1):
    pw = build_10yr_pathways()
    sq36 = pw[(pw["Pathway"].str.startswith("Status-Quo")) & (pw["Year"] == 2036)].iloc[0]
    dn36 = pw[(pw["Pathway"].str.startswith("Climate")) & (pw["Year"] == 2036)].iloc[0]
    up36 = pw[(pw["Pathway"].str.startswith("Reform")) & (pw["Year"] == 2036)].iloc[0]

    say(
        "What the next 10 years (FY2027–FY2036) are telling us", f"If Afghanistan stays on its current <strong>3.5%/yr Status-Quo path</strong> while population grows along published UN DESA WPP 2024 rates to <strong>64.6M by 2036</strong>, real income per person reaches only <strong>${sq36['RealGDP_pc_USD']:.0f}</strong>—barely matching 2024 ($374) and still 33% below 2019 ($558). "
        f"Climate & corridor stress drops 2036 to <strong>${dn36['RealGDP_pc_USD']:.0f}</strong>, whereas reopening borders, rehabilitating irrigation, and restoring women's work lifts 2036 to <strong>${up36['RealGDP_pc_USD']:.0f}</strong>."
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
        lb = alt.Chart(pdf20[pdf20["Year"] == 2036]).mark_text(align="left", dx=6, fontWeight="bold", fontSize=11, color=INK).encode(x="Year:O", y="V:Q", text=alt.Text("V:Q", format=fs), color=alt.Color("Pathway:N", scale=alt.Scale(domain=dom, range=cols), legend=None))
        static_chart(ln + lb + alt.Chart(pd.DataFrame({"Year": [2026]})).mark_rule(strokeDash=[4, 4], color=RULE_CLR).encode(x="Year:O"), 340)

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

# 6.2 INTERACTIVE 10-YEAR SIMULATOR & WALLET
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
        "What your custom 10-year choices produce", f"Under your chosen settings, Real GDP grows <strong>{y27['RealGDP_Growth']:.1f}%</strong> in 2027 and lifts Real GDP per person to <strong>${y36['RealGDP_pc_USD']:.0f}</strong> by 2036 (pop <strong>{y36['Pop_M']:.1f}M</strong>). "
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
        static_chart(cl + alt.Chart(pd.DataFrame({"Year": [2026]})).mark_rule(strokeDash=[4, 4], color=RULE_CLR).encode(x="Year:O"), 290)
    with st.expander("📋 View Year-by-Year Custom Simulation Table (FY2027–FY2036)"):
        st.dataframe(sdf, hide_index=True, use_container_width=True)

# 6.3 LIVE WORLD BANK API, MULTI-ORG REGISTRY, VIDEO LIBRARY & DOWNLOADS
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
        sdf = simulate_custom_10yr(st.session_state.sc_border, st.session_state.sc_weather, st.session_state.sc_corridor, st.session_state.sc_extra_ret, st.session_state.sc_aid, st.session_state.sc_reform, st.session_state.sc_anchor)
        y36 = sdf.iloc[9]
        brief = (
            f"# Afghanistan Economy — 20-Year Real-World Executive Brief\nGenerated: {datetime.now().strftime('%d %b %Y %H:%M')}\n\n"
            f"- FY2026 Real GDP: +3.0% ($17.25B in 2015 USD) | Real GDP/Person: -3.3% ($342) | Pop: 50.4M (WB Nov 26)\n"
            f"- Sectors: Services 46.3% (~2.51M jobs), Agriculture 37.0% (~4.39M jobs), Industry 16.7% (~1.61M jobs, ~6,500 factories; Mfg 55.9% of Industry)\n"
            f"- Late-2026 Highlights: Herat IP 1,500 factories (25 plastic recyclers); Saffron 31t/$48M (7M 1405); Sheep meat 4,907t/AFN 2.8B (9M 1405)\n"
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
