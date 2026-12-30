"""Afghanistan Economy Dashboard. Published figures with sources (checked 31 Dec 2026) + live World Bank data."""
from datetime import datetime
import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="Afghanistan Economy", page_icon="🇦🇫", layout="wide")
st.html("""<style>
.hero{background:linear-gradient(120deg,#0b352e,#1f7a5f);color:#fff;border-radius:18px;padding:26px 30px}
.hero h1{color:#fff;margin:0;font-size:2.1rem}.hero p{margin:8px 0 0;color:#e8f5ee;font-size:1.1rem}
[data-testid="stMetric"]{border:1px solid #9ab8aa55;border-radius:14px;padding:12px 16px}
[data-testid="stMetricValue"]{color:#1f9d74}
button[data-baseweb="tab"]{font-weight:700}
</style><div class="hero"><h1>Afghanistan's economy is growing, but people are getting poorer</h1>
<p>Too little work, a fast-growing population and weak trade. Priority: paid work, food this winter, open trade routes and water.</p></div>""")

WB = ("World Bank, Nov 2026", "https://thedocs.worldbank.org/en/doc/f2bc573d321cea645142da37660c6d78-0280012026/original/Fall-ADU-November-2026-Full-Final.pdf")
IPC = ("IPC, Sep 2026", "https://www.ipcinfo.org/fileadmin/user_upload/ipcinfo/docs/IPC_Afghanistan_AFI_AMN_Sep2026_Sep2027_Snapshot.pdf")
UNDP = ("UNDP, May 2026", "https://www.undp.org/afghanistan/press-releases/poverty-increasing-economic-pressures-mount-afghanistan-new-undp-report-finds")
ADB = ("Asian Development Bank, Dec 2026", "https://www.adb.org/where-we-work/afghanistan/economy")
NSIA = ("NSIA via Pajhwok, Oct 2026", "https://pajhwok.com/2026/10/27/afghanistan-exports-598-5m-in-1st-6-months-of-the-year/")
MOE = ("Ministry of Economy via TOLOnews", "https://www.tolonews.com/business-197421")

TRUST = {"Stronger": "🟢", "Moderate": "🟡", "Forecast": "🟠"}
WHY = {"Stronger": "Based on recorded transactions. Can still miss informal or smuggled activity.",
       "Moderate": "Estimate from surveys, models or official totals. The true value may differ.",
       "Forecast": "About the future. Weather, borders, aid and returns can change it."}
