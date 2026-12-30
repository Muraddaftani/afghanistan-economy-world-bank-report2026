"""Afghanistan Economy Dashboard. Figures: World Bank ADU, November 2026, unless noted."""
import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="Afghanistan Economy Dashboard", page_icon="📊", layout="wide")
st.title("Afghanistan: from evidence to action")
st.caption("World Bank Afghanistan Development Update (Nov 2026), NSIA figures and live World Bank data. "
           "FY2025–26 are estimates, FY2027–28 projections.")

def bars(data, **kw):
    st.bar_chart(pd.DataFrame(data).set_index(next(iter(data))), **kw)

def metrics(items):
    for col, (label, value) in zip(st.columns(len(items)), items):
        col.metric(label, value)

tabs = st.tabs(["Overview", "Jobs & food", "Trade", "Budget & finance", "Water",
                "What to focus on", "2027 scenarios", "World data"])

years = [str(y) for y in range(2020, 2029)]
with tabs[0]:
    metrics([("GDP growth FY2026", "3.0%"), ("Per person", "-3.3%"),
             ("Population growth", "6.6%"), ("Inflation", "7.0%")])
    st.subheader("Real GDP growth by sector (%)")
    st.line_chart(pd.DataFrame({
        "Year": years,
        "GDP": [-2.4, -20.7, -6.2, 2.3, 1.9, 4.8, 3.0, 3.3, 3.5],
        "Agriculture": [5.9, -9.8, -6.6, 2.2, 2.6, -5.0, 8.0, 3.2, 3.2],
        "Industry": [-4.6, -12.8, -5.7, 1.8, 1.9, 10.0, 7.0, 4.0, 3.0],
        "Services": [-5.9, -30.1, -6.5, 1.5, .5, 10.3, -1.5, 3.1, 4.1],
    }).set_index("Year"))
    st.subheader("GDP per person (constant 2015 US$)")
    bars({"Year": years, "US$": [527.8, 408.6, 377.7, 378.1, 374.4, 353.6, 342.1, 344.0, 346.9]})
    st.info("The economy is growing, but population is growing faster. A good harvest supplied almost 90% of growth.")

with tabs[1]:
    metrics([("Acute food insecurity", "15.9 million"), ("Returns, Apr–Sep 2026", "≈1 million"),
             ("Workdays, year to Sep 2026", "-14%"), ("Flour a week's pay buys", "-27%")])
    st.write("Purchasing power fell in 31 of 34 provinces. Fewer workdays explain about half of the fall, "
             "and dearer flour about 40%. Nine northern and north-eastern provinces lost 39% on average.")
    st.subheader("Wheat production (million tonnes, 2026)")
    bars({"Type": ["Irrigated", "Rainfed"], "Mt": [4.52, 0.63]})
    st.subheader("Informal business: sales per worker (AFN)")
    bars({"Firm size": ["1 person", "5 or more"], "AFN": [108000, 30000]})

with tabs[2]:
    metrics([("Current account FY2026", "-34.2% of GDP"), ("Imports via Iran + Central Asia", "97%"),
             ("Exports, H1 FY2026", "-15.1%"), ("Fresh fruit export tonnage", "-88%")])
    st.subheader("NSIA: first six months of solar year 1405 (US$ million)")
    bars({"Flow": ["Exports", "Imports"], "US$ m": [598.5, 6656.6]})
    st.caption("NSIA, as reported by Pajhwok, 27 Oct 2026. Periods and definitions differ from the World Bank's.")
    st.subheader("Export losses and gains after the Pakistan border closure")
    st.write("• 43.7% of exports (US$344m) previously went to or through Pakistan.\n\n"
             "• Exports through Central Asia more than doubled to US$210m.\n\n"
             "• Only about two-thirds of the lost market has been replaced.")

with tabs[3]:
    metrics([("Domestic revenue", "19.3% of GDP"), ("External grants", "10.1% of GDP"),
             ("Capital spending", "≈1.3% of GDP"), ("Fiscal balance", "-2.1% of GDP")])
    st.line_chart(pd.DataFrame({
        "Year": years,
        "Domestic revenue": [11.3, 11.1, 15.1, 15.6, 19.2, 20.3, 19.3, 20.3, 21.3],
        "External grants": [38.1, 25.4, 25.5, 18.3, 16.1, 13.3, 10.1, 8.4, 7.1],
    }).set_index("Year"))
    st.write("There is no access to borrowing and bank lending is very limited, so public money "
             "must go to low-cost, high-employment work first.")

