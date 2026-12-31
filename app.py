# Afghanistan Economy Guided Decision Dashboard
# ---------------------------------------------
# Synthesizes 10 years of real-world data (FY2017-FY2026) from:
#   - World Bank (Afghanistan Development Update, Nov 2026 & Economic Monitor, Sep 2026)
#   - Asian Development Bank (ADO, Dec 2026)
#   - UNDP (Afghanistan Socioeconomic Review, May 2026)
#   - IPC (Acute Food Insecurity Analysis, Sep/Oct 2026)
#   - WFP (VAM Market Monitoring & Emergency Update, Dec 2026)
#   - OCHA (Humanitarian Needs & Response Plan 2027, Dec 2026)
#   - IOM & UNHCR (Operational Data Portal, Nov 2026)
#   - FAO / USDA / MAIL (Wheat & Cereal Balance, 2026)
#   - NSIA / Ministry of Economy / DAB (2026)
# Plus live World Bank Open Data API benchmarking & an interactive 2-year (FY2027-FY2028)
# data-driven forecast, Personal Wallet Calculator, and click-to-inspect step-by-step math.
#
# Run with:
#     streamlit run app.py

from datetime import datetime
import altair as alt
import numpy as np
import pandas as pd
import requests
import streamlit as st

# ---------------------------------------------------------------------------
# 1. PAGE CONFIG & CUSTOM STYLING
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Afghanistan Economy — Guided Decision Dashboard",
    page_icon="🇦🇫",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.html("""
<style>
.hero {
    background: linear-gradient(125deg, #092c26 0%, #145a47 55%, #1f7a5f 100%);
    color: #ffffff;
    border-radius: 18px;
    padding: 24px 28px;
    margin-bottom: 14px;
    box-shadow: 0 6px 20px rgba(9, 44, 38, 0.14);
}
.hero h1 { color: #ffffff; margin: 0; font-size: 1.95rem; line-height: 1.25; }
.hero p { margin: 8px 0 0; color: #e4f4ec; font-size: 1.03rem; line-height: 1.45; }
.step-banner {
    background: #f2f8f5;
    border-left: 5px solid #1f7a5f;
    border-radius: 10px;
    padding: 14px 18px;
    margin: 10px 0 18px 0;
}
.step-banner h3 { margin: 0 0 4px 0; color: #0b352e; font-size: 1.12rem; }
.step-banner p { margin: 0; color: #243b35; font-size: 0.96rem; }
.role-tip {
    background: #fff8eb;
    border-left: 4px solid #d9822b;
    border-radius: 8px;
    padding: 10px 14px;
    margin-bottom: 16px;
    font-size: 0.93rem;
    color: #4a3210;
}
[data-testid="stMetric"] {
    border: 1px solid #9ab8aa66;
    border-radius: 14px;
    padding: 12px 16px;
    background: #ffffff08;
}
[data-testid="stMetricValue"] { color: #168562; }
.badge-row { font-size: 0.85rem; color: #4f645e; margin-top: 6px; }
</style>
""")

# ---------------------------------------------------------------------------
# 2. VERIFIED SOURCES & REAL-WORLD MULTI-ORGANIZATION DATA (CHECKED DEC 2026)
# ---------------------------------------------------------------------------
SOURCES = {
    "WB_ADU": ("World Bank ADU (Nov 2026)", "https://thedocs.worldbank.org/en/doc/f2bc573d321cea645142da37660c6d78-0280012026/original/Fall-ADU-November-2026-Full-Final.pdf"),
    "WB_MON": ("World Bank Economic Monitor (Sep 2026)", "https://thedocs.worldbank.org/en/doc/9ea018094cdbacd22a0e583eb16c2e48-0310012026/original/Afghanistan-Economic-Monitor-September-2026.pdf"),
    "ADB": ("Asian Development Bank ADO (Dec 2026)", "https://www.adb.org/where-we-work/afghanistan/economy"),
    "UNDP": ("UNDP Socioeconomic Review (May 2026)", "https://www.undp.org/afghanistan/press-releases/record-population-returns-drought-and-aid-cuts-push-afghanistan-further-crisis-new-undp-report"),
    "IPC": ("IPC Acute Food Insecurity (Sep/Oct 2026)", "https://www.ipcinfo.org/ipc-country-analysis/details-map/en/c/1165462/"),
    "WFP": ("WFP Emergency & VAM (Dec 2026)", "https://www.wfp.org/emergencies/afghanistan"),
    "OCHA": ("UN OCHA HNRP 2027 (Dec 2026)", "https://reliefweb.int/report/afghanistan/afghanistan-humanitarian-needs-and-response-plan-2027-summary"),
    "UNHCR": ("UNHCR / IOM Portal (Nov 2026)", "https://data.unhcr.org/en/situations/afghanistan"),
    "FAO": ("FAO GIEWS & USDA (2026)", "https://www.fao.org/giews/countrybrief/country.jsp?code=AFG"),
    "NSIA": ("NSIA via Pajhwok (Oct 2026)", "https://pajhwok.com/2026/10/27/afghanistan-exports-598-5m-in-1st-6-months-of-the-year/"),
    "MOE": ("Ministry of Economy via TOLOnews", "https://www.tolonews.com/business-197421"),
}

TRUST_ICON = {"Stronger": "🟢", "Moderate": "🟡", "Forecast": "🟠"}
TRUST_WHY = {
    "Stronger": "Recorded transactions (customs, fiscal accounts, border counts). Still misses informal/smuggled flows.",
    "Moderate": "Survey, satellite, or model estimate. True value may differ due to data constraints.",
    "Forecast": "Forward projection. Sensitive to weather, border closures, aid cuts, and returnee waves.",
}

