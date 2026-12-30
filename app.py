"""Afghanistan Decision Dashboard: report snapshot (World Bank ADU, Nov 2026) + live World Bank Open Data."""
from datetime import datetime
import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="Afghanistan Decision Dashboard", page_icon="🇦🇫", layout="wide")
st.html("""<style>
.hero{background:linear-gradient(120deg,#0b352e,#1f7a5f);color:#fff;border-radius:18px;padding:26px 30px}
.hero h1{color:#fff;margin:0;font-size:2.1rem}.hero p{margin:6px 0 0;color:#e8f5ee}
</style><div class="hero"><h1>Afghanistan: what is strong, what is weak, what to do</h1>
<p>Start with the health check, test your own choices, then download your decision note.</p></div>""")

# area, rating, plain meaning, evidence, action
CHECKS = [
 ("Income per person", "Weak", "People are getting poorer on average.", "-3.3% in FY2026; third year of decline", "Create paid work faster than the population grows"),
 ("Jobs", "Weak", "Too few days of work.", "Casual workers found 14% fewer days", "Labor-intensive canal and watershed works"),
 ("Food", "Weak", "Good harvest, but many cannot afford food.", "15.9 million face acute food insecurity", "Protect the 2027 harvest; keep food supply stable"),
 ("Exports", "Weak", "Sales abroad dropped after routes closed.", "-15.1% in H1 FY2026", "New routes, processing and cold storage"),
 ("Water", "Weak", "Reserves are shrinking.", "4.9 billion m³ lost per year since 2003", "Repair canals and karezes; protect aquifers"),
 ("Investment", "Weak", "Very little is being built.", "Public capital spending about 1.3% of GDP", "Fund maintenance and high-return projects first"),
 ("Prices", "Watch", "Inflation has returned.", "7.0% average expected in FY2026", "Reserves of wheat, fuel and fertilizer"),
 ("Trade routes", "Watch", "Imports adapted but depend on two routes.", "97% via Iran and Central Asia", "Diversify corridors"),
 ("Harvest", "Strong", "Farming recovered well.", "Agriculture grew about 8%", "Keep fertilizer and seed available"),
 ("Revenue", "Strong", "Government collection is holding up.", "19.3% of GDP, above regional median", "Spend more of it on building and upkeep"),
 ("Currency", "Strong", "The afghani is stable, though buffers are thin.", "Up about 12% against the dollar in FY2025", "Protect stability; widen payment services"),
]
ICON = {"Strong": "🟢", "Watch": "🟡", "Weak": "🔴"}

# label: (World Bank code, higher is better)
LIVE = {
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

tabs = st.tabs(["🩺 Health check", "🌍 Live comparison", "👨‍👩‍👧 My family", "💰 You decide", "🔮 2027", "📂 Government data"])

with tabs[0]:
    for col, (kind, icon) in zip(st.columns(3), ICON.items()):
        col.metric(f"{icon} {kind}", sum(c[1] == kind for c in CHECKS))
    show = st.pills("Show", list(ICON), selection_mode="multi", default=list(ICON))
    cols = st.columns(3)
    for i, (area, kind, meaning, proof, action) in enumerate(c for c in CHECKS if c[1] in show):
        with cols[i % 3].container(border=True):
            st.subheader(f"{ICON[kind]} {area}")
            st.write(meaning)
            st.caption("Evidence: " + proof)
            with st.expander("What to do"):
                st.write(action)
    st.caption("Source: World Bank Afghanistan Development Update, Nov 2026. Ratings are a plain-language judgement.")

with tabs[1]:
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

with tabs[2]:
    st.write("How much flour can a family buy compared with a year earlier? The starting values roughly match the report's average casual worker.")
    days = st.slider("Change in workdays (%)", -60, 60, -14)
    wage = st.slider("Change in daily wage (%)", -40, 40, -3)
    flour = st.slider("Change in flour price (%)", -30, 60, 14)
    power = ((1 + days / 100) * (1 + wage / 100) / (1 + flour / 100) - 1) * 100
    st.metric("Flour your earnings can buy", f"{100 + power:.0f} kg", f"{power:+.0f}% (was 100 kg)")
    (st.error if power < -10 else st.warning if power < 0 else st.success)(
        "Serious loss: protect workdays and food prices." if power < -10 else
        "Some loss: watch prices and work." if power < 0 else "The family can buy as much as before, or more.")

# field: (jobs, speed, long-term gain), scores 1-5
FIELDS = {"Canals and watersheds": (5, 4, 5), "Harvest protection": (4, 5, 3), "Trade routes": (3, 3, 4),
          "Women's education and work": (4, 2, 5), "Small business support": (3, 3, 4),
          "Food processing": (4, 2, 4), "Drinking water and sanitation": (3, 3, 4)}
with tabs[3]:
    st.write("You have **100 points** of money and effort. Share them out and see what you gain.")
    start = [25, 20, 15, 10, 10, 10, 10]
    cols = st.columns(2)
    plan = {f: cols[i % 2].slider(f, 0, 100, v, 5) for i, (f, v) in enumerate(zip(FIELDS, start))}
    used = sum(plan.values())
    if used != 100:
        st.warning(f"You have used {used} of 100 points. Adjust the sliders to see your result.")
    else:
        score = [sum(plan[f] * FIELDS[f][k] for f in FIELDS) / 5 for k in range(3)]
        for col, name, v in zip(st.columns(3), ["Jobs", "Speed", "Long-term gain"], score):
            col.metric(name, f"{v:.0f}/100")
            col.progress(int(v))
        st.bar_chart(pd.Series(plan, name="Points"), horizontal=True)
        missed = [f for f, p in plan.items() if p == 0]
        if missed:
            st.warning("Left with nothing: " + ", ".join(missed))
        top = sorted(plan, key=plan.get, reverse=True)[:3]
        note = "MY DECISION NOTE\n\nTop priorities:\n" + "\n".join(f"- {f}: {plan[f]} points" for f in top)
        note += f"\n\nJobs {score[0]:.0f}, speed {score[1]:.0f}, long-term {score[2]:.0f} (out of 100)\n"
        st.download_button("📄 Download my decision note", note, "decision_note.txt")
    st.caption("Field scores are the author's judgement for comparing choices. They are not forecasts or World Bank figures.")

with tabs[4]:
    cases = {"Expected path": 3.3, "Poor harvest": 0.5, "Trade routes disrupted": 1.2, "Pakistan border reopens": 4.5}
    pick = st.radio("What happens in 2027?", list(cases), horizontal=True)
    st.metric("Economic growth", f"{cases[pick]}%", f"{cases[pick] - 3.3:+.1f} points vs expected")
    st.bar_chart(pd.Series(cases, name="Growth %"), horizontal=True)

with tabs[5]:
    st.write("NSIA, first six months of solar year 1405 (reported by Pajhwok, 27 Oct 2026).")
    a, b, c = st.columns(3)
    a.metric("Exports", "$598.5m", "-$125.7m vs a year earlier")
    b.metric("Imports", "$6,656.6m")
    c.metric("Trade gap", "$6,058.1m")
    st.info("This is a saved figure, not a live feed. Upload newer government data below.")
    file = st.file_uploader("CSV: first column = date or name, other columns = numbers", type="csv")
    if file:
        try:
            d = pd.read_csv(file, thousands=",")
            d = d.set_index(d.columns[0])
            st.dataframe(d)
            st.bar_chart(d.select_dtypes("number"))
        except Exception:
            st.error("Could not read this file. Check that it is a simple CSV table.")
    st.markdown("[NSIA website](https://nsia.gov.af)")