# topic, measure, value, period, trust, source
FACTS = [
 ("Economy", "Economic growth", "3.0%", "FY2026 estimate", "Moderate", WB),
 ("Economy", "Growth per person", "-3.3%", "FY2026 estimate", "Moderate", WB),
 ("Economy", "Population growth", "6.6%", "FY2026 projection", "Forecast", WB),
 ("Economy", "Official GDP (government)", "$16 billion", "Solar year 1403 (2024-25)", "Moderate", MOE),
 ("People", "Cannot meet basic needs", "About 28 million", "2025", "Moderate", UNDP),
 ("People", "Households in debt", "Over 80%", "2025", "Moderate", UNDP),
 ("People", "Crisis-level hunger or worse", "15.9 million", "Sep-Oct 2026", "Moderate", IPC),
 ("People", "Expected hunger this winter", "19.2 million", "Nov 2026-Apr 2027", "Forecast", IPC),
 ("Jobs", "Change in casual workdays", "-14%", "Year to Sep 2026", "Moderate", WB),
 ("Jobs", "Flour a week's pay buys", "-27%", "Year to Sep 2026", "Moderate", WB),
 ("Trade", "Exports", "$598.5 million", "First half of 1405", "Stronger", NSIA),
 ("Trade", "Imports", "$6,656.6 million", "First half of 1405", "Stronger", NSIA),
 ("Trade", "Imports via Iran and Central Asia", "97%", "H1 FY2026", "Stronger", WB),
 ("Government", "Domestic revenue", "19.3% of GDP", "FY2026 projection", "Forecast", WB),
 ("Government", "Capital spending", "About 1.3% of GDP", "FY2026", "Forecast", WB),
 ("Water", "Freshwater reserves lost", "4.9 billion m³ a year", "Since 2003", "Moderate", WB),
]
# problem, evidence, action, who, when, measure to watch
ACTIONS = [
 ("Winter hunger", "19.2 million expected in crisis or worse (IPC)", "Fund food and nutrition help where hunger is most severe", "Aid agencies, government", "Now", "IPC results"),
 ("Too few workdays", "Casual work down 14% (World Bank)", "Hire local people to repair canals, karezes and watersheds", "Government, donors", "Now to 2027", "Workdays per week"),
 ("Fragile harvest", "Farming drove most growth (World Bank)", "Secure fertilizer and seed; watch rainfall", "Agriculture ministry, traders", "Spring 2027", "Wheat output"),
 ("Two trade corridors", "97% of imports (World Bank)", "Add routes and hold wheat, fuel and fertilizer reserves", "Government, private sector", "2027-28", "Share of top two routes"),
 ("Women shut out", "Restrictions shrink the labor force (UNDP)", "Restore girls' education and women's work", "Government", "Start now", "Women in work"),
 ("Water loss", "4.9 billion m³ a year (World Bank)", "Protect aquifers and improve irrigation", "Government, communities", "Long term", "Groundwater levels"),
]
# label: (World Bank code, higher is better)
LIVE = {
 "Foreign direct investment (% of GDP)": ("BX.KLT.DINV.WD.GD.ZS", True),
 "GDP per person (US$)": ("NY.GDP.PCAP.CD", True), "Economic growth (%)": ("NY.GDP.MKTP.KD.ZG", True),
 "Inflation (%)": ("FP.CPI.TOTL.ZG", False), "Electricity access (%)": ("EG.ELC.ACCS.ZS", True),
 "Basic drinking water (%)": ("SH.H2O.BASW.ZS", True), "Life expectancy (years)": ("SP.DYN.LE00.IN", True),
 "Child deaths per 1,000": ("SH.DYN.MORT", False), "Internet users (%)": ("IT.NET.USER.ZS", True),
 "Women in labor force (%)": ("SL.TLF.CACT.FE.ZS", True),
}
PEERS = {"AFG": "Afghanistan", "PAK": "Pakistan", "BGD": "Bangladesh", "NPL": "Nepal",
         "TJK": "Tajikistan", "UZB": "Uzbekistan", "IRN": "Iran"}

@st.cache_data(ttl=21600, show_spinner="Getting live data…")
def fetch(code):
    r = requests.get(f"https://api.worldbank.org/v2/country/{';'.join(PEERS)}/indicator/{code}",
                     params={"format": "json", "per_page": 500, "date": "2010:2026"}, timeout=20)
    r.raise_for_status()
    rows = [{"Year": int(x["date"]), "Country": PEERS[x["countryiso3code"]], "Value": x["value"]}
            for x in r.json()[1] if x["value"] is not None]
    return pd.DataFrame(rows), datetime.now().strftime("%d %b %Y %H:%M")

tabs = st.tabs(["🎯 Main picture", "📊 Figures & sources", "⚖️ Where sources differ", "🌍 Live comparison", "✅ What to do", "🏗️ Canal & projects", "📦 Buy & sell", "🥧 GDP & money", "⚡ Dams, energy & investment"])

with tabs[0]:
    key = [FACTS[i] for i in (1, 6, 9, 12)]
    for col, f in zip(st.columns(4), key):
        with col.container(border=True):
            st.metric(f[1], f[2])
            st.caption(f"{TRUST[f[4]]} {f[4]} · {f[3]} · [{f[5][0]}]({f[5][1]})")
    a, b, c = st.columns(3)
    a.error("**Weak**\n\n- Income per person\n- Jobs and food\n- Exports\n- Investment\n- Water")
    b.warning("**Watch**\n\n- Winter hunger\n- 2027 harvest\n- Dependence on two trade routes\n- Falling aid")
    c.success("**Strong**\n\n- Farm recovery in 2026\n- Revenue collection\n- Stable currency")
    st.subheader("How we got here")
    st.markdown("Border closure and higher costs → weaker trade and services → fewer workdays → "
                "families buy less. At the same time, returns make the population grow faster than the economy.")