# 10-Year Real-World Historical Macro Dataset (FY2017-FY2026) + WB Baseline (FY2027-FY2028)
# FY2017 from World Bank WDI; FY2018-FY2028 from World Bank Nov 2026 ADU Annex Tables 3-6.
MACRO_HISTORY = pd.DataFrame([
    # Year, Type, RealGDP_Growth, GDP_pc_Growth, RealGDP_2015USD_M, NomGDP_USD_M, Pop_M, RealGDP_pc_USD, CPI_Avg, Agri_Gr, Ind_Gr, Serv_Gr, DomRev_GDP, Grants_GDP, CapExp_GDP, CurrAcct_GDP, TradeBal_GDP, ExRate_AFN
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

# Multi-Organization Evidence Registry (9 institutions)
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
    ("FAO / USDA / MAIL", "Agriculture", "Wheat Harvest vs. Import Gap", "5.15M tons harvested (+13.4%), yet ~4.1–4.6M tons cereal imports still needed", "2026/27", "Moderate", "FAO"),
    ("NSIA / Ministry of Economy", "Trade & GDP", "Official GDP & H1 Trade", "Official GDP $16B (1403); H1 1405 exports $598.5M vs imports $6,656.6M", "1403–1405", "Stronger", "NSIA"),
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

# Prioritized Decision Actions (Macro + Humanitarian + Water Urgency x Feasibility Matrix)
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
    ("Shift exports to storable value-add", "Private Sector", "Medium-Term (2027–28)", "Build the Platform",
     "Fresh produce volume plunged 88–89%, while dried figs ($96M), saffron ($43M) & cotton ($94M) grew.",
     "Invest in cold storage, drying/processing plants, pharma formulation (+117% APIs), and air/northern logistics for high-value goods.",
     "Private Investor / Trader", "Non-fresh agro & processed export value ($M)"),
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
    """
    Transparent, data-driven 2-year forecast (2027 & 2028) from 10 years of historical data (2017-2026).
    Modes:
      - 'regime_weighted': Damped Holt exponential smoothing over all 10 years with structural-break shock damping.
      - 'full_10yr_ols': Unweighted 10-year linear OLS trend (illustrates how the 2021 collapse skews naive models).
      - 'post_2022_trend': Post-transition stabilization regime (2023-2026) with damped slope.
    Returns dict with 2027 & 2028 point forecasts, 80% empirical prediction bounds, exact parameters,
    and a full year-by-year calculation trace for user inspection.
    """
    y = np.asarray(values, dtype=float)
    t = np.asarray(years, dtype=float)
    n = len(y)
    is_level = float(np.mean(np.abs(y))) > 50.0  # e.g., Real GDP per capita in USD vs % rates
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
        # Damped Holt exponential smoothing across the full 10 years (2017-2026)
        # Dampens one-off structural-break innovations (e.g., 2021 collapse) so trend reflects current regime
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
    """
    Calibrated 2-year scenario model (FY2027 & FY2028) grounded in World Bank Nov 2026 ADU
    macro-fiscal elasticities (Figure 34, pp. 40-42) and ADB Dec 2026 bounds.
    """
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

    # Elasticities directly aligned with WB ADU Nov 2026 Figure 34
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

    # Demographics: Baseline assumes ~0.4M net returnees + natural growth (~2.8% pop growth in 2027, ~2.5% in 2028)
    # Extra returnees above 0.4M/yr add directly to pop growth, and add 0.44% output per 1% pop (WB Fig 34 note)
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

    # Real GDP level (2015 USD M) and Real GDP per capita (2015 USD)
    rgdp26 = 17246.0
    rgdp27 = rgdp26 * (1 + g27 / 100.0)
    rgdp28 = rgdp27 * (1 + g28 / 100.0)

    pc26 = 342.1
    pc27 = rgdp27 / pop_2027
    pc28 = rgdp28 / pop_2028
    pc_gr_27 = (pc27 / pc26 - 1) * 100.0
    pc_gr_28 = (pc28 / pc27 - 1) * 100.0

    # Approximate Nominal GDP (USD M) assuming broadly stable real exchange rate
    ngdp26 = 23080.0
    ngdp27 = ngdp26 * (1 + g27 / 100.0) * (1 + cpi27 / 100.0 * 0.78)
    ngdp28 = ngdp27 * (1 + g28 / 100.0) * (1 + cpi28 / 100.0 * 0.78)

    # Illustrative winter acute food insecurity sensitivity (anchor: 19.2M in winter 2026/27)
    # Lower per-capita income growth + higher inflation raises crisis hunger risk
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
# 4. GUIDED STEP-BY-STEP NAVIGATION STATE
# ---------------------------------------------------------------------------
STEPS = [
    ("Step 1", "The Main Picture", "Why the economy grows (+3.0%) while living standards fall (-3.3%)"),
    ("Step 2", "Multi-Org Reality Check", "Compare World Bank, ADB, UNDP, IPC, WFP, OCHA, UNHCR, FAO & NSIA"),
    ("Step 3", "People, Jobs & Finance", "Hunger, casual wages, informal firms, cash dominance & microfinance"),
    ("Step 4", "Budget, Sectors & Trade", "Where GDP & taxes come from, and the 97% trade-corridor bottleneck"),
    ("Step 5", "Water, Energy & Mega-Projects", "The 4.9B m³/yr water crisis, Qosh Tepa, dams & investment gaps"),
    ("Step 6", "10-Yr Data & 2-Yr Forecast Lab", "Statistical 2027–2028 prediction + interactive what-if simulator & live API"),
    ("Step 7", "Data-Driven Decision Plan", "Urgency × Feasibility matrix & custom executive brief export"),
]

ROLE_GUIDANCE = {
    "Policymaker / Ministry": {
        0: "Focus on the widening gap between total output (+3.0%) and per-person income (-3.3%)—demographic inflows require job-creating investment, not just consumption.",
        1: "Notice where ADB (1.5% growth, 8.0% 2027 inflation) is far more cautious than World Bank (3.3% growth, 5.0% inflation). Plan budgets for the downside.",
        2: "31 of 34 provinces lost purchasing power. Informal businesses produce 4–6× less per worker mainly due to power outages and lack of finance—not size.",
        3: "Domestic revenue is resilient (19.3% GDP), yet capital spending is only 1.3% GDP and agriculture gets 1.1% of on-budget spending despite being 37% of GDP.",
        4: "Water insecurity drags GDP per capita growth by 0.23 pp/yr and WASH disease costs $630M/yr. Canal/karez rehabilitation delivers 3–5× higher return than new megaprojects.",
        5: "Test how border reopening (+1.2 pp) vs. a 2027 drought (-2.8 pp) changes fiscal and living-standard trajectories before locking FY2027–28 allocations.",
        6: "Use the Deliver & Scale vs. Prepare & De-Risk matrix below to sequence public works, water governance, and tax-base broadening.",
    },
    "Donor / Humanitarian Agency": {
        0: "Falling aid (16.1% → 10.1% of GDP in two years) is amplifying household vulnerability even after a good 2026 harvest.",
        1: "Triangulate IPC (19.2M winter hunger), OCHA (7.5M in extreme overlapping needs, +30%), and WFP ($501M gap through May 2027).",
        2: "Food access—not just food availability—is the binding constraint: casual workers get under 2 days/week, and 92% of recent returnees face subsistence insecurity.",
        3: "Off-budget donor spending still funds ~1/3 of public outlays. Watch how sharp drops in health and social-protection funding hit clinics (440+ affected).",
        4: "Closing Afghanistan's basic WASH gap costs ~$164M/yr (0.7% GDP)—almost equal to the $144M/yr already spent treating preventable WASH illness.",
        5: "Simulate steeper aid cuts or extra returnee waves to size 2027–2028 emergency food, cash-for-work, and clinic budgets.",
        6: "Prioritize high-urgency, high-feasibility third-party delivery: winter food aid, cash-for-work canal repairs, and Kabul water kiosks.",
    },
    "Private Investor / Trader": {
        0: "Headline consumption (+3.0%) is slowing as returnee savings fade; private investment dropped 15% to 8% of GDP—selective, supply-chain-resilient niches matter most.",
        1: "Watch the divergence on 2027 inflation (WB 5.0% vs. ADB 8.0%) and official customs data showing $6.66B imports vs. $598.5M exports in H1 1405.",
        2: "Formal firms achieve ~6× higher sales per worker than informal peers. Microfinance (+50% YoY) and digital payments (only 1.9 POS/100k adults) are severely underserved.",
        3: "Trade shifted abruptly: 97% of imports now run via Central Asia and Iran. Fresh produce exports collapsed (-88%), while dried fruit, cotton, minerals, and local pharma processing surged.",
        4: "80% imported electricity and unreliable water raise operating costs. Look at solar/hydro mini-grids, local processing, and storage rather than exposed bulky exports.",
        5: "Stress-test your 2027–2028 demand and cost margins against Iran/Central Asia corridor friction vs. a Pakistan border reopening.",
        6: "Focus on 'Build the Platform' opportunities: storable agro-processing, pharma formulation, logistics diversification, and digital payment rails.",
    },
    "Researcher / General Public": {
        0: "Start here to understand the core paradox: why a growing economy can still leave the average family poorer.",
        1: "Never rely on a single headline number. Here you can inspect how 9 major organizations measure Afghanistan's economy and why estimates differ.",
        2: "Go beneath macro GDP to see daily life: weekly wages in kilograms of flour, household debt, school/work restrictions, and banking trust.",
        3: "Explore how the government collects revenue without foreign borrowing and how closing one border rerouted an entire country's trade.",
        4: "See why the World Bank's Nov 2026 Special Focus puts water at the center of Afghanistan's economic future—from melting glaciers to Kabul's falling water table.",
        5: "Explore 10 years of real data (2017–2026), compare statistical models against official forecasts, and run your own 2027–2028 scenarios.",
        6: "Review the complete, source-backed roadmap and download both the data and a tailored decision summary.",
    },
}

if "step_idx" not in st.session_state:
    st.session_state.step_idx = 0

# Default scenario state (shared between Step 6 and Step 7)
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


def go_step(idx: int):
    st.session_state.step_idx = max(0, min(len(STEPS) - 1, idx))


def cite_links(*keys):
    parts = [f"[{SOURCES[k][0]}]({SOURCES[k][1]})" for k in keys if k in SOURCES]
    st.caption("Sources: " + " · ".join(parts))


def fmt_wallet(amount: float, unit_label: str) -> str:
    if unit_label == "USD ($)":
        return f"${amount:,.2f}"
    if unit_label == "AFN (؋)":
        return f"{amount:,.2f} AFN"
    return f"{amount:,.2f}"


def step_nav_buttons(position: str):
    idx = st.session_state.step_idx
    c1, c2, c3 = st.columns([1.2, 2.6, 1.2])
    with c1:
        if idx > 0:
            st.button(
                f"← {STEPS[idx - 1][0]}: {STEPS[idx - 1][1]}",
                key=f"prev_{position}_{idx}",
                use_container_width=True,
                on_click=go_step,
                args=(idx - 1,),
            )
    with c2:
        st.markdown(
            f"<div style='text-align:center; padding-top:8px; font-weight:600; color:#145a47;'>"
            f"Journey Progress: {STEPS[idx][0]} of {len(STEPS)} — {STEPS[idx][1]}</div>",
            unsafe_allow_html=True,
        )
    with c3:
        if idx < len(STEPS) - 1:
            st.button(
                f"Next: {STEPS[idx + 1][0]} →",
                key=f"next_{position}_{idx}",
                type="primary",
                use_container_width=True,
                on_click=go_step,
                args=(idx + 1,),
            )


# ---------------------------------------------------------------------------
# 5. SIDEBAR: GUIDED WALKTHROUGH STEPPER & DECISION LENS
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🧭 Guided Decision Tour")
    role = st.selectbox(
        "Your decision lens",
        list(ROLE_GUIDANCE.keys()),
        help="Tailors insights in every step and prioritizes actions in Step 7.",
    )
    st.progress((st.session_state.step_idx + 1) / len(STEPS))
    st.caption(f"Completed {st.session_state.step_idx + 1} of {len(STEPS)} guided steps")

    step_labels = [f"{s[0]} · {s[1]}" for s in STEPS]
    selected_label = st.radio(
        "Follow step-by-step (or jump):",
        step_labels,
        index=st.session_state.step_idx,
    )
    new_idx = step_labels.index(selected_label)
    if new_idx != st.session_state.step_idx:
        st.session_state.step_idx = new_idx
        st.rerun()

    st.divider()
    st.markdown("**Data Freshness & Sources**")
    st.caption(
        "• **10-Year History:** FY2017–FY2026\n"
        "• **2-Year Forecast:** FY2027–FY2028\n"
        "• **9 Institutions:** WB, ADB, UNDP, IPC, WFP, OCHA, UNHCR/IOM, FAO/USDA, NSIA\n"
        "• **Live API:** World Bank Open Data (Step 6)\n"
        "• **Verified:** 31 Dec 2026"
    )
    with st.expander("Confidence Legend"):
        for k, icon in TRUST_ICON.items():
            st.markdown(f"{icon} **{k}:** {TRUST_WHY[k]}")

# ---------------------------------------------------------------------------
# 6. HERO HEADER & STEP BANNER
# ---------------------------------------------------------------------------
st.html("""
<div class="hero">
  <h1>🇦🇫 Afghanistan Economy: Guided Data & 2-Year Decision Dashboard</h1>
  <p>The economy is growing (+3.0%), yet people are getting poorer (-3.3% per person).
  Walk through <strong>7 guided steps</strong> combining 10 years of real-world data, 9 global institutions,
  live World Bank API feeds, and an interactive <strong>2027–2028 prediction simulator</strong>.</p>
</div>
""")

idx = st.session_state.step_idx
step_nav_buttons("top")

st.html(f"""
<div class="step-banner">
  <h3>{STEPS[idx][0]}: {STEPS[idx][1]}</h3>
  <p>{STEPS[idx][2]}</p>
</div>
<div class="role-tip">
  <strong>🎯 Lens ({role}):</strong> {ROLE_GUIDANCE[role][idx]}
</div>
""")

# ---------------------------------------------------------------------------
# STEP 1: THE MAIN PICTURE
# ---------------------------------------------------------------------------
if idx == 0:
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Real GDP Growth (FY26)", "3.0%", "-1.8 pp vs FY25")
    k2.metric("GDP per Person Growth", "-3.3%", "3rd straight fall ($342)", delta_color="normal")
    k3.metric("Winter Hunger (IPC 3+)", "19.2M", "+3.3M vs post-harvest", delta_color="inverse")
    k4.metric("Top 2 Trade Corridors", "97%", "Iran & Central Asia", delta_color="off")
    cite_links("WB_ADU", "IPC")

    with st.expander("🧮 How did we get -3.3% per person from +3.0% GDP growth? (Click to see step-by-step math)"):
        st.markdown(
            "Think of the national economy as **one pie** shared among every person in the country. "
            "When the number of people sharing the pie grows faster than the pie itself, each person's slice shrinks:"
        )
        st.markdown(
            "1. **Total Economy (Real GDP in constant 2015 USD — inflation already removed):**\n"
            "   - FY2025: **$16,738M** → FY2026: **$17,246M**\n"
            "   - Growth rate: `(17,246 − 16,738) ÷ 16,738 = +3.04%` *(reported as **+3.0%**)*\n"
            "2. **People Sharing the Pie (Population, incl. >6M returnees since 2023–24):**\n"
            "   - FY2025: **47.3M** → FY2026: **50.4M**\n"
            "   - Population growth: `(50.4 − 47.3) ÷ 47.3 = +6.55%` *(reported as **+6.6%**)*\n"
            "3. **Each Person's Slice (Real GDP ÷ Population):**\n"
            "   - FY2025 slice: `$16,738M ÷ 47.3M = $353.87` *(WB Table 1 reports `$353.6` with unrounded population)*\n"
            "   - FY2026 slice: `$17,246M ÷ 50.4M = $342.18` *(WB Table 1 reports `$342.1`)*\n"
            "   - Per-person change: `($342.18 − $353.87) ÷ $353.87 = -3.30%`"
        )
        st.latex(r"g_{\text{per person}} = \frac{1 + g_{\text{GDP}}}{1 + g_{\text{Pop}}} - 1 = \frac{1.03035}{1.06554} - 1 = -3.30\%")

    # Interactive Personal Wallet Calculator (synced across Step 1, Step 6, and Step 7)
    st.subheader("💵 Personal Wallet Calculator: What Does -3.3% Mean for One Person?")
    with st.container(border=True):
        wc1, wc2 = st.columns([1.4, 1.0])
        st.session_state.wallet_base = wc1.number_input(
            "Enter a single person's 2025 income (try 200, or any monthly/weekly income):",
            min_value=1.0,
            max_value=1_000_000.0,
            value=float(st.session_state.wallet_base),
            step=10.0,
            key="wallet_input_step1",
        )
        st.session_state.wallet_unit = wc2.selectbox(
            "Display currency / unit:",
            ["USD ($)", "AFN (؋)", "Custom units"],
            index=["USD ($)", "AFN (؋)", "Custom units"].index(st.session_state.wallet_unit),
            key="wallet_unit_step1",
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
        m2.metric("2026 Real Income (-3.3%)", fmt_wallet(w26_real, wu), f"{w26_real - w0:+.2f} buying power")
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
            .mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5)
            .encode(
                x=alt.X("Point:N", sort=None, title=""),
                y=alt.Y("Real Value:Q", title=f"Real Buying Power ({wu})", scale=alt.Scale(zero=False)),
                color=alt.Color(
                    "Group:N",
                    scale=alt.Scale(range=["#5d6d7e", "#1f7a5f", "#c0392b", "#2980b9"]),
                    legend=alt.Legend(orient="top"),
                ),
                tooltip=["Point", alt.Tooltip("Real Value:Q", format=",.2f")],
            )
            .properties(height=230)
        )
        st.altair_chart(w_bar, use_container_width=True)

    with st.expander(f"🔍 Click to see the exact step-by-step calculation for your {fmt_wallet(w0, wu)} income"):
        st.markdown("**1. National Average Real Income Drop (`-3.3%` in FY2026):**")
        st.latex(
            rf"\text{{Loss}} = {w0:,.2f} \times 0.033 = {w26_loss:,.2f} \quad\Longrightarrow\quad "
            rf"\text{{2026 Real Value}} = {w0:,.2f} - {w26_loss:,.2f} = \mathbf{{{w26_real:,.2f}}}"
        )
        st.markdown(
            f"**2. Cash Illusion vs. 7.0% Inflation:**\n"
            f"- Because `-3.3%` is **inflation-adjusted**, even if this person's cash pay increased by `+3.5%` to **{fmt_wallet(w26_cash_needed, wu)}**, "
            f"`7.0%` price inflation erodes it back to `{w26_cash_needed:,.2f} ÷ 1.07 =` **{fmt_wallet(w26_real, wu)}**.\n"
            f"- If their cash pay stayed completely flat at **{fmt_wallet(w0, wu)}**, `7.0%` inflation shrinks its buying power to `{w0:,.2f} ÷ 1.07 =` **{fmt_wallet(w26_flat_cash, wu)}** (`-6.5%`).\n"
            f"**3. Daily Casual Worker Reality (`-27%` Flour Purchasing Power):**\n"
            f"- Unskilled casual workers got `-14%` fewer workdays, `-4%` lower daily wage, and `+13%` higher flour prices, cutting real food buying power by `-27%`: "
            f"`{w0:,.2f} × (1 − 0.27) =` **{fmt_wallet(w26_labor, wu)}**.\n"
            f"**4. Compounding into 2027 & 2028 (Change scenarios live in Step 6B):**"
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

    st.subheader("The Defining Paradox: Total Output vs. Output per Person (10-Year View)")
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
            color=alt.Color(
                "Series:N",
                scale=alt.Scale(range=["#1f7a5f", "#c0392b"]),
                legend=alt.Legend(orient="top"),
            ),
            tooltip=["Year", "Series", "Index"],
        )
        .properties(height=340)
    )
    rule_2021 = alt.Chart(pd.DataFrame({"Year": [2021]})).mark_rule(strokeDash=[5, 5], color="#666").encode(x="Year:O")
    st.altair_chart(chart_div + rule_2021, use_container_width=True)
    st.caption("Before 2021, total GDP and income per person moved together. Since 2022, population growth (+24% via >6M returns) has pushed per-capita income down to ~39% below 2019 levels.")

    st.subheader("Why It Happened: Four Overlapping Shocks in FY2026")
    s1, s2, s3, s4 = st.columns(4)
    s1.error("**1. Pakistan Border Closure**\n\nClosed since Oct 2025. Exports fell 15.1%; fresh produce tonnage dropped 88–89%.")
    s2.warning("**2. Middle East Conflict**\n\nEscalation from Feb 2026 hit the Iranian route, raising oil, freight, and urea (+27%) costs.")
    s3.info("**3. Mass Refugee Returns**\n\n~6M+ returns since 2023–24 (~1.47M in 2026). Population grew 6.6% in FY26, diluting jobs & capital.")
    s4.error("**4. Declining Foreign Aid**\n\nExternal grants dropped from 16.1% of GDP (FY24) to 10.1% (FY26), squeezing clinics and services.")

    a, b, c = st.columns(3)
    a.error("**Weakest Pressures**\n- Income per person (-3.3%)\n- Casual workdays (-14%) & flour power (-27%)\n- Private investment (-15% to 8% GDP)\n- Freshwater loss (-4.9B m³/yr)")
    b.warning("**Immediate Watchlist**\n- Winter hunger peaking at 19.2M\n- 2027 harvest vs. costly fertilizer\n- 97% import exposure on 2 routes\n- Steep drop in aid & remittances")
    c.success("**Resilient Anchors**\n- 2026 farm rebound (+8% agri; 5.15M t wheat)\n- Domestic revenue (19.3% GDP)\n- Stable Afghani (~65 AFN/USD)\n- Microfinance outreach (+50% YoY)")