with tabs[4]:
    metrics([("Freshwater lost per year since 2003", "4.9 bn m³"), ("Share of jobs in farming", "46%"),
             ("Water used by farming", "95%"), ("Safely managed drinking water", "31%")])
    st.write("Drought cut GDP per person growth by 0.23 points a year (1994–2024). "
             "In Kabul, groundwater extraction is nearly four times natural recharge.")
    st.markdown("**The report's three water priorities**\n"
                "- **People:** repair supply and sanitation where safe, affordable alternatives are lacking.\n"
                "- **Food:** rehabilitate canals and karezes, improve efficiency, strengthen mirabs.\n"
                "- **Planet:** restore watersheds, protect aquifers, improve flood and drought warning.")

with tabs[5]:
    st.subheader("Priority ranking")
    st.warning("These 1–5 scores are an analyst's judgement, not World Bank figures. Move the weights to test them.")
    c = st.columns(3)
    w = [c[0].slider("Weight: jobs", 0, 10, 8), c[1].slider("Weight: speed", 0, 10, 6),
         c[2].slider("Weight: affordability", 0, 10, 7)]
    plans = [  # name, jobs, speed, affordability, first action, indicator to track
        ("Canals, karez and watershed works", 5, 4, 4, "Hire local workers in high-return provinces", "Workdays per week"),
        ("Trade corridors and reserves", 3, 3, 3, "Ease Central Asia transit; stock wheat, fuel, fertilizer", "Share of top two corridors"),
        ("Protect the 2027 harvest", 4, 5, 4, "Monitor fertilizer use and rainfall; support seed supply", "Wheat output"),
        ("Women's education and work", 4, 2, 4, "Restore access to schools and jobs", "Female employment"),
        ("Informal business productivity", 3, 3, 5, "Bank accounts, digital payments, records, power", "Sales per worker"),
        ("Fruit processing and cold storage", 4, 2, 2, "Drying, grading, packing near farms", "Export value per tonne"),
        ("Urban water and sanitation", 3, 2, 2, "Fix leaks and unsafe pipes first", "Safely managed water"),
        ("Better economic data", 1, 4, 5, "Monthly prices, trade and labor surveys", "Release delay"),
    ]
    total = sum(w) or 1
    table = pd.DataFrame([{"Field": p[0], "Score": round(sum(a * b for a, b in zip(w, p[1:4])) / total, 2),
                           "First action": p[4], "Track": p[5]} for p in plans]).sort_values("Score", ascending=False)
    st.bar_chart(table.set_index("Field")["Score"], horizontal=True)
    st.dataframe(table, hide_index=True)
    st.download_button("Download plan (CSV)", table.to_csv(index=False), "priority_plan.csv")

with tabs[6]:
    st.subheader("FY2027 stress test (World Bank illustrative scenarios)")
    scen = {"Baseline": (3.3, "+0.6%"), "Weak harvest": (0.5, "falls more than 2%"),
            "Corridor disruption": (1.2, "about -1.4%"), "Border reopens, exports recover": (4.5, "about +1.7%")}
    pick = st.selectbox("Scenario", list(scen))
    metrics([("GDP growth", f"{scen[pick][0]}%"), ("GDP per person", scen[pick][1])])
    bars({"Scenario": list(scen), "GDP growth %": [v[0] for v in scen.values()]}, horizontal=True)
    st.write("One million extra returnees would also turn per-person growth negative (about -0.5%).")

PEERS = {"AFG": "Afghanistan", "PAK": "Pakistan", "BGD": "Bangladesh", "NPL": "Nepal",
         "TJK": "Tajikistan", "UZB": "Uzbekistan", "IRN": "Iran"}
INDICATORS = {"GDP per person (current US$)": "NY.GDP.PCAP.CD", "GDP growth (%)": "NY.GDP.MKTP.KD.ZG",
              "Population growth (%)": "SP.POP.GROW", "Access to electricity (%)": "EG.ELC.ACCS.ZS"}

@st.cache_data(ttl=86400)
def world_bank(code):
    url = f"https://api.worldbank.org/v2/country/{';'.join(PEERS)}/indicator/{code}"
    r = requests.get(url, params={"format": "json", "per_page": 500, "date": "2010:2026"}, timeout=20)
    r.raise_for_status()
    return pd.DataFrame([{"Year": x["date"], "Country": PEERS[x["countryiso3code"]], "Value": x["value"]}
                         for x in r.json()[1] if x["value"] is not None])

with tabs[7]:
    name = st.selectbox("Indicator", list(INDICATORS))
    try:
        d = world_bank(INDICATORS[name])
        st.line_chart(d.pivot(index="Year", columns="Country", values="Value"))
        st.caption("Live from the World Bank Open Data API. Recent years may be missing for some countries.")
    except Exception:
        st.error("Live data is unavailable right now. The other tabs still work.")

st.divider()
st.markdown("Official sources: [NSIA](https://nsia.gov.af) · "
            "[World Bank Open Data](https://data.worldbank.org/country/afghanistan)")