with tabs[1]:
    st.info("No publisher gives a probability that a figure is correct, so this dashboard does not invent one. "
            "The labels below are our judgement of how each figure was produced.")
    for k, v in TRUST.items():
        st.caption(f"{v} **{k}:** {WHY[k]}")
    topics = list(dict.fromkeys(f[0] for f in FACTS))
    pick = st.pills("Topic", topics, selection_mode="multi", default=topics)
    shown = [f for f in FACTS if f[0] in pick]
    cols = st.columns(3)
    for i, f in enumerate(shown):
        with cols[i % 3].container(border=True):
            st.metric(f[1], f[2])
            st.caption(f"{f[3]} · {TRUST[f[4]]} {f[4]}")
            st.link_button(f[5][0], f[5][1])
    export = pd.DataFrame([{"Topic": f[0], "Measure": f[1], "Value": f[2], "Period": f[3], "Label": f[4],
                            "Source": f[5][0], "Link": f[5][1]} for f in FACTS])
    st.download_button("Download all figures (CSV)", export.to_csv(index=False), "afghanistan_figures.csv")

with tabs[2]:
    st.write("Two major institutions see 2026 and 2027 differently. Treat one number as an estimate, not a fact.")
    what = st.radio("Compare", ["Economic growth (%)", "Inflation (%)"], horizontal=True)
    vals = {"Economic growth (%)": {"World Bank": [3.0, 3.3], "Asian Development Bank": [1.5, 2.2]},
            "Inflation (%)": {"World Bank": [7.0, 5.0], "Asian Development Bank": [3.6, 8.0]}}[what]
    st.bar_chart(pd.DataFrame(vals, index=["2026", "2027"]), stack=False)
    st.caption(f"[{WB[0]}]({WB[1]}) · [{ADB[0]}]({ADB[1]}). Year definitions and methods may differ.")
    st.write("GDP size also differs: the Ministry of Economy reports $16 billion for 1403, while the World Bank "
             "shows about $17.9 billion for FY2024 and $20.3 billion for FY2025.")

with tabs[3]:
    st.write("Afghanistan against the middle value of six neighbors and regional countries, using each country's latest year.")
    if st.button("🔄 Refresh live data"):
        fetch.clear()
    results, series, stamp = [], {}, None
    for label, (code, higher) in LIVE.items():
        try:
            d, stamp = fetch(code)
            latest = d.sort_values("Year").groupby("Country").tail(1).set_index("Country")
            af, peer = latest.loc["Afghanistan"], latest.drop("Afghanistan")["Value"].median()
            if pd.isna(peer):
                continue
            series[label] = d
            old = af.Year < datetime.now().year - 4
            verdict = "⚪ Too old" if old else "🟢 Stronger" if (af.Value > peer) == higher else "🔴 Weaker"
            results.append({"Measure": label, "Result": verdict, "Afghanistan": round(af.Value, 1),
                            "Year": str(int(af.Year)), "Peer middle": round(peer, 1)})
        except Exception:
            pass
    if results:
        st.dataframe(pd.DataFrame(results), hide_index=True)
        st.caption(f"Live from World Bank Open Data, fetched {stamp} (server time). Years differ between countries.")
        pick = st.selectbox("See the trend", list(series))
        chosen = st.multiselect("Countries", list(PEERS.values()), ["Afghanistan", "Pakistan", "Tajikistan"])
        d = series[pick]
        d = d[d.Country.isin(chosen)]
        if not d.empty:
            st.line_chart(d.pivot(index="Year", columns="Country", values="Value"))
    else:
        st.error("Live data is unavailable right now. Press Refresh later. Other tabs still work.")