# ---------------------------------------------------------------------------
# STEP 2: MULTI-ORGANIZATION REALITY CHECK
# ---------------------------------------------------------------------------
elif idx == 1:
    st.subheader("Where Major Institutions Diverge on 2026–2027")
    c_left, c_right = st.columns(2)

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
                color=alt.Color("Institution:N", scale=alt.Scale(range=["#1f7a5f", "#d9822b"]), legend=alt.Legend(orient="top")),
                tooltip=["Year", "Institution", "Value"],
            )
            .properties(height=300)
        )
        st.altair_chart(bar, use_container_width=True)
        cite_links("WB_ADU", "ADB")

    with c_right:
        st.markdown("#### Why Numbers Differ Across Organizations")
        st.markdown(
            "- **GDP Size:** Ministry of Economy / NSIA reports **$16B** (solar year 1403), while World Bank estimates **$17.9B** (FY24), **$20.3B** (FY25), and **$23.1B** (FY26) reflecting Afghani appreciation and updated nominal deflators.\n"
            "- **Population Baseline:** MAIL wheat balance uses **37.2M**, NSIA uses **36.4M** (2025), UN DESA uses **43.8M**, while World Bank & IPC incorporate mass 2024–2026 returnees (**50.4–50.5M** in 2026).\n"
            "- **2027 Inflation Split:** World Bank sees inflation easing from **7.0% → 5.0%** as harvest stabilizes; ADB (Dec 2026) warns supply-chain and energy shocks could push inflation up to **8.0%** in 2027.\n"
            "- **Humanitarian Need Definition:** OCHA's 2027 HNRP counts **16.3M** in need (targeting 10.1M due to funding cuts), while IPC projects **19.2M** in acute food insecurity during winter."
        )

    st.subheader("Full Multi-Organization Evidence Registry (9 Institutions)")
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

# ---------------------------------------------------------------------------
# STEP 3: PEOPLE, JOBS, FOOD & FINANCIAL INCLUSION
# ---------------------------------------------------------------------------
elif idx == 2:
    sub = st.segmented_control(
        "Explore household & financial reality:",
        ["🍞 Food & Hunger", "👷 Jobs & Informal Firms", "🏦 Banking & Microfinance"],
        default="🍞 Food & Hunger",
    )

    if sub == "🍞 Food & Hunger":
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
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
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
            "**Key Insight — Access, Not Just Harvest:** Afghanistan harvested its largest wheat crop in years (5.15M tons), "
            "yet hunger worsened because 27 of 34 provinces remain in wheat deficit, flour prices rose 10–20%, and families lack workdays to buy food. "
            "Seven areas face Emergency (Phase 4) this winter: **Badakhshan, Badghis, Daykundi, rural Ghazni, Ghor, Samangan, and Sar-e-Pul**."
        )
        cite_links("IPC", "WB_ADU", "WFP", "FAO")

    elif sub == "👷 Jobs & Informal Firms":
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Casual Workdays / Week", "1.97 days", "-14% vs Sep 2025")
        c2.metric("Weekly Pay in Wheat Flour", "20 kg", "-27% vs 28 kg a year ago")
        c3.metric("Returnees Unable to Meet Basic Needs", "92%", "UNDP (vs 74% national)")
        c4.metric("Formal vs. Informal Sales/Worker", "5.9×", "Controlled for sector & region")

        with st.expander("🧮 How is the -27% casual worker purchasing-power drop calculated? (Click to see math)"):
            st.markdown(
                "World Bank & WFP track weekly earnings across all 34 provinces in **kilograms of low-cost wheat flour** "
                "using three real-world market ingredients:"
            )
            st.latex(r"\text{Weekly Flour (kg)} = \frac{\text{Workdays per Week} \times \text{Unskilled Daily Wage (AFN)}}{\text{Price of 1 kg Wheat Flour (AFN)}}")
            st.markdown(
                "- **September 2025:** `~2.29 days/week × ~312.5 AFN/day ≈ 716 AFN/week` ÷ `~25.6 AFN/kg` ≈ **28 kg of flour**\n"
                "- **September 2026:** `1.97 days/week (-14%) × 300 AFN/day (-4%) = 591 AFN/week` ÷ `~29.6 AFN/kg (+13%)` ≈ **20 kg of flour**\n"
                "- **Exact 34-Province Average Drop:** **-27%** (fewer workdays caused **~50%** of the loss, higher flour prices **~40%**, and lower daily wages **~10%**)."
            )

        st.markdown("#### Formal vs. Informal Business Productivity Gap (World Bank 2025 Enterprise & Informal Surveys)")
        firm_df = pd.DataFrame([
            {"Segment": "Informal (All, 3,411 firms)", "Median Workers": 1, "Median Annual Sales/Worker (AFN)": 84000, "Has Bank Account (%)": 3, "Power Outages (%)": 85},
            {"Segment": "Informal (5+ workers)", "Median Workers": 6, "Median Annual Sales/Worker (AFN)": 30000, "Has Bank Account (%)": 10, "Power Outages (%)": 85},
            {"Segment": "Formal Small (5–19)", "Median Workers": 10, "Median Annual Sales/Worker (AFN)": 333000, "Has Bank Account (%)": 69, "Power Outages (%)": 42},
            {"Segment": "Formal Medium (20–99)", "Median Workers": 30, "Median Annual Sales/Worker (AFN)": 417000, "Has Bank Account (%)": 59, "Power Outages (%)": 42},
            {"Segment": "Formal Large (100+)", "Median Workers": 180, "Median Annual Sales/Worker (AFN)": 273000, "Has Bank Account (%)": 72, "Power Outages (%)": 42},
        ])
        bar_f = (
            alt.Chart(firm_df)
            .mark_bar(color="#1f7a5f", cornerRadiusEnd=5)
            .encode(
                y=alt.Y("Segment:N", sort="-x", title=""),
                x=alt.X("Median Annual Sales/Worker (AFN):Q", title="Median Annual Sales per Worker (AFN)"),
                tooltip=["Segment", "Median Workers", "Median Annual Sales/Worker (AFN)", "Has Bank Account (%)"],
            )
            .properties(height=240)
        )
        st.altair_chart(bar_f, use_container_width=True)
        st.dataframe(firm_df, hide_index=True, use_container_width=True)
        st.caption("Informal businesses shrink in productivity when adding unpaid family members (AFN 108k solo → AFN 30k at 5+ workers). Reliable power, digital accounts, and record-keeping matter more than registration alone.")
        cite_links("WB_ADU", "UNDP", "WFP")

    else:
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
            st.markdown("**Key Financial Sector Reality**")
            st.markdown(
                "- **Deepening Cash Dominance:** Currency in circulation rose 3.7% (AFN 396B) while bank deposits fell 7.2% YoY.\n"
                "- **Very Low Inclusion:** Under 10% of adults hold a bank account; only 3% of informal firms do.\n"
                "- **Card Infra Too Costly:** Matching Pakistan's POS density would cost $60–100M. **QR codes & USSD** on mobile rails are the viable low-cost leapfrog.\n"
                "- **Microfinance Bright Spot:** Expanded to 132 branches across 26 provinces ($77M Islamic portfolio), though 78% of clients remain urban."
            )
        cite_links("WB_ADU")