with tabs[4]:
    st.write("Suggested actions drawn from the evidence. Who and when are our proposals, not official plans.")
    when = st.segmented_control("Time", ["All", "Now", "2027", "Long term"], default="All")
    for p, proof, act, who, time, track in ACTIONS:
        if when in (None, "All") or when.lower() in time.lower():
            with st.expander(f"**{p}** → {act}"):
                st.write(f"**Evidence:** {proof}\n\n**Who:** {who}\n\n**When:** {time}\n\n**Watch:** {track}")
    plan = pd.DataFrame(ACTIONS, columns=["Problem", "Evidence", "Action", "Who", "When", "Watch"])
    st.download_button("Download action plan (CSV)", plan.to_csv(index=False), "action_plan.csv")

MON = ("World Bank Economic Monitor, Sep 2026", "https://thedocs.worldbank.org/en/doc/9ea018094cdbacd22a0e583eb16c2e48-0310012026/original/Afghanistan-Economic-Monitor-September-2026.pdf")
def cite(*items):
    st.caption("Sources: " + " · ".join(f"[{n}]({u})" for n, u in items))

with tabs[5]:
    st.subheader("Qosh Tepa canal (northern Afghanistan)")
    for col, (k, v) in zip(st.columns(3), [("Land to be irrigated", "500-600k ha"), ("Jobs expected", "About 200,000"), ("Cost with networks", "Up to $1.5bn")]):
        col.metric(k, v)
    cite(("UzDaily", "https://www.uzdaily.uz/en/afghanistan-prepares-to-divert-amu-darya-water-into-qosh-tepa/"),
         ("Central Asia water study", "https://www.cawater-info.net/afghanistan/pdf/qoshtepa_canal_and_water_security.pdf"))
    st.markdown("**How it can help:** more wheat and other crops, farm jobs, less food imported.")
    st.subheader("What could it add per person?")
    gain = st.radio("Published annual estimate", ["About $400m (GDP)", "$470m (revenue, low)", "$550m (revenue, high)"], horizontal=True)
    usd = {"About $400m (GDP)": 400, "$470m (revenue, low)": 470, "$550m (revenue, high)": 550}[gain]
    a, b = st.columns(2)
    a.metric("Per person per year", f"${usd / 50.4:.0f}")
    b.metric("Size compared with 2026 GDP", f"{usd / 23080:.1%}")
    st.warning("Low confidence. These are academic papers, not World Bank or ADB forecasts, and revenue is not the same as GDP. "
               "The division by 50.4 million people and $23.08bn GDP (World Bank) is our arithmetic. It is a level once the canal "
               "works fully, not extra growth every year, and does not subtract costs or losses.")
    cite(("Paper: about $400m", "https://www.researchgate.net/publication/377829751_The_Economic_Importance_and_Self-Sufficiency_of_QOSH_TEPA_Irrigation_Canal"),
         ("Paper: $470-550m", "https://www.researchgate.net/publication/382247770_Qosh_Tepa_Canal_Impact_on_Economic_Development_Historical_Significance_and_Assessing_SDGs_2030_in_Afghanistan"), WB)
    st.error("**Risk downstream:** studies estimate Uzbekistan could lose 0.7-6% of GDP and about 250,000 jobs under some water-use scenarios. Water agreements matter.")
    cite(("Policy brief, IAIS", "https://iais.uz/storage/files/1/PolicyBriefCA-Afg_FINAL%2027:03:2024.pdf"))
    st.subheader("Other major projects")
    projects = [
     ("TAPI gas pipeline", "Herat section reported 52% (Jun) to 92% (Dec 2026); reports vary. Gas for Afghanistan expected 2027.", "Fuel and transit income", "https://www.khaama.com/tapi-gas-pipeline-to-start-supplying-afghanistan-in-2027-turkmenistan-says/"),
     ("CASA-1000 power line", "Afghan section 70% complete; finish projected March 2028.", "Transit income and electricity access", "https://aelso.org/ps-aeo-oct2026/"),
     ("Trans-Afghan railway", "Proposed. About $4.8bn and at least 5 years. Russia estimates 8-15 million tonnes of its cargo a year.", "Transit income and cheaper trade", "https://russiaspivottoasia.com/trans-afghan-railway-mou-agreement-signed-russian-exports-to-benefit/"),
    ]
    for name, status, benefit, link in projects:
        with st.container(border=True):
            st.markdown(f"**{name}**")
            st.write(status)
            st.caption("Possible benefit: " + benefit)
            st.link_button("Source", link)
    st.info("We found no World Bank or ADB estimate of how much these projects add to growth, so no number is shown.")