# ---------------------------------------------------------------------------
# STEP 4: SECTORS, GOVERNMENT BUDGET & TRADE CORRIDORS
# ---------------------------------------------------------------------------
elif idx == 3:
    sub = st.segmented_control(
        "Inspect macroeconomic structure:",
        ["🏭 GDP Sectors", "🏛️ Government Budget", "🚢 Trade & Rerouting Shock"],
        default="🏭 GDP Sectors",
    )

    if sub == "🏭 GDP Sectors":
        a, b, c = st.columns(3)
        a.metric("Nominal GDP (FY26 Proj.)", "$23.08B", "Real: $17.25B (2015 USD)")
        b.metric("Population (FY26)", "50.4M", "+6.6% YoY")
        c.metric("Nominal GDP per Person", "$458", "Real (2015 USD): $342")

        sec_share = pd.DataFrame([
            {"Sector": "Services", "Share (%)": 46.3, "Approx. US$B": round(23.08 * 0.463, 1), "FY26 Growth (%)": -1.5, "FY27 Proj (%)": 3.1},
            {"Sector": "Agriculture", "Share (%)": 37.0, "Approx. US$B": round(23.08 * 0.370, 1), "FY26 Growth (%)": 8.0, "FY27 Proj (%)": 3.2},
            {"Sector": "Industry", "Share (%)": 16.7, "Approx. US$B": round(23.08 * 0.167, 1), "FY26 Growth (%)": 7.0, "FY27 Proj (%)": 4.0},
        ])
        st.dataframe(sec_share, hide_index=True, use_container_width=True)

        sec_hist = MACRO_HISTORY.dropna(subset=["Agri_Gr"])[["Year", "Agri_Gr", "Ind_Gr", "Serv_Gr"]].rename(
            columns={"Agri_Gr": "Agriculture", "Ind_Gr": "Industry", "Serv_Gr": "Services"}
        ).melt("Year", var_name="Sector", value_name="Growth (%)")
        sec_chart = (
            alt.Chart(sec_hist)
            .mark_line(point=True, strokeWidth=2.5)
            .encode(
                x=alt.X("Year:O", title="Fiscal Year"),
                y=alt.Y("Growth (%):Q", title="Annual Real Growth (%)"),
                color=alt.Color("Sector:N", scale=alt.Scale(range=["#27ae60", "#2980b9", "#8e44ad"]), legend=alt.Legend(orient="top")),
                tooltip=["Year", "Sector", "Growth (%)"],
            )
            .properties(height=300)
        )
        st.altair_chart(sec_chart, use_container_width=True)
        st.caption("Without the +8.0% farm rebound in FY2026 (which provided nearly 90% of GDP growth), total growth would have been only ~0.4%.")
        cite_links("WB_ADU")

    elif sub == "🏛️ Government Budget":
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
                edge [color="#1f7a5f"];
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
                .mark_bar(color="#145a47", cornerRadiusEnd=4)
                .encode(
                    y=alt.Y("Sector:N", sort="-x", title=""),
                    x=alt.X("Share (%):Q", title="% of On-Budget Spending"),
                    tooltip=["Sector", "Share (%)"],
                )
                .properties(height=280)
            )
            st.altair_chart(bud_chart, use_container_width=True)
        cite_links("WB_ADU", "WB_MON")

    else:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("FY26 Exports (GNFS)", "$1.8B (7.6% GDP)", "-22% real volume")
        c2.metric("FY26 Imports (GNFS)", "$16.6B (72.1% GDP)", "Imports ~8× exports")
        c3.metric("Current Account Deficit", "-34.2% GDP", "~$7.9B gap")
        c4.metric("Iran + Central Asia Share", "97% of imports", "Pakistan fell 20.1% → 0.3%")

        col_l, col_r = st.columns(2)
        with col_l:
            st.markdown("**Rerouting Scorecard After Pakistan Border Closure (% of Lost Tonnage Replaced, Apr–Sep 2026)**")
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
                .mark_bar(cornerRadiusEnd=4)
                .encode(
                    y=alt.Y("Product:N", sort="-x", title=""),
                    x=alt.X("% Replaced:Q", title="% of Pakistan Tonnage Replaced (100 = Full)"),
                    color=alt.Color("Status:N", legend=alt.Legend(orient="bottom")),
                    tooltip=["Product", "% Replaced", "Status"],
                )
                .properties(height=260)
            )
            rule100 = alt.Chart(pd.DataFrame({"x": [100]})).mark_rule(strokeDash=[4, 4], color="#222").encode(x="x:Q")
            st.altair_chart(sc_chart + rule100, use_container_width=True)
            st.caption("Fertilizer imports surged +165% (~2,000% of small Pakistan share), securing autumn planting despite high urea prices.")

        with col_r:
            st.markdown("**Key Trading Partners & New Export Shifts (2026 YTD)**")
            st.markdown(
                "- **Top Buyers:** India **41.2%**, Uzbekistan **9.5%**, Iran **8.9%**, China **8.2%**, UAE **7.5%**, Türkiye **6.7%**, Pakistan **4.8%**.\n"
                "- **Top Suppliers:** Iran **34.0%**, China **14.2%**, UAE **10.6%**, Uzbekistan **9.3%**, Kazakhstan **7.3%**, Turkmenistan **5.8%**, Russia **4.3%**.\n"
                "- **Storable Winners:** Dried figs ($96M, up from $27M), raisins ($69M), saffron ($43M), and carded cotton to Central Asia ($94M, up from $21M).\n"
                "- **Local Pharma Shift:** Finished medicine tonnage dropped 34%, while Active Pharmaceutical Ingredients (APIs) & inputs jumped **+117%** ($7.5M → $16.2M).\n"
                "- **Rural Shock:** ~490,000 tons of fresh produce lost export outlets in 6 months, hitting Kandahar & Nangarhar farmers."
            )
        cite_links("WB_ADU", "WB_MON", "NSIA")

# ---------------------------------------------------------------------------
# STEP 5: WATER CRISIS, ENERGY & STRATEGIC INFRASTRUCTURE
# ---------------------------------------------------------------------------
elif idx == 4:
    sub = st.segmented_control(
        "Inspect water & infrastructure foundations:",
        ["💧 Water Security Crisis (WB Special Focus)", "🏗️ Qosh Tepa & Mega-Projects", "⚡ Dams & Investment Gaps"],
        default="💧 Water Security Crisis (WB Special Focus)",
    )

    if sub == "💧 Water Security Crisis (WB Special Focus)":
        w1, w2, w3, w4 = st.columns(4)
        w1.metric("Freshwater Reserves Lost", "-4.9B m³/yr", "119B m³ lost since 2003")
        w2.metric("Water Governance (IWRM)", "12 / 100", "Lowest of 191 countries")
        w3.metric("WASH Disease Cost", "$630M / yr", "3.5% of GDP (7,100 deaths)")
        w4.metric("Drought GDP/Capita Drag", "-0.23 pp / yr", "Up to -0.50 pp in South")

        col_a, col_b = st.columns(2)
        with col_a:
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
                    color=alt.Color("Group:N", scale=alt.Scale(range=["#c0392b", "#2980b9", "#1f7a5f"]), legend=alt.Legend(orient="top")),
                    tooltip=["Category", "US$M/yr", "Group"],
                )
                .properties(height=270)
            )
            st.altair_chart(w_chart, use_container_width=True)

        with col_b:
            st.markdown("**Kabul Groundwater Crisis & Drought Exposure**")
            st.markdown(
                "- **Kabul Overdraft (4× Recharge):** Over 120,000 unregulated boreholes pump **127M m³/yr** vs. **33M m³/yr** natural recharge. Water tables fell **25m** on average (up to **80–90m** in poor NW neighborhoods), causing up to **5.3 cm/yr** land subsidence.\n"
                "- **The Poor Pay Most:** Public utility reaches just **14%** of Kabul. Tanker water costs **15–20×** public tariffs; informal-settlement households spend **15–30%** of income on water and **68%** took water-related debt.\n"
                "- **Droughts Multiplying:** Land in agricultural drought jumped from **8%** (1990s avg) to **48%** (2020–25 avg). Renewable water per person dropped from **5,420 m³** (1990) to **1,530 m³** (2024), heading below scarcity (**1,000 m³**) by ~2042.\n"
                "- **High-Return Fix:** Bringing Afghan farms to median irrigation efficiency saves ~**3B m³/yr**; fixing existing canals/karezes yields **3–5×** higher returns than new builds."
            )
        cite_links("WB_ADU")

    elif sub == "🏗️ Qosh Tepa & Mega-Projects":
        st.markdown("#### Qosh Tepa Canal (Northern Afghanistan) — Interactive Scale Check")
        q1, q2, q3 = st.columns(3)
        q1.metric("Target Irrigated Land", "500–600k ha")
        q2.metric("Expected Jobs", "~200,000")
        q3.metric("Estimated Cost (with networks)", "Up to $1.5B")

        gain = st.radio(
            "Select published academic annual output estimate:",
            ["$400M (GDP estimate)", "$470M (Revenue low)", "$550M (Revenue high)"],
            horizontal=True,
        )
        usd = {"$400M (GDP estimate)": 400, "$470M (Revenue low)": 470, "$550M (Revenue high)": 550}[gain]
        r1, r2 = st.columns(2)
        r1.metric("Implied Level per Person / Year", f"${usd / 50.4:.2f}")
        r2.metric("Share of FY26 Nominal GDP ($23.08B)", f"{usd / 23080:.1%}")
        st.warning(
            "Low confidence: Academic estimates (not WB/ADB forecasts); revenue ≠ GDP, does not net out costs, "
            "and downstream studies warn Uzbekistan could lose **0.7–6% of GDP** and ~250,000 jobs without transboundary water agreements."
        )

        st.markdown("#### Regional Connectivity Projects")
        proj_df = pd.DataFrame([
            ("TAPI Gas Pipeline", "Herat section reported 52%–92% complete (reports vary); Afghan gas supply targeted 2027", "Domestic fuel & transit fees"),
            ("CASA-1000 Power Line", "Afghan section ~70% complete; completion projected March 2028", "Transit revenue & grid access"),
            ("Trans-Afghan Railway", "Proposed (~$4.8B, 5+ yrs); Russia estimates 8–15M tons cargo/yr", "Cheaper trade & transit hub"),
        ], columns=["Project", "Status (Late 2026)", "Potential Benefit"])
        st.dataframe(proj_df, hide_index=True, use_container_width=True)
        st.caption("No World Bank or ADB GDP-growth estimate is published for these three projects, so none is fabricated.")

    else:
        st.markdown("#### Major Dams & Hydropower Potential")
        dams = pd.DataFrame([
            ("Salma (Herat)", "Completed 2016", "42 MW", "~75,000 ha"),
            ("Kamal Khan (Nimroz)", "Inaugurated 2021", "~9 MW", "Up to 174,000 ha (planned)"),
            ("Shah wa Arus (Kabul)", "Reported complete", "1.2 MW", "2,700 ha"),
            ("Pashdan (Herat)", "Inaugurated 2025", "2 MW", "Sources conflict"),
            ("Kunar River Dams", "Proposed", ">2,000 MW", "Not stated (high transboundary sensitivity)"),
        ], columns=["Dam", "Status", "Power Capacity", "Irrigation"])
        st.dataframe(dams, hide_index=True, use_container_width=True)

        st.markdown("#### Critical Investment Gaps")
        gaps = pd.DataFrame([
            ("Electricity", "~80% imported (hydropower is 71.7% of domestic generation)", "Solar/hydro rehabilitation & grid reliability"),
            ("Private Business", "Private investment fell to 8% GDP (lowest since FY21)", "Credit access, power, predictable trade"),
            ("Machinery & Capital Goods", "Capital goods imports plunged 63% (Apr–Sep 2026)", "Factory, cold-chain & agro-processing gear"),
            ("Agriculture Budget", "1.1% of on-budget spending vs. 37% of GDP & 46% of jobs", "Canals, karezes, seeds & extension"),
            ("Water Storage", "Only 48 m³/person (40× less than Central Asia's ~2,000 m³)", "Desilting & rehabilitating existing reservoirs first"),
        ], columns=["Sector", "Verified Gap", "Priority Investment"])
        st.dataframe(gaps, hide_index=True, use_container_width=True)
        cite_links("WB_ADU", "WB_MON")

# ---------------------------------------------------------------------------
# STEP 6: 10-YEAR DATA + LIVE 2-YEAR PREDICTION LAB (FY2027-FY2028)
# ---------------------------------------------------------------------------
elif idx == 5:
    tab_pred, tab_sim, tab_live = st.tabs([
        "📈 A. 10-Year Data → 2-Year Statistical Model",
        "🎛️ B. Interactive 2027–2028 Decision Simulator",
        "🌍 C. Live World Bank API Peer Comparison",
    ])

    with tab_pred:
        st.markdown(
            "Below is the **10-year real-world dataset (FY2017–FY2026)** paired with live statistical 2-year predictions "
            "(**FY2027–FY2028**) benchmarked against the **World Bank (Nov 2026)** and **ADB (Dec 2026)** official forecasts."
        )
        col_m1, col_m2 = st.columns([1.2, 1.8])
        indicator_choice = col_m1.selectbox(
            "Choose indicator to forecast (10 yrs → next 2 yrs):",
            ["RealGDP_Growth", "GDP_pc_Growth", "CPI_Avg", "RealGDP_pc_USD"],
            format_func=lambda x: {
                "RealGDP_Growth": "Real GDP Growth (%)",
                "GDP_pc_Growth": "Real GDP per Capita Growth (%)",
                "CPI_Avg": "Consumer Price Inflation (%)",
                "RealGDP_pc_USD": "Real GDP per Capita (2015 US$)",
            }[x],
        )
        model_choice = col_m2.radio(
            "Statistical model fitted on 10-year history:",
            ["regime_weighted", "post_2022_trend", "full_10yr_ols"],
            horizontal=True,
            format_func=lambda x: {
                "regime_weighted": "Regime-Weighted Damped Holt (Recommended)",
                "post_2022_trend": "Post-2022 Stabilization Trend",
                "full_10yr_ols": "Naive 10-Year Linear OLS (Shows 2021 Skew)",
            }[x],
        )

        fit = fit_10yr_damped_forecast(MACRO_HISTORY["Year"].values, MACRO_HISTORY[indicator_choice].values, model_choice)
        wb27 = float(WB_OFFICIAL_PROJ.loc[WB_OFFICIAL_PROJ["Year"] == 2027, indicator_choice].iloc[0])
        wb28 = float(WB_OFFICIAL_PROJ.loc[WB_OFFICIAL_PROJ["Year"] == 2028, indicator_choice].iloc[0])

        c1, c2, c3, c4 = st.columns(4)
        unit = "$" if indicator_choice == "RealGDP_pc_USD" else "%"
        fmt = (lambda v: f"${v:,.0f}") if unit == "$" else (lambda v: f"{v:+.1f}%" if v < 0 else f"{v:.1f}%")
        c1.metric("Statistical Model (2027)", fmt(fit["y27"]), f"80% range: {fmt(fit['lo27'])} to {fmt(fit['hi27'])}", delta_color="off")
        c2.metric("Statistical Model (2028)", fmt(fit["y28"]), f"80% range: {fmt(fit['lo28'])} to {fmt(fit['hi28'])}", delta_color="off")
        c3.metric("World Bank Official (2027)", fmt(wb27), f"vs Model: {wb27 - fit['y27']:+.1f}")
        c4.metric("World Bank Official (2028)", fmt(wb28), f"vs Model: {wb28 - fit['y28']:+.1f}")

        # Build combined historical + forecast + uncertainty band chart
        hist_plot = MACRO_HISTORY[["Year", indicator_choice]].rename(columns={indicator_choice: "Value"})
        hist_plot["Series"] = "10-Yr Real Data (FY17–26)"

        last_val = float(MACRO_HISTORY[indicator_choice].iloc[-1])
        stat_plot = pd.DataFrame([
            {"Year": 2026, "Value": last_val, "Series": "Statistical Model (2027–28)"},
            {"Year": 2027, "Value": fit["y27"], "Series": "Statistical Model (2027–28)"},
            {"Year": 2028, "Value": fit["y28"], "Series": "Statistical Model (2027–28)"},
        ])
        wb_plot = pd.DataFrame([
            {"Year": 2026, "Value": last_val, "Series": "World Bank Baseline (2027–28)"},
            {"Year": 2027, "Value": wb27, "Series": "World Bank Baseline (2027–28)"},
            {"Year": 2028, "Value": wb28, "Series": "World Bank Baseline (2027–28)"},
        ])
        band_df = pd.DataFrame([
            {"Year": 2026, "Low": last_val, "High": last_val},
            {"Year": 2027, "Low": fit["lo27"], "High": fit["hi27"]},
            {"Year": 2028, "Low": fit["lo28"], "High": fit["hi28"]},
        ])

        plot_all = pd.concat([hist_plot, stat_plot, wb_plot], ignore_index=True)
        # Add ADB point for 2027 if GDP Growth or CPI
        if indicator_choice == "RealGDP_Growth":
            plot_all = pd.concat([plot_all, pd.DataFrame([{"Year": 2027, "Value": 2.2, "Series": "ADB Forecast (Dec 2026)"}])], ignore_index=True)
        elif indicator_choice == "CPI_Avg":
            plot_all = pd.concat([plot_all, pd.DataFrame([{"Year": 2027, "Value": 8.0, "Series": "ADB Forecast (Dec 2026)"}])], ignore_index=True)

        band_layer = (
            alt.Chart(band_df)
            .mark_area(opacity=0.18, color="#d9822b")
            .encode(x=alt.X("Year:O"), y="Low:Q", y2="High:Q")
        )
        line_layer = (
            alt.Chart(plot_all)
            .mark_line(point=alt.OverlayMarkDef(size=65), strokeWidth=2.8)
            .encode(
                x=alt.X("Year:O", title="Fiscal Year"),
                y=alt.Y("Value:Q", title=indicator_choice),
                color=alt.Color("Series:N", legend=alt.Legend(orient="top")),
                strokeDash=alt.condition(
                    alt.datum.Series == "10-Yr Real Data (FY17–26)",
                    alt.value([1, 0]),
                    alt.value([5, 4]),
                ),
                tooltip=["Year", "Series", alt.Tooltip("Value:Q", format=".2f")],
            )
            .properties(height=360)
        )
        st.altair_chart(band_layer + line_layer, use_container_width=True)

        with st.expander("🧮 Click to see exact 10-year statistical calculation & year-by-year trace"):
            p = fit["params"]
            if model_choice == "regime_weighted":
                st.markdown(
                    f"**Model: Regime-Weighted Damped Holt Exponential Smoothing** "
                    f"(`α = {p['alpha']}`, `β = {p['beta']}`, `φ = {p['phi']}`, Shock Guard `|err| > {p['shock_thresh']:.0f}` → `T × 0.30`).\n"
                    "Each year updates the underlying **Level ($L_t$)** and **Trend ($T_t$)** while preventing a one-off crash (like 2021) from permanently skewing the slope:"
                )
                st.latex(
                    rf"\hat{{y}}_t = L_{{t-1}} + {p['phi']} T_{{t-1}}, \qquad "
                    rf"L_t = {p['alpha']} y_t + {1-p['alpha']:.2f} \hat{{y}}_t, \qquad "
                    rf"T_t = {p['beta']}(L_t - L_{{t-1}}) + {1-p['beta']:.2f}({p['phi']} T_{{t-1}})"
                )
                st.markdown(
                    f"**Ending 2026 State:** `L₂₀₂₆ = {p['L_2026']}`, `T₂₀₂₆ = {p['T_2026']:+.2f}`  |  "
                    f"**Empirical Error Std (2022–2026):** `σ = {fit['std']}`"
                )
                st.latex(
                    rf"\text{{2027 Forecast}} = {p['L_2026']} + {p['phi']}({p['T_2026']:+.2f}) = \mathbf{{{fit['y27']}}} "
                    rf"\quad (\text{{80\% band: }} \pm 1.28 \times {fit['std']} \Rightarrow [{fit['lo27']},\, {fit['hi27']}])"
                )
                st.latex(
                    rf"\text{{2028 Forecast}} = {p['L_2026']} + ({p['phi']} + {p['phi']}^2)({p['T_2026']:+.2f}) = \mathbf{{{fit['y28']}}} "
                    rf"\quad (\text{{80\% band: }} \pm 1.65 \times {fit['std']} \Rightarrow [{fit['lo28']},\, {fit['hi28']}])"
                )
            elif model_choice == "post_2022_trend":
                st.markdown(
                    f"**Model: Post-2022 Stabilization Trend (FY2023–FY2026 only)**\n"
                    f"- Raw 4-year linear slope = `{p['raw_slope']:+.3f}` → Damped (`× 0.45`, capped at `±{p['cap']}`) = **`{p['damped_slope']:+.3f}`**.\n"
                    f"- **2027 Forecast:** `{p['last_level']} + 0.85 × ({p['damped_slope']:+.3f}) =` **`{fit['y27']}`**  |  "
                    f"**2028 Forecast:** `{fit['y27']} + 0.55 × ({p['damped_slope']:+.3f}) =` **`{fit['y28']}`**  |  `σ = {fit['std']}`"
                )
            else:
                st.markdown(
                    f"**Model: Naive 10-Year Linear OLS (FY2017–FY2026)** — included to show how strongly the 2021 structural break tilts an unweighted straight line:\n"
                    f"- Fitted line: `y = {p['intercept']:,.2f} + ({p['slope']:+.4f}) × Year`, residual `σ = {fit['std']}`\n"
                    f"- **2027 Forecast:** `{p['intercept']:,.2f} + ({p['slope']:+.4f}) × 2027 =` **`{fit['y27']}`**\n"
                    f"- **2028 Forecast:** `{p['intercept']:,.2f} + ({p['slope']:+.4f}) × 2028 =` **`{fit['y28']}`**"
                )
            st.markdown("**Year-by-Year Calculation Trace (verify every row yourself):**")
            st.dataframe(fit["trace_df"], hide_index=True, use_container_width=True)

        with st.expander("View Complete 10-Year Historical Table (FY2017–FY2026)"):
            st.dataframe(MACRO_HISTORY, hide_index=True, use_container_width=True)
            st.download_button(
                "📥 Download 10-Year Macro Dataset (CSV)",
                MACRO_HISTORY.to_csv(index=False),
                "afghanistan_10yr_macro_2017_2026.csv",
                mime="text/csv",
            )
        cite_links("WB_ADU", "ADB")

    with tab_sim:
        st.markdown(
            "Adjust real-world policy and shock drivers below. Elasticities are calibrated to the **World Bank Nov 2026 ADU** "
            "(Figure 34 scenarios) so you can stress-test **2027 & 2028** outcomes and export your scenario into **Step 7**."
        )
        p1, p2, p3 = st.columns(3)
        st.session_state.sc_anchor = p1.selectbox(
            "Baseline Anchor",
            ["World Bank Baseline", "ADB Cautious Baseline", "10-Yr Statistical Trend"],
            index=["World Bank Baseline", "ADB Cautious Baseline", "10-Yr Statistical Trend"].index(st.session_state.sc_anchor),
        )
        st.session_state.sc_border = p2.selectbox(
            "Pakistan Border Route",
            ["Closed (Baseline)", "Partial Reopen", "Full Reopen"],
            index=["Closed (Baseline)", "Partial Reopen", "Full Reopen"].index(st.session_state.sc_border),
        )
        st.session_state.sc_weather = p3.selectbox(
            "2027–28 Weather & Harvest",
            ["Severe Drought (like FY25)", "Below Normal / High Urea Cost", "Normal Harvest (Baseline)", "Strong Harvest + Irrigation"],
            index=["Severe Drought (like FY25)", "Below Normal / High Urea Cost", "Normal Harvest (Baseline)", "Strong Harvest + Irrigation"].index(st.session_state.sc_weather),
        )

        p4, p5, p6 = st.columns(3)
        st.session_state.sc_corridor = p4.selectbox(
            "Iran / Central Asia Corridors",
            ["Stable (Baseline)", "Moderate Friction", "Severe Disruption (Iran / North Rail)"],
            index=["Stable (Baseline)", "Moderate Friction", "Severe Disruption (Iran / North Rail)"].index(st.session_state.sc_corridor),
        )
        st.session_state.sc_returnees = p5.slider(
            "Returnees per Year (Millions)",
            min_value=0.2, max_value=2.0, value=float(st.session_state.sc_returnees), step=0.1,
            help="Baseline assumes ~0.4M/yr. An extra 1.0M returnees adds ~1.9% population and lowers per-capita GDP by ~1.1 pp.",
        )
        st.session_state.sc_aid = p6.selectbox(
            "External Aid / Grants",
            ["Steep Aid Cut (-30%)", "Gradual Decline (Baseline)", "Stabilized Aid"],
            index=["Steep Aid Cut (-30%)", "Gradual Decline (Baseline)", "Stabilized Aid"].index(st.session_state.sc_aid),
        )

        st.session_state.sc_reform = st.radio(
            "Domestic Policy, Water & Inclusion Push",
            ["Status Quo (Baseline)", "Canal Rehab + SME Finance", "Broad Reform (+Women's Work & Water)"],
            index=["Status Quo (Baseline)", "Canal Rehab + SME Finance", "Broad Reform (+Women's Work & Water)"].index(st.session_state.sc_reform),
            horizontal=True,
        )

        sim_df, sim_det = simulate_2yr_scenario(
            st.session_state.sc_border,
            st.session_state.sc_weather,
            st.session_state.sc_corridor,
            st.session_state.sc_returnees,
            st.session_state.sc_aid,
            st.session_state.sc_reform,
            st.session_state.sc_anchor,
            return_details=True,
        )
        y27, y28 = sim_df.iloc[0], sim_df.iloc[1]

        k1, k2, k3, k4, k5 = st.columns(5)
        k1.metric("2027 Real GDP Growth", f"{y27['RealGDP_Growth']:.1f}%", f"vs WB 3.3% ({y27['RealGDP_Growth']-3.3:+.1f} pp)")
        k2.metric("2028 Real GDP Growth", f"{y28['RealGDP_Growth']:.1f}%", f"vs WB 3.5% ({y28['RealGDP_Growth']-3.5:+.1f} pp)")
        k3.metric("2027 GDP/Capita Growth", f"{y27['GDP_pc_Growth']:+.1f}%", f"Level: ${y27['RealGDP_pc_USD']:.0f}")
        k4.metric("2027–28 Avg Inflation", f"{(y27['CPI_Avg']+y28['CPI_Avg'])/2:.1f}%", f"2027: {y27['CPI_Avg']:.1f}%")
        k5.metric("Est. Winter Hunger (2027)", f"{y27['Hunger_M']:.1f}M", f"vs 19.2M ({y27['Hunger_M']-19.2:+.1f}M)", delta_color="inverse")

        # Visual comparison of Historical + WB Baseline + Your Scenario (GDP per Capita USD)
        hist_pc = MACRO_HISTORY[["Year", "RealGDP_pc_USD"]].assign(Path="10-Yr History (FY17–26)")
        wb_pc = pd.concat([
            pd.DataFrame([{"Year": 2026, "RealGDP_pc_USD": 342.1}]),
            WB_OFFICIAL_PROJ[["Year", "RealGDP_pc_USD"]],
        ]).assign(Path="World Bank Baseline")
        sc_pc = pd.concat([
            pd.DataFrame([{"Year": 2026, "RealGDP_pc_USD": 342.1}]),
            sim_df[["Year", "RealGDP_pc_USD"]],
        ]).assign(Path="Your Simulated Scenario")

        sim_chart = (
            alt.Chart(pd.concat([hist_pc, wb_pc, sc_pc], ignore_index=True))
            .mark_line(point=True, strokeWidth=3)
            .encode(
                x=alt.X("Year:O", title="Fiscal Year"),
                y=alt.Y("RealGDP_pc_USD:Q", title="Real GDP per Person (Constant 2015 US$)", scale=alt.Scale(zero=False)),
                color=alt.Color("Path:N", scale=alt.Scale(range=["#5d6d7e", "#1f7a5f", "#d9822b"]), legend=alt.Legend(orient="top")),
                tooltip=["Year", "Path", alt.Tooltip("RealGDP_pc_USD:Q", format="$.1f")],
            )
            .properties(height=320)
        )
        st.altair_chart(sim_chart, use_container_width=True)

        if y27["GDP_pc_Growth"] < 0:
            st.error(f"**Warning:** Under this scenario, living standards shrink for a **4th consecutive year** ({y27['GDP_pc_Growth']:+.1f}% in 2027), pushing acute hunger toward ~{y27['Hunger_M']:.1f}M.")
        elif y27["GDP_pc_Growth"] >= 1.5:
            st.success(f"**Recovery Path:** Per-capita income begins recovering ({y27['GDP_pc_Growth']:+.1f}% in 2027, {y28['GDP_pc_Growth']:+.1f}% in 2028), easing household stress.")
        else:
            st.warning(f"**Fragile Stabilization:** Per-capita income barely moves ({y27['GDP_pc_Growth']:+.1f}% in 2027) and stays well below FY2024 ($374) and FY2019 ($558).")

        # Live Personal Wallet Impact linked directly to your sliders
        st.markdown("#### 💵 Live Impact on a Single Person's Wallet (Linked to Your Sliders Above)")
        pw_c1, pw_c2 = st.columns([1.2, 2.8])
        st.session_state.wallet_base = pw_c1.number_input(
            f"2025 Starting Income ({st.session_state.wallet_unit}):",
            min_value=1.0,
            max_value=1_000_000.0,
            value=float(st.session_state.wallet_base),
            step=10.0,
            key="wallet_input_step6",
        )
        w0_s = float(st.session_state.wallet_base)
        wu_s = st.session_state.wallet_unit
        w26_s = w0_s * (1.0 - 0.033)
        w27_s = w26_s * (1.0 + y27["GDP_pc_Growth"] / 100.0)
        w28_s = w27_s * (1.0 + y28["GDP_pc_Growth"] / 100.0)
        with pw_c2:
            wm1, wm2, wm3, wm4 = st.columns(4)
            wm1.metric("2025 Start", fmt_wallet(w0_s, wu_s))
            wm2.metric("2026 (-3.3%)", fmt_wallet(w26_s, wu_s), f"{w26_s - w0_s:+.2f}")
            wm3.metric(f"2027 ({y27['GDP_pc_Growth']:+.1f}%)", fmt_wallet(w27_s, wu_s), f"{w27_s - w0_s:+.2f} vs 2025")
            wm4.metric(f"2028 ({y28['GDP_pc_Growth']:+.1f}%)", fmt_wallet(w28_s, wu_s), f"{w28_s - w0_s:+.2f} vs 2025")

        with st.expander("🧮 Click to see every step of your 2027–2028 scenario & wallet calculation"):
            st.markdown("**Step 1 — Slider Attribution Table (How Total GDP Growth & Inflation Are Summed):**")
            st.dataframe(sim_det["attribution_df"], hide_index=True, use_container_width=True)

            st.markdown("**Step 2 — Population & Extra Returnees Elasticity (World Bank ADU Fig. 34):**")
            st.markdown(
                f"- Baseline assumes `0.4M` net returnees/yr (`2.78%` total population growth in 2027, `2.51%` in 2028).\n"
                f"- Your slider (`{st.session_state.sc_returnees:.1f}M/yr`) adds `{sim_det['extra_ret']:+.1f}M` extra returnees/yr → "
                f"Population grows **`{sim_det['pop_gr_27']:.2f}%`** in 2027 (`50.4M → {sim_det['pop_2027']:.2f}M`) and **`{sim_det['pop_gr_28']:.2f}%`** in 2028 (`→ {sim_det['pop_2028']:.2f}M`).\n"
                f"- Using the World Bank's `0.44` returnee output elasticity, each `+1%` extra population adds `+0.44 pp` to total GDP (so per-capita GDP still falls when returnees surge)."
            )

            st.markdown("**Step 3 — Convert Total Real GDP & Population into One Person's Slice (2015 USD):**")
            st.latex(
                rf"\text{{Real GDP}}_{{2027}} = \$17,246\text{{M}} \times (1 + {sim_det['g27']/100:+.4f}) = \${sim_det['rgdp27']:,.1f}\text{{M}} "
                rf"\;\Longrightarrow\; \text{{Per Capita}}_{{2027}} = \frac{{\${sim_det['rgdp27']:,.1f}\text{{M}}}}{{{sim_det['pop_2027']:.2f}\text{{M}}}} = \mathbf{{\${sim_det['pc27']:.2f}}} \;({sim_det['pc_gr_27']:+.2f}\%)"
            )
            st.latex(
                rf"\text{{Real GDP}}_{{2028}} = \${sim_det['rgdp27']:,.1f}\text{{M}} \times (1 + {sim_det['g28']/100:+.4f}) = \${sim_det['rgdp28']:,.1f}\text{{M}} "
                rf"\;\Longrightarrow\; \text{{Per Capita}}_{{2028}} = \frac{{\${sim_det['rgdp28']:,.1f}\text{{M}}}}{{{sim_det['pop_2028']:.2f}\text{{M}}}} = \mathbf{{\${sim_det['pc28']:.2f}}} \;({sim_det['pc_gr_28']:+.2f}\%)"
            )

            st.markdown("**Step 4 — Personal Wallet Compounding for Your Typed Income:**")
            st.markdown(
                f"- **2026:** `{w0_s:,.2f} × (1 − 0.033)` = **{fmt_wallet(w26_s, wu_s)}**\n"
                f"- **2027:** `{w26_s:,.2f} × (1 + {y27['GDP_pc_Growth']/100:+.4f})` = **{fmt_wallet(w27_s, wu_s)}** (`{w27_s - w0_s:+.2f}` vs 2025)\n"
                f"- **2028:** `{w27_s:,.2f} × (1 + {y28['GDP_pc_Growth']/100:+.4f})` = **{fmt_wallet(w28_s, wu_s)}** (`{w28_s - w0_s:+.2f}` vs 2025)"
            )

            st.markdown("**Step 5 — Illustrative Winter Acute Hunger Sensitivity (Anchored to IPC 19.2M):**")
            st.latex(
                rf"\text{{Hunger}}_{{2027}} = \text{{clip}}\!\left(19.2 - ({sim_det['pc_gr_27']:+.2f} - 0.6)\times 0.9 + ({sim_det['cpi27']:.2f} - 5.0)\times 0.35 + ({sim_det['extra_ret']:+.1f})\times 0.65,\; 11,\; 28\right) = \mathbf{{{sim_det['hunger_27']:.1f}\text{{M}}}}"
            )

    with tab_live:
        st.markdown("Live benchmark against **6 regional neighbors** pulled directly from the **World Bank Open Data API**.")
        if st.button("🔄 Refresh Live World Bank API"):
            fetch_wb_live.clear()

        live_rows, live_series, stamp = [], {}, None
        with st.spinner("Connecting to World Bank Open Data API…"):
            for label, (code, higher_better) in LIVE_INDICATORS.items():
                try:
                    df_api, stamp = fetch_wb_live(code)
                    if df_api.empty or "Afghanistan" not in df_api["Country"].values:
                        continue
                    latest = df_api.sort_values("Year").groupby("Country").tail(1).set_index("Country")
                    af = latest.loc["Afghanistan"]
                    peer_med = latest.drop("Afghanistan")["Value"].median()
                    if pd.isna(peer_med):
                        continue
                    live_series[label] = df_api
                    stale = int(af["Year"]) < datetime.now().year - 4
                    verdict = "⚪ Older data" if stale else ("🟢 Above peers" if (af["Value"] > peer_med) == higher_better else "🔴 Below peers")
                    live_rows.append({
                        "Indicator": label,
                        "Position": verdict,
                        "Afghanistan": round(float(af["Value"]), 1),
                        "AFG Year": int(af["Year"]),
                        "Regional Median": round(float(peer_med), 1),
                    })
                except Exception:
                    continue

        if live_rows:
            st.dataframe(pd.DataFrame(live_rows), hide_index=True, use_container_width=True)
            st.caption(f"Live World Bank API snapshot fetched {stamp}. Latest available years vary by country.")
            pick_ind = st.selectbox("Inspect 10-year peer trend:", list(live_series.keys()))
            pick_ctry = st.multiselect("Select countries:", list(PEERS.values()), default=["Afghanistan", "Pakistan", "Uzbekistan", "Tajikistan"])
            d_plot = live_series[pick_ind]
            d_plot = d_plot[d_plot["Country"].isin(pick_ctry)]
            if not d_plot.empty:
                live_chart = (
                    alt.Chart(d_plot)
                    .mark_line(point=True, strokeWidth=2.5)
                    .encode(
                        x=alt.X("Year:O"),
                        y=alt.Y("Value:Q", title=pick_ind),
                        color=alt.Color("Country:N", legend=alt.Legend(orient="top")),
                        tooltip=["Year", "Country", alt.Tooltip("Value:Q", format=".2f")],
                    )
                    .properties(height=310)
                )
                st.altair_chart(live_chart, use_container_width=True)
        else:
            st.warning("Live World Bank API is currently unreachable (offline or rate-limited). Steps 1–7 remain fully functional using embedded verified 2026 datasets.")