with tabs[6]:
    st.subheader("What Afghanistan sells and buys (September 2026, US$ million)")
    a, b, c = st.columns(3)
    a.metric("Exports", "$186m", "-21% vs a year earlier")
    b.metric("Imports", "$1,208m", "7% vs a year earlier", delta_color="off")
    c.metric("Gap", "$1,022m")
    left, right = st.columns(2)
    left.write("**We sell**")
    left.bar_chart(pd.Series({"Food": 141.8, "Textiles": 22.7, "Coal": 0.0, "Other": 21.8}), horizontal=True)
    right.write("**We buy**")
    right.bar_chart(pd.Series({"Fuel and minerals": 291.7, "Food": 257.8, "Plastics, rubber, machinery": 157.3, "Chemicals": 97.2,
                               "Transport goods": 74.6, "Textiles": 64.4, "Other": 264.7}), horizontal=True)
    left.write("**Buyers** (year to date): India 41.2%, Uzbekistan 9.5%, Iran 8.9%, China 8.2%, UAE 7.5%, Türkiye 6.7%, Pakistan 4.8%")
    right.write("**Suppliers** (year to date): Iran 34.0%, China 14.2%, UAE 10.6%, Uzbekistan 9.3%, Kazakhstan 7.3%, Turkmenistan 5.8%, Russia 4.3%")
    cite(MON)
    st.subheader("What the country produces")
    st.write("Wheat: 4.52m tonnes irrigated and 0.63m rainfed in 2026. Also fruit, vegetables, medicinal plants, textiles and minerals.")
    st.write("Government data, first half of 1405: dried and fresh fruit $223.5m, medicinal plants $136.9m, minerals $32.1m, seeds $12.5m.")
    cite(WB, NSIA)
    st.subheader("Russian data")
    st.write("Trade in 2025 was about $326m by Russian customs and about $590m by Afghan figures. Russia reports over $349m "
             "in the first 8 months of 2026, of which only about $12.8m was Afghan exports. Russia mainly sells fuel, gas, wheat, flour and oil.")
    cite(("Ariana News", "https://www.ariananews.af/russia-afghanistan-trade-surges-150-in-first-seven-months-of-2026/amp/"),
         ("Russia's Pivot to Asia", "https://russiaspivottoasia.com/russia-afghanistan-bilateral-trade-investment-november-2026-update/"))

with tabs[7]:
    st.info("GDP is what the country produces. Taxes are not an extra part of it: they are money the government collects from it. "
            "Exports and imports belong to the spending side of GDP: exports are 7.6% of GDP, imports 72% (subtracted), FY2026 projection.")
    a, b, c = st.columns(3)
    a.metric("GDP, FY2026 projection", "$23.08bn")
    b.metric("Population", "50.4 million")
    c.metric("GDP per person", "$458")
    st.subheader("Where GDP comes from")
    rows = [("Services", 46.3), ("Agriculture", 37.0), ("Industry", 16.7)]
    st.dataframe(pd.DataFrame([{"Sector": n, "Share": f"{p}%", "About US$ bn": round(23.08 * p / 100, 1),
                                "About US$ per person": round(458 * p / 100)} for n, p in rows]), hide_index=True)
    st.bar_chart(pd.Series(dict(rows), name="% of GDP"), horizontal=True)
    st.caption("Dollar amounts apply the sector shares to total GDP, so they are approximate.")
    st.subheader("Government money: in and out (% of GDP)")
    st.graphviz_chart("""digraph { rankdir=LR; bgcolor=transparent; node [shape=box style="rounded,filled" fillcolor="#e3f2ea" fontsize=11]; edge [color="#1f7a5f"]
    "Taxes on goods 4.0" -> Budget; "Trade taxes 3.6" -> Budget; "Income, property, direct 2.3" -> Budget; "Other taxes 1.8" -> Budget
    "Non-tax revenue 7.5" -> Budget; "Grants 10.1" -> Budget; "Gap 2.1" -> Budget
    Budget -> "Wages 12.2"; Budget -> "Externally financed 10.1"; Budget -> "Goods and services 4.6"; Budget -> "Transfers 2.7"
    Budget -> "Capital 1.3"; Budget -> "Other 0.6" }""")
    st.write("About 31.5% of GDP is spent, including donor-financed spending outside the budget. Only 1.3% is domestically financed capital.")
    st.subheader("Which sectors get on-budget spending (FY2026 to September)")
    st.bar_chart(pd.Series({"Security": 46.3, "Education": 15.6, "Infrastructure and resources": 9.1, "Governance": 8.6,
                            "Social protection": 8.0, "Economy and private sector": 7.2, "Health": 2.2, "Agriculture": 1.1, "Other": 2.0}, name="%"), horizontal=True)
    cite(WB, MON)