# ---------------------------------------------------------------------------
# STEP 7: DATA-DRIVEN DECISION MATRIX & EXECUTIVE BRIEF EXPORT
# ---------------------------------------------------------------------------
elif idx == 6:
    sim_now = simulate_2yr_scenario(
        st.session_state.sc_border,
        st.session_state.sc_weather,
        st.session_state.sc_corridor,
        st.session_state.sc_returnees,
        st.session_state.sc_aid,
        st.session_state.sc_reform,
        st.session_state.sc_anchor,
    )
    y27, y28 = sim_now.iloc[0], sim_now.iloc[1]

    st.subheader("1. Your Active 2027–2028 Forecast Context (from Step 6)")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("2027–28 GDP Growth", f"{y27['RealGDP_Growth']:.1f}% → {y28['RealGDP_Growth']:.1f}%")
    m2.metric("2027–28 Per-Capita", f"{y27['GDP_pc_Growth']:+.1f}% → {y28['GDP_pc_Growth']:+.1f}%")
    m3.metric("2027–28 Inflation", f"{y27['CPI_Avg']:.1f}% → {y28['CPI_Avg']:.1f}%")
    m4.metric("Est. Hunger Load", f"{y27['Hunger_M']:.1f}M → {y28['Hunger_M']:.1f}M")
    w0_7 = float(st.session_state.wallet_base)
    wu_7 = st.session_state.wallet_unit
    w26_7 = w0_7 * (1.0 - 0.033)
    w27_7 = w26_7 * (1.0 + y27["GDP_pc_Growth"] / 100.0)