with tabs[8]:
    st.subheader("Dams")
    st.dataframe(pd.DataFrame([
        ("Salma (Herat)", "Completed 2016", "42 MW", "About 75,000 ha", "8am.media"),
        ("Kamal Khan (Nimroz)", "Inaugurated 2021", "About 9 MW", "Up to 174,000 ha (planned)", "Government (DPM office)"),
        ("Shah wa Arus (Kabul)", "Reported complete", "1.2 MW", "2,700 ha", "TOLOnews"),
        ("Pashdan (Herat)", "Inaugurated 2025", "2 MW", "Sources conflict", "TOLOnews / The Diplomat"),
        ("Kunar River dams", "Proposed", "Over 2,000 MW", "Not stated", "The Diplomat"),
    ], columns=["Dam", "Status", "Power", "Irrigation", "Reported by"]), hide_index=True)
    cite(("8am.media", "https://8am.media/eng/from-nakamuras-legacy-to-the-urgent-need-for-a-national-agricultural-transformation-in-afghanistan/"),
         ("Deputy PM office", "https://dpmea.gov.af/infrastructure-projects-initiated-islamic-emirate-afghanistan-and-recent-progress"),
         ("TOLOnews", "https://www.tolonews.com/business-193387"), ("The Diplomat", "https://thediplomat.com/2024/08/chinese-dam-construction-in-afghanistan-implications-for-pakistan/"))
    st.write("Dams can raise growth by giving farms reliable water and businesses cheaper, steadier power. "
             "We found no published estimate of their effect on GDP or income per person, so none is shown.")
    st.caption("For scale: every extra 1% of GDP is about $231m, or about $4.60 per person.")
    st.subheader("Where investment is short")
    gaps = [
        ("Energy", "About 80% of electricity was imported (government, 2023).", "Local hydro, solar and power lines"),
        ("Water and sanitation", "Closing the basic service gap costs about 0.7% of GDP a year.", "Repair systems and safe supply"),
        ("Private business", "Private investment fell to about 8% of GDP, lowest since FY2021.", "Finance, power and stable trade for firms"),
        ("Public building", "Domestic capital spending is about 1.3% of GDP.", "Maintenance and irrigation first"),
        ("Machinery", "Capital goods imports were 40% lower this year to September.", "Equipment for factories and food processing"),
        ("Agriculture", "1.1% of on-budget sector spending, though it is 37% of GDP.", "Seeds, storage, processing, water"),
    ]
    for name, proof, need in gaps:
        with st.expander(f"**{name}**: {proof}"):
            st.write("Invest in: " + need)
    cite(WB, MON, ("Deputy PM office", "https://dpmea.gov.af/infrastructure-projects-initiated-islamic-emirate-afghanistan-and-recent-progress"))
    st.caption("Foreign direct investment trend: see the Live comparison tab.")
